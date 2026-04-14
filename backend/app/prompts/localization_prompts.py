"""Prompt templates for content localization."""

LOCALIZATION_SYSTEM_PROMPT = """You are an expert in educational content localization and cultural adaptation.
Ensure translations are:
- Culturally appropriate
- Pedagogically sound in target language/culture
- Use relevant local examples
- Maintain learning objectives
- Adapt idioms and metaphors
- Consider local educational contexts"""

def create_localization_prompt(
    content: str,
    target_language: str,
    target_region: str = None,
    preserve_code: bool = False
) -> str:
    """Create prompt for content localization."""
    
    region_context = f" (specifically for {target_region})" if target_region else ""
    code_note = "\n\n**Important**: Preserve all code examples exactly as-is. Only translate comments and explanations." if preserve_code else ""
    
    return f"""Localize the following educational content to {target_language}{region_context}.

Original Content:
{content}

Localization Guidelines:
1. **Translate** all text naturally (not word-for-word)
2. **Adapt** cultural references and examples to local context
3. **Replace** region-specific metaphors with equivalent local ones
4. **Maintain** technical terminology appropriately (translate or keep English as appropriate)
5. **Preserve** formatting, structure, and markdown
6. **Keep** learning objectives and educational intent
7. **Adjust** for cultural norms in education{code_note}

Provide the fully localized version maintaining all original structure and formatting."""


CULTURAL_ADAPTATION_PROMPT = """Adapt this lesson for cultural relevance in: {target_culture}

Original Lesson:
{lesson_content}

Cultural Adaptation Required:
1. **Examples**: Replace with locally relevant scenarios
2. **References**: Update pop culture, historical, sports references
3. **Measurement Units**: Convert if needed (metric/imperial)
4. **Currency**: Use local currency in examples
5. **Names**: Use culturally appropriate names in examples
6. **Holidays/Seasons**: Adapt timing references
7. **Social Norms**: Respect local customs and values

Ensure the lesson resonates with {target_culture} learners while maintaining educational value."""


MULTILINGUAL_GLOSSARY_PROMPT = """Create a multilingual glossary for: {course_title}

Languages: {target_languages}

Extract and translate:
1. **Key Terms** (30-50 terms)
2. **Definitions** (clear, concise)
3. **Usage Examples** (in context)
4. **Related Terms** (connections)

For each term provide:
- English term
- Translation in each target language
- Simple definition (1-2 sentences)
- Example sentence
- Related concepts

Format as structured glossary suitable for learner reference."""
