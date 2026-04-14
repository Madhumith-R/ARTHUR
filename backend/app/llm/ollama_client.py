"""
Ollama Client for LLM Integration
Handles communication with local Ollama instance and intelligent model routing
"""
import httpx
import json
import os
from typing import Optional, Dict, Any, List
from enum import Enum


class ModelType(str, Enum):
    """Available Ollama models"""
    CODELLAMA = "codellama:7b-instruct"
    LLAMA_3B = "llama3.2:3b"
    LLAMA_1B = "llama3.2:1b"


class TaskType(str, Enum):
    """Task types for model routing"""
    PROGRAMMING = "programming"
    ASSESSMENT = "assessment"
    SCENARIO = "scenario"
    CONCEPTUAL = "conceptual"
    TRANSLATION = "translation"
    TAXONOMY = "taxonomy"


class OllamaClient:
    """Client for interacting with Ollama API"""
    
    def __init__(self, base_url: Optional[str] = None):
        self.base_url = base_url or os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        self.provider = os.getenv("LLM_PROVIDER", "ollama").lower()
        self.openai_base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
        self.openai_api_key = os.getenv("OPENAI_API_KEY", "")
        self.openai_model_default = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        self.client = httpx.AsyncClient(timeout=300.0)  # 5 min timeout for long generations
        
        # Model routing strategy
        self.model_routing = {
            TaskType.PROGRAMMING: ModelType.CODELLAMA,
            TaskType.ASSESSMENT: ModelType.LLAMA_1B,
            TaskType.SCENARIO: ModelType.LLAMA_3B,
            TaskType.CONCEPTUAL: ModelType.LLAMA_3B,
            TaskType.TRANSLATION: ModelType.LLAMA_3B,
            TaskType.TAXONOMY: ModelType.LLAMA_1B
        }
    
    def select_model(self, task_type: TaskType, content_type: Optional[str] = None) -> str:
        """
        Select appropriate model based on task type
        
        Args:
            task_type: Type of task to perform
            content_type: Optional content type for additional context
            
        Returns:
            Model name to use
        """
        # Check if content involves programming keywords
        if content_type and any(lang in content_type.lower() for lang in 
                               ["python", "java", "javascript", "typescript", "c++", "c#", "go", "rust"]):
            return ModelType.CODELLAMA.value
        
        # Use routing table
        return self.model_routing.get(task_type, ModelType.LLAMA_3B).value
    
    async def generate(
        self,
        prompt: str,
        task_type: TaskType,
        content_type: Optional[str] = None,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Generate completion using Ollama
        
        Args:
            prompt: The prompt to send
            task_type: Type of task for model selection
            content_type: Optional content type hint
            system_prompt: Optional system prompt
            temperature: Temperature for generation (0.0 to 1.0)
            max_tokens: Maximum tokens to generate
            
        Returns:
            Generated response with metadata
        """
        model = self.select_model(task_type, content_type)

        if self.provider == "openai":
            return await self._generate_openai(
                prompt=prompt,
                task_type=task_type,
                system_prompt=system_prompt,
                temperature=temperature,
                max_tokens=max_tokens,
            )
        
        payload = {
            "model": model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature
            }
        }
        
        if system_prompt:
            payload["system"] = system_prompt
        
        if max_tokens:
            payload["options"]["num_predict"] = max_tokens
        
        try:
            response = await self.client.post(
                f"{self.base_url}/api/generate",
                json=payload
            )
            response.raise_for_status()
            result = response.json()
            
            return {
                "success": True,
                "model_used": model,
                "response": result.get("response", ""),
                "total_duration": result.get("total_duration"),
                "load_duration": result.get("load_duration"),
                "prompt_eval_count": result.get("prompt_eval_count"),
                "eval_count": result.get("eval_count")
            }
            
        except httpx.HTTPError as e:
            return {
                "success": False,
                "error": str(e),
                "model_used": model
            }

    async def _generate_openai(
        self,
        prompt: str,
        task_type: TaskType,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Generate completion using OpenAI-compatible chat completions endpoint."""
        if not self.openai_api_key:
            return {
                "success": False,
                "error": "OPENAI_API_KEY is not set while LLM_PROVIDER=openai",
                "model_used": self.openai_model_default,
            }

        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        payload: Dict[str, Any] = {
            "model": self.openai_model_default,
            "messages": messages,
            "temperature": temperature,
        }
        if max_tokens is not None:
            payload["max_tokens"] = max_tokens

        try:
            response = await self.client.post(
                f"{self.openai_base_url}/chat/completions",
                headers={"Authorization": f"Bearer {self.openai_api_key}"},
                json=payload,
            )
            response.raise_for_status()
            result = response.json()
            content = (
                result.get("choices", [{}])[0]
                .get("message", {})
                .get("content", "")
            )
            usage = result.get("usage", {})

            return {
                "success": True,
                "model_used": self.openai_model_default,
                "response": content,
                "prompt_eval_count": usage.get("prompt_tokens"),
                "eval_count": usage.get("completion_tokens"),
                "provider": "openai",
            }
        except httpx.HTTPError as e:
            return {
                "success": False,
                "error": str(e),
                "model_used": self.openai_model_default,
                "provider": "openai",
            }
    
    async def chat(
        self,
        messages: List[Dict[str, str]],
        task_type: TaskType,
        content_type: Optional[str] = None,
        temperature: float = 0.7
    ) -> Dict[str, Any]:
        """
        Chat completion using Ollama
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            task_type: Type of task for model selection
            content_type: Optional content type hint
            temperature: Temperature for generation
            
        Returns:
            Chat response with metadata
        """
        model = self.select_model(task_type, content_type)

        if self.provider == "openai":
            if not self.openai_api_key:
                return {
                    "success": False,
                    "error": "OPENAI_API_KEY is not set while LLM_PROVIDER=openai",
                    "model_used": self.openai_model_default,
                }

            payload: Dict[str, Any] = {
                "model": self.openai_model_default,
                "messages": messages,
                "temperature": temperature,
            }

            try:
                response = await self.client.post(
                    f"{self.openai_base_url}/chat/completions",
                    headers={"Authorization": f"Bearer {self.openai_api_key}"},
                    json=payload,
                )
                response.raise_for_status()
                data = response.json()
                return {
                    "success": True,
                    "model_used": self.openai_model_default,
                    "message": data.get("choices", [{}])[0].get("message", {}),
                    "provider": "openai",
                }
            except httpx.HTTPError as e:
                return {
                    "success": False,
                    "error": str(e),
                    "model_used": self.openai_model_default,
                    "provider": "openai",
                }
        
        payload = {
            "model": model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": temperature
            }
        }
        
        try:
            response = await self.client.post(
                f"{self.base_url}/api/chat",
                json=payload
            )
            response.raise_for_status()
            result = response.json()
            
            return {
                "success": True,
                "model_used": model,
                "message": result.get("message", {}),
                "total_duration": result.get("total_duration"),
                "load_duration": result.get("load_duration")
            }
            
        except httpx.HTTPError as e:
            return {
                "success": False,
                "error": str(e),
                "model_used": model
            }
    
    async def check_health(self) -> bool:
        """
        Check if Ollama service is running
        
        Returns:
            True if service is healthy, False otherwise
        """
        if self.provider == "openai":
            return bool(self.openai_api_key)

        try:
            response = await self.client.get(f"{self.base_url}/api/tags")
            return response.status_code == 200
        except Exception:
            return False
    
    async def list_models(self) -> List[str]:
        """
        List available models in Ollama
        
        Returns:
            List of model names
        """
        if self.provider == "openai":
            return [self.openai_model_default]

        try:
            response = await self.client.get(f"{self.base_url}/api/tags")
            response.raise_for_status()
            data = response.json()
            return [model["name"] for model in data.get("models", [])]
        except Exception:
            return []
    
    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()


# Global instance
ollama_client = OllamaClient()
