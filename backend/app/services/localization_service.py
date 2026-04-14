"""Localization and Cultural Adaptation Service."""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from datetime import datetime
import json
import re

from app.models import Course, Module, LearningUnit, Lesson, Assessment
from app.llm.ollama_client import ollama_client, TaskType


class LocalizationService:
    """Service for multi-language support and cultural adaptation."""
    
    # Supported languages with RTL flag
    SUPPORTED_LANGUAGES = {
        "en": {"name": "English", "rtl": False, "locale": "en-US"},
        "es": {"name": "Spanish", "rtl": False, "locale": "es-ES"},
        "fr": {"name": "French", "rtl": False, "locale": "fr-FR"},
        "de": {"name": "German", "rtl": False, "locale": "de-DE"},
        "zh": {"name": "Chinese", "rtl": False, "locale": "zh-CN"},
        "ja": {"name": "Japanese", "rtl": False, "locale": "ja-JP"},
        "ar": {"name": "Arabic", "rtl": True, "locale": "ar-SA"},
        "he": {"name": "Hebrew", "rtl": True, "locale": "he-IL"},
        "hi": {"name": "Hindi", "rtl": False, "locale": "hi-IN"},
        "pt": {"name": "Portuguese", "rtl": False, "locale": "pt-BR"},
        "ru": {"name": "Russian", "rtl": False, "locale": "ru-RU"},
    }
    
    # Cultural context mappings
    CULTURAL_CONTEXTS = {
        "currency": {
            "en-US": "USD ($)",
            "en-GB": "GBP (£)",
            "es-ES": "EUR (€)",
            "ja-JP": "JPY (¥)",
            "zh-CN": "CNY (¥)",
            "ar-SA": "SAR (﷼)",
        },
        "date_format": {
            "en-US": "MM/DD/YYYY",
            "en-GB": "DD/MM/YYYY",
            "zh-CN": "YYYY-MM-DD",
            "ja-JP": "YYYY年MM月DD日",
        },
        "measurement": {
            "en-US": "imperial",
            "default": "metric"
        }
    }
    
    @staticmethod
    async def translate_content(
        content: str,
        source_language: str = "en",
        target_language: str = "es",
        content_type: str = "lesson"
    ) -> Dict[str, Any]:
        """Translate content to target language using LLM."""
        
        if source_language == target_language:
            return {
                "success": True,
                "translated_content": content,
                "source_language": source_language,
                "target_language": target_language
            }
        
        target_lang_info = LocalizationService.SUPPORTED_LANGUAGES.get(target_language, {})
        target_lang_name = target_lang_info.get("name", target_language)
        is_rtl = target_lang_info.get("rtl", False)
        
        prompt = f"""Translate the following educational {content_type} content from English to {target_lang_name}.

Important guidelines:
1. Preserve all technical terms and concepts
2. Maintain educational tone and clarity
3. Keep code snippets in their original form
4. Adapt examples to be culturally relevant for {target_lang_name} speakers
5. Preserve formatting (headings, lists, code blocks)
{"6. Format for right-to-left (RTL) reading" if is_rtl else ""}

Content to translate:
{content[:3000]}  

Provide only the translated content, maintaining the same structure."""

        result = await ollama_client.generate(
            prompt=prompt,
            task_type=TaskType.CONCEPTUAL,
            content_type="translation",
            temperature=0.3,  # Lower temperature for more accurate translation
            max_tokens=4000
        )
        
        if not result["success"]:
            return {
                "success": False,
                "error": result.get("error"),
                "source_language": source_language,
                "target_language": target_language
            }
        
        return {
            "success": True,
            "translated_content": result["response"],
            "source_language": source_language,
            "target_language": target_language,
            "is_rtl": is_rtl,
            "metadata": {
                "model_used": result.get("model_used"),
                "translation_time": result.get("total_duration")
            }
        }
    
    @staticmethod
    async def adapt_cultural_context(
        content: str,
        target_locale: str = "en-US",
        learner_context: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """Adapt content to cultural context of target audience."""
        
        learner_context = learner_context or {}
        country = learner_context.get("country", target_locale.split("-")[1] if "-" in target_locale else "US")
        
        # Get cultural preferences
        currency = LocalizationService.CULTURAL_CONTEXTS["currency"].get(
            target_locale, "USD ($)"
        )
        date_format = LocalizationService.CULTURAL_CONTEXTS["date_format"].get(
            target_locale, "MM/DD/YYYY"
        )
        measurement_system = LocalizationService.CULTURAL_CONTEXTS["measurement"].get(
            target_locale.split("-")[0], "metric"
        )
        
        prompt = f"""Adapt the following educational content to be culturally relevant for learners in {country} ({target_locale}).

Cultural Adaptation Guidelines:
1. Replace currency references with {currency}
2. Use {date_format} date format
3. Convert measurements to {measurement_system} system
4. Replace region-specific examples (holidays, brands, locations) with equivalents familiar to {country}
5. Use culturally appropriate analogies and metaphors
6. Maintain educational integrity and technical accuracy
7. Be sensitive to cultural norms and values

Original Content:
{content[:3000]}

Provide the culturally adapted version, maintaining the same educational objectives."""

        result = await ollama_client.generate(
            prompt=prompt,
            task_type=TaskType.CONCEPTUAL,
            content_type="cultural_adaptation",
            temperature=0.5,
            max_tokens=4000
        )
        
        if not result["success"]:
            return {
                "success": False,
                "error": result.get("error")
            }
        
        return {
            "success": True,
            "adapted_content": result["response"],
            "target_locale": target_locale,
            "adaptations": {
                "currency": currency,
                "date_format": date_format,
                "measurement_system": measurement_system,
                "country": country
            },
            "metadata": {
                "model_used": result.get("model_used")
            }
        }
    
    @staticmethod
    async def localize_course(
        db: Session,
        course_id: int,
        target_language: str,
        target_locale: str = None,
        include_cultural_adaptation: bool = True
    ) -> Dict[str, Any]:
        """Localize entire course to target language and culture."""
        
        course = db.query(Course).filter(Course.id == course_id).first()
        if not course:
            raise ValueError("Course not found")
        
        if not target_locale:
            target_locale = LocalizationService.SUPPORTED_LANGUAGES.get(
                target_language, {}
            ).get("locale", f"{target_language}-XX")
        
        localized_items = []
        errors = []
        
        # Translate course metadata
        try:
            course_translation = await LocalizationService.translate_content(
                f"Title: {course.title}\n\nDescription: {course.description}",
                target_language=target_language,
                content_type="course_metadata"
            )
            localized_items.append({
                "type": "course",
                "id": course.id,
                "status": "success"
            })
        except Exception as e:
            errors.append({"type": "course", "id": course.id, "error": str(e)})
        
        # Get all modules
        modules = db.query(Module).filter(Module.course_id == course_id).all()
        
        for module in modules:
            try:
                # Translate module
                module_content = f"Title: {module.title}\n\nDescription: {module.description}"
                module_translation = await LocalizationService.translate_content(
                    module_content,
                    target_language=target_language,
                    content_type="module"
                )
                
                # Get learning units
                units = db.query(LearningUnit).filter(
                    LearningUnit.module_id == module.id
                ).all()
                
                for unit in units:
                    # Translate learning unit
                    unit_content = f"Title: {unit.title}\nObjectives: {unit.objectives}"
                    unit_translation = await LocalizationService.translate_content(
                        unit_content,
                        target_language=target_language,
                        content_type="learning_unit"
                    )
                    
                    # Translate lessons
                    lessons = db.query(Lesson).filter(
                        Lesson.learning_unit_id == unit.id
                    ).all()
                    
                    for lesson in lessons:
                        lesson_translation = await LocalizationService.translate_content(
                            lesson.content,
                            target_language=target_language,
                            content_type="lesson"
                        )
                        
                        # Apply cultural adaptation if requested
                        if include_cultural_adaptation:
                            adapted = await LocalizationService.adapt_cultural_context(
                                lesson_translation["translated_content"],
                                target_locale=target_locale
                            )
                            final_content = adapted.get("adapted_content", lesson_translation["translated_content"])
                        else:
                            final_content = lesson_translation["translated_content"]
                        
                        # Store localized version in metadata
                        if lesson.metadata:
                            metadata = json.loads(lesson.metadata) if isinstance(lesson.metadata, str) else lesson.metadata
                        else:
                            metadata = {}
                        
                        if "localizations" not in metadata:
                            metadata["localizations"] = {}
                        
                        metadata["localizations"][target_language] = {
                            "content": final_content,
                            "locale": target_locale,
                            "translated_at": datetime.utcnow().isoformat()
                        }
                        
                        lesson.metadata = json.dumps(metadata)
                    
                    localized_items.append({
                        "type": "learning_unit",
                        "id": unit.id,
                        "lessons_count": len(lessons)
                    })
                
            except Exception as e:
                errors.append({"type": "module", "id": module.id, "error": str(e)})
        
        db.commit()
        
        return {
            "success": len(errors) == 0,
            "course_id": course_id,
            "target_language": target_language,
            "target_locale": target_locale,
            "localized_items": localized_items,
            "errors": errors,
            "summary": {
                "total_items": len(localized_items),
                "failed_items": len(errors),
                "cultural_adaptation": include_cultural_adaptation
            }
        }
    
    @staticmethod
    def detect_rtl_language(language_code: str) -> bool:
        """Check if language requires RTL formatting."""
        lang_info = LocalizationService.SUPPORTED_LANGUAGES.get(language_code, {})
        return lang_info.get("rtl", False)
    
    @staticmethod
    def get_supported_languages() -> List[Dict[str, Any]]:
        """Get list of supported languages."""
        return [
            {
                "code": code,
                "name": info["name"],
                "locale": info["locale"],
                "rtl": info["rtl"]
            }
            for code, info in LocalizationService.SUPPORTED_LANGUAGES.items()
        ]
    
    @staticmethod
    async def generate_multilingual_examples(
        concept: str,
        languages: List[str],
        context: str = "programming"
    ) -> Dict[str, Any]:
        """Generate culturally appropriate examples for concept in multiple languages."""
        
        examples = {}
        
        for lang in languages:
            lang_info = LocalizationService.SUPPORTED_LANGUAGES.get(lang, {})
            lang_name = lang_info.get("name", lang)
            locale = lang_info.get("locale", f"{lang}-XX")
            
            prompt = f"""Generate a culturally relevant example for teaching the concept of "{concept}" to {lang_name}-speaking learners ({locale}).

Requirements:
1. Use examples from everyday life familiar to {lang_name} speakers
2. Reference appropriate cultural contexts (local brands, locations, customs)
3. Keep technical accuracy
4. Make it relatable and engaging
5. Use appropriate units of measurement and currency for {locale}

Provide a practical, real-world example that would resonate with learners from this cultural background."""

            result = await ollama_client.generate(
                prompt=prompt,
                task_type=TaskType.CONCEPTUAL,
                content_type="example_generation",
                temperature=0.7,
                max_tokens=800
            )
            
            if result["success"]:
                examples[lang] = {
                    "language": lang_name,
                    "locale": locale,
                    "example": result["response"],
                    "rtl": lang_info.get("rtl", False)
                }
        
        return {
            "concept": concept,
            "context": context,
            "examples": examples,
            "total_languages": len(examples)
        }
    
    @staticmethod
    def format_for_rtl(content: str, wrap_in_div: bool = True) -> str:
        """Format content for RTL display."""
        # Preserve code blocks from RTL formatting
        code_blocks = re.findall(r'```[\s\S]*?```', content)
        
        # Replace code blocks with placeholders
        for i, block in enumerate(code_blocks):
            content = content.replace(block, f"___CODE_BLOCK_{i}___")
        
        # Apply RTL formatting
        if wrap_in_div:
            formatted = f'<div dir="rtl" style="text-align: right;">\n{content}\n</div>'
        else:
            formatted = content
        
        # Restore code blocks (keep them LTR)
        for i, block in enumerate(code_blocks):
            ltr_block = f'<div dir="ltr">\n{block}\n</div>'
            formatted = formatted.replace(f"___CODE_BLOCK_{i}___", ltr_block)
        
        return formatted
