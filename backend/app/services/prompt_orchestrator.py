"""Prompt Orchestrator - Centralized LLM prompt management and routing."""
from typing import Dict, Any, Optional, List
from enum import Enum
from dataclasses import dataclass
import json

from app.llm.ollama_client import ollama_client, TaskType


class ContentCategory(Enum):
    """Categories of content for intelligent model routing."""
    PROGRAMMING = "programming"
    CONCEPTUAL = "conceptual"
    ASSESSMENT = "assessment"
    SCENARIO = "scenario"
    TRANSLATION = "translation"
    CREATIVE = "creative"


@dataclass
class PromptConfig:
    """Configuration for prompt execution."""
    template: str
    task_type: TaskType
    temperature: float = 0.7
    max_tokens: int = 2000
    system_prompt: Optional[str] = None
    model_override: Optional[str] = None


class PromptOrchestrator:
    """Centralized service for managing and executing LLM prompts."""
    
    # Programming-related keywords
    PROGRAMMING_KEYWORDS = [
        "python", "java", "javascript", "typescript", "c++", "c#", "ruby", "go",
        "rust", "php", "swift", "kotlin", "code", "function", "class", "method",
        "algorithm", "data structure", "api", "sql", "html", "css", "react",
        "angular", "vue", "django", "flask", "spring", "node.js"
    ]
    
    # Model selection rules
    MODEL_RULES = {
        ContentCategory.PROGRAMMING: "codellama:7b-instruct",
        ContentCategory.ASSESSMENT: "llama3.2:1b",
        ContentCategory.SCENARIO: "llama3.2:3b",
        ContentCategory.CONCEPTUAL: "llama3.2:3b",
        ContentCategory.TRANSLATION: "llama3.2:3b",
        ContentCategory.CREATIVE: "llama3.2:3b"
    }
    
    @staticmethod
    def detect_content_category(
        content: str,
        context: Dict[str, Any] = None
    ) -> ContentCategory:
        """Intelligently detect content category for optimal model routing."""
        
        content_lower = content.lower()
        context = context or {}
        
        # Check for explicit category in context
        if "category" in context:
            try:
                return ContentCategory(context["category"])
            except ValueError:
                pass
        
        # Detect programming content
        programming_score = sum(
            1 for keyword in PromptOrchestrator.PROGRAMMING_KEYWORDS
            if keyword in content_lower
        )
        
        if programming_score >= 2:
            return ContentCategory.PROGRAMMING
        
        # Detect assessment content
        assessment_indicators = [
            "question", "quiz", "test", "assess", "mcq", "multiple choice",
            "true/false", "exam", "evaluation"
        ]
        if any(indicator in content_lower for indicator in assessment_indicators):
            return ContentCategory.ASSESSMENT
        
        # Detect scenario-based content
        scenario_indicators = [
            "scenario", "case study", "real-world", "situation", "problem solving",
            "decision making", "case", "context"
        ]
        if any(indicator in content_lower for indicator in scenario_indicators):
            return ContentCategory.SCENARIO
        
        # Detect translation content
        if any(word in content_lower for word in ["translate", "translation", "language"]):
            return ContentCategory.TRANSLATION
        
        # Default to conceptual
        return ContentCategory.CONCEPTUAL
    
    @staticmethod
    def select_model(
        category: ContentCategory,
        override: Optional[str] = None
    ) -> str:
        """Select appropriate model based on content category."""
        
        if override:
            return override
        
        return PromptOrchestrator.MODEL_RULES.get(
            category,
            "llama3.2:3b"  # Default model
        )
    
    @staticmethod
    async def execute_prompt(
        prompt_template: str,
        variables: Dict[str, Any],
        config: PromptConfig = None,
        auto_detect_category: bool = True
    ) -> Dict[str, Any]:
        """Execute a prompt with variable substitution and intelligent routing."""
        
        # Format prompt with variables
        try:
            formatted_prompt = prompt_template.format(**variables)
        except KeyError as e:
            return {
                "success": False,
                "error": f"Missing template variable: {e}"
            }
        
        # Use provided config or create default
        if config is None:
            config = PromptConfig(
                template=prompt_template,
                task_type=TaskType.CONCEPTUAL,
                temperature=0.7,
                max_tokens=2000
            )
        
        # Auto-detect category if enabled
        if auto_detect_category:
            category = PromptOrchestrator.detect_content_category(
                formatted_prompt,
                context=variables
            )
            selected_model = PromptOrchestrator.select_model(
                category,
                override=config.model_override
            )
        else:
            selected_model = config.model_override
        
        # Execute with Ollama client
        result = await ollama_client.generate(
            prompt=formatted_prompt,
            task_type=config.task_type,
            content_type=variables.get("content_type", "general"),
            system_prompt=config.system_prompt,
            temperature=config.temperature,
            max_tokens=config.max_tokens,
            model_override=selected_model
        )
        
        # Add routing metadata
        if result["success"]:
            result["routing_metadata"] = {
                "detected_category": category.value if auto_detect_category else "manual",
                "selected_model": selected_model,
                "template_variables": list(variables.keys())
            }
        
        return result
    
    @staticmethod
    async def execute_batch_prompts(
        prompts: List[Dict[str, Any]],
        max_concurrent: int = 3
    ) -> List[Dict[str, Any]]:
        """Execute multiple prompts with concurrency control."""
        
        import asyncio
        
        results = []
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def execute_with_semaphore(prompt_data):
            async with semaphore:
                return await PromptOrchestrator.execute_prompt(
                    prompt_template=prompt_data["template"],
                    variables=prompt_data["variables"],
                    config=prompt_data.get("config"),
                    auto_detect_category=prompt_data.get("auto_detect", True)
                )
        
        tasks = [execute_with_semaphore(p) for p in prompts]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Handle exceptions
        processed_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                processed_results.append({
                    "success": False,
                    "error": str(result),
                    "prompt_index": i
                })
            else:
                processed_results.append(result)
        
        return processed_results
    
    @staticmethod
    def create_config(
        task_type: str = "conceptual",
        temperature: float = 0.7,
        max_tokens: int = 2000,
        system_prompt: Optional[str] = None,
        model: Optional[str] = None
    ) -> PromptConfig:
        """Create a prompt configuration."""
        
        # Map string task type to enum
        task_type_map = {
            "programming": TaskType.PROGRAMMING,
            "conceptual": TaskType.CONCEPTUAL,
            "assessment": TaskType.ASSESSMENT,
            "scenario": TaskType.SCENARIO
        }
        
        task_enum = task_type_map.get(task_type.lower(), TaskType.CONCEPTUAL)
        
        return PromptConfig(
            template="",  # Will be set when executing
            task_type=task_enum,
            temperature=temperature,
            max_tokens=max_tokens,
            system_prompt=system_prompt,
            model_override=model
        )
    
    @staticmethod
    async def validate_prompt_template(
        template: str,
        required_variables: List[str]
    ) -> Dict[str, Any]:
        """Validate a prompt template for completeness."""
        
        import re
        
        # Extract variables from template
        template_vars = set(re.findall(r'\{(\w+)\}', template))
        required_vars = set(required_variables)
        
        missing_vars = required_vars - template_vars
        extra_vars = template_vars - required_vars
        
        is_valid = len(missing_vars) == 0
        
        return {
            "valid": is_valid,
            "template_variables": list(template_vars),
            "required_variables": list(required_vars),
            "missing_variables": list(missing_vars),
            "extra_variables": list(extra_vars),
            "warnings": [
                f"Missing required variable: {var}" for var in missing_vars
            ] + [
                f"Unexpected variable in template: {var}" for var in extra_vars
            ]
        }
    
    @staticmethod
    def get_suggested_config(
        content_description: str
    ) -> Dict[str, Any]:
        """Get suggested configuration based on content description."""
        
        category = PromptOrchestrator.detect_content_category(content_description)
        
        # Category-specific recommendations
        recommendations = {
            ContentCategory.PROGRAMMING: {
                "temperature": 0.3,
                "max_tokens": 3000,
                "system_prompt": "You are an expert programming instructor. Provide clear, accurate code examples with explanations.",
                "suggested_model": "codellama:7b-instruct"
            },
            ContentCategory.ASSESSMENT: {
                "temperature": 0.5,
                "max_tokens": 2000,
                "system_prompt": "You are an assessment designer. Create clear, fair questions that test understanding.",
                "suggested_model": "llama3.2:1b"
            },
            ContentCategory.SCENARIO: {
                "temperature": 0.7,
                "max_tokens": 2500,
                "system_prompt": "You are creating realistic scenarios for learning. Make them engaging and practical.",
                "suggested_model": "llama3.2:3b"
            },
            ContentCategory.CONCEPTUAL: {
                "temperature": 0.7,
                "max_tokens": 2000,
                "system_prompt": "You are an expert educator. Explain concepts clearly and engagingly.",
                "suggested_model": "llama3.2:3b"
            },
            ContentCategory.TRANSLATION: {
                "temperature": 0.3,
                "max_tokens": 3000,
                "system_prompt": "You are a translator for educational content. Maintain accuracy and cultural appropriateness.",
                "suggested_model": "llama3.2:3b"
            },
            ContentCategory.CREATIVE: {
                "temperature": 0.8,
                "max_tokens": 2500,
                "system_prompt": "You are a creative content developer. Generate engaging, original educational content.",
                "suggested_model": "llama3.2:3b"
            }
        }
        
        return {
            "detected_category": category.value,
            "recommendations": recommendations.get(category, recommendations[ContentCategory.CONCEPTUAL])
        }
    
    @staticmethod
    async def test_prompt(
        template: str,
        sample_variables: Dict[str, Any],
        expected_keywords: List[str] = None
    ) -> Dict[str, Any]:
        """Test a prompt template with sample data."""
        
        result = await PromptOrchestrator.execute_prompt(
            prompt_template=template,
            variables=sample_variables
        )
        
        if not result["success"]:
            return result
        
        # Check for expected keywords in response
        response = result.get("response", "")
        keyword_matches = {}
        
        if expected_keywords:
            for keyword in expected_keywords:
                keyword_matches[keyword] = keyword.lower() in response.lower()
        
        return {
            "success": True,
            "response": response,
            "response_length": len(response),
            "model_used": result.get("model_used"),
            "keyword_matches": keyword_matches,
            "all_keywords_found": all(keyword_matches.values()) if keyword_matches else None,
            "routing_metadata": result.get("routing_metadata", {})
        }
    
    @staticmethod
    def get_statistics() -> Dict[str, Any]:
        """Get statistics about prompt orchestration."""
        # This would ideally track usage statistics over time
        # For now, return configuration information
        
        return {
            "supported_categories": [c.value for c in ContentCategory],
            "model_mappings": {
                cat.value: PromptOrchestrator.MODEL_RULES[cat]
                for cat in ContentCategory
            },
            "programming_keywords_count": len(PromptOrchestrator.PROGRAMMING_KEYWORDS)
        }
