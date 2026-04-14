"""
Prompt templates for LLM generation
"""

# Course Generation Prompts
COURSE_BUILDER_PROMPT = """You are an expert instructional designer. Create a structured course outline based on the following information:

Title: {title}
Description: {description}
Target Audience: {target_audience}
Skill Level: {skill_level}
Goals: {goals}

Generate a comprehensive course structure with:
1. Course overview and learning objectives
2. Suggested module breakdown (3-8 modules)
3. Key topics per module
4. Estimated total duration

Return the response in JSON format with clear structure.
"""

MODULE_BUILDER_PROMPT = """You are designing a course module. Create a detailed module plan:

Module Title: {title}
Module Description: {description}
Mastery Level: {mastery_level}
Target Duration: {estimated_duration} minutes

Generate:
1. Module overview
2. Learning outcomes
3. Suggested learning units (3-6 units)
4. Progression path
5. Assessment strategy

Return as JSON.
"""

# Lesson Generation Prompts
LESSON_GENERATOR_PROMPT = """You are an expert educator creating a {lesson_type} lesson.

Learning Unit: {lu_title}
Description: {lu_description}
Learning Outcomes: {learning_outcomes}
Learner Profile:
- Skill Level: {skill_level}
- Learning Preference: {learning_preference}
- Context: {context}
- Pace: {learning_pace}

Create an engaging lesson with:
1. Opening hook (curiosity-driven)
2. Concept explanation (clear, with examples)
3. Real-world applications
4. Practice opportunities
5. Reflection prompts
6. Summary and key takeaways

Make it pedagogically sound and engaging. Adapt to the learner's profile.
"""

MINDMAP_GENERATOR_PROMPT = """Generate a hierarchical mindmap for this lesson:

Topic: {topic}
Key Concepts: {concepts}

Create a JSON mindmap structure with:
- Central topic
- Main branches (3-5)
- Sub-branches for each main concept
- Visual hierarchy

Format as tree structure.
"""

MENTOR_SCRIPT_PROMPT = """You are writing a cinematic teaching script for a mentor to deliver live.

Topic: {topic}
Learning Outcomes: {outcomes}
Learner Level: {skill_level}

Write a screenplay-style script with:
1. Opening hook (story/question)
2. Setup → Conflict → Resolution narrative arc
3. Anticipated student confusions with responses
4. Whiteboard prompts and visual cues
5. Metaphors and analogies
6. Callbacks to earlier lessons
7. Timing guidance for each section

Make it engaging, memorable, and theatrical.
"""

# Assessment Generation Prompts
ASSESSMENT_GENERATOR_PROMPT = """Generate {num_questions} {assessment_type} questions for assessment.

Learning Unit: {lu_title}
Learning Outcomes: {learning_outcomes}
Bloom's Taxonomy Levels: {bloom_levels}

For each question:
1. Map to specific learning outcome
2. Specify Bloom's level
3. Include difficulty rating (1-5)
4. Provide correct answer/rubric
5. Add explanation

Ensure balanced distribution across Bloom's levels.
Return as JSON array.
"""

SCENARIO_ASSESSMENT_PROMPT = """Create a scenario-based assessment with real-world application.

Topic: {topic}
Context: {context}
Skill Level: {skill_level}

Generate:
1. Realistic scenario description
2. Multi-step problem requiring analysis
3. Decision points
4. Assessment rubric
5. Sample solution approach
6. Common pitfalls to watch for

Make it industry-relevant and thought-provoking.
"""

# Adaptive Learning Prompts
DIFFICULTY_ADJUSTMENT_PROMPT = """Analyze learner performance and suggest difficulty adjustment.

Current Mastery: {current_mastery}
Recent Performance: {recent_performance}
Struggle Points: {struggle_points}

Recommend:
1. Next difficulty level (easier/same/harder)
2. Specific concepts to review
3. Recommended learning path adjustments
4. Estimated time for mastery

Return as JSON.
"""

REMEDIAL_CONTENT_PROMPT = """Generate remedial content for weak areas.

Weak Concepts: {weak_areas}
Misunderstood Topics: {misunderstood}
Original Learning Style: {learning_style}

Create:
1. Simplified explanations
2. Alternative metaphors/analogies
3. Step-by-step breakdown
4. Visual aids description
5. Practice problems (easier)

Focus on clarity and building confidence.
"""

# Localization Prompts
TRANSLATION_PROMPT = """Translate and culturally adapt this educational content:

Original Content: {content}
Target Language: {target_language}
Cultural Context: {cultural_context}

Translate while:
1. Maintaining pedagogical clarity
2. Adapting examples to local context
3. Replacing culturally-specific references
4. Adjusting idioms and metaphors
5. Preserving technical accuracy

Return translated content.
"""

# Bloom's Taxonomy Classification
BLOOMS_CLASSIFICATION_PROMPT = """Classify this learning objective using Bloom's Taxonomy.

Objective: {objective}

Determine:
1. Bloom's level (Remember, Understand, Apply, Analyze, Evaluate, Create)
2. Action verbs used
3. Cognitive demand
4. Suggested assessment type

Return classification with confidence score.
"""

# LMS Export Prompts
LMS_EXPORT_FORMAT_PROMPT = """Convert this lesson content to Markdown with inline JSX.

Content: {content}
Interactions: {interactions}

CRITICAL RULES:
1. Use Markdown for text content
2. Embed JSX components inline (NO imports)
3. NEVER use const, let, or var declarations
4. Hardcode all values directly in JSX
5. Keep JSX simple and LMS-compatible

Example format:
```markdown
# Lesson Title

Regular markdown content here...

<div style="padding: 20px; border: 1px solid #ccc;">
  <h3>Interactive Element</h3>
  <button onClick={() => console.log('Clicked')}>Click Me</button>
</div>

More content...

<Quiz questions={[
  {q: "Question 1?", a: "Answer 1"},
  {q: "Question 2?", a: "Answer 2"}
]} />
```

Convert the lesson following these rules exactly.
"""


def get_prompt(template_name: str, **kwargs) -> str:
    """
    Get a formatted prompt template
    
    Args:
        template_name: Name of the template
        **kwargs: Template variables
        
    Returns:
        Formatted prompt string
    """
    templates = {
        "course_builder": COURSE_BUILDER_PROMPT,
        "module_builder": MODULE_BUILDER_PROMPT,
        "lesson_generator": LESSON_GENERATOR_PROMPT,
        "mindmap_generator": MINDMAP_GENERATOR_PROMPT,
        "mentor_script": MENTOR_SCRIPT_PROMPT,
        "assessment_generator": ASSESSMENT_GENERATOR_PROMPT,
        "scenario_assessment": SCENARIO_ASSESSMENT_PROMPT,
        "difficulty_adjustment": DIFFICULTY_ADJUSTMENT_PROMPT,
        "remedial_content": REMEDIAL_CONTENT_PROMPT,
        "translation": TRANSLATION_PROMPT,
        "blooms_classification": BLOOMS_CLASSIFICATION_PROMPT,
        "lms_export_format": LMS_EXPORT_FORMAT_PROMPT
    }
    
    template = templates.get(template_name, "")
    return template.format(**kwargs)
