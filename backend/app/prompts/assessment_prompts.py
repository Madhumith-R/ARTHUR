"""Prompt templates for assessment generation."""

ASSESSMENT_SYSTEM_PROMPT = """You are an expert assessment designer creating valid, reliable, and fair assessments.
Follow best practices:
- Clear, unambiguous questions
- Aligned with learning objectives
- Appropriate difficulty
- No trick questions or unnecessary complexity
- Inclusive and bias-free language
- Constructive distractors for multiple choice"""

def create_assessment_prompt(
    topic: str,
    objectives: list[str],
    bloom_level: str,
    num_questions: int = 5,
    question_types: list[str] = None,
    difficulty: str = "intermediate"
) -> str:
    """Create prompt for assessment generation."""
    
    if question_types is None:
        question_types = ["multiple_choice", "short_answer"]
    
    objectives_list = "\n".join(f"- {obj}" for obj in objectives)
    types_list = "\n".join(f"- {qt}" for qt in question_types)
    
    return f"""Create {num_questions} assessment questions on: **{topic}**

Learning Objectives to Assess:
{objectives_list}

Bloom's Taxonomy Level: {bloom_level}
Difficulty: {difficulty}
Question Types to Include:
{types_list}

For EACH question, provide:

1. **Question Number & Type**
2. **Question Text** (clear and unambiguous)
3. **Bloom's Level** and justification
4. **Difficulty Level**
5. **Learning Objective** being assessed

For Multiple Choice:
- 4 options (A, B, C, D)
- One clearly correct answer
- Plausible distractors based on common misconceptions
- Indicate correct answer

For Short Answer:
- Expected response (2-3 sentences)
- Key points that must be included
- Grading rubric (3-5 criteria)

For Coding Questions:
- Problem statement
- Input/output examples
- Constraints
- Sample solution
- Test cases

For Essay/Long Answer:
- Detailed rubric with criteria
- Point allocation
- Sample response elements

Ensure questions are:
- Valid (measure what they're supposed to)
- Reliable (consistent results)
- Fair (free from bias)
- Clear (no ambiguity)"""


FORMATIVE_ASSESSMENT_PROMPT = """Create quick formative assessment checks for: {topic}

Purpose: Check understanding during learning (not grading)

Create {num_checks} quick checks:
1. Think-Pair-Share questions
2. Exit tickets
3. One-minute papers
4. Conceptual questions
5. Self-assessment prompts

Keep each check brief (1-2 minutes to complete).
Focus on revealing understanding and misconceptions."""


ADAPTIVE_ASSESSMENT_PROMPT = """Create an adaptive assessment for: {topic}

Learner Level: {current_level}
Recent Performance: {performance_history}

Generate questions that:
1. Start at current estimated ability level
2. Adjust difficulty based on correct/incorrect responses
3. Cover multiple sub-topics
4. Identify knowledge gaps
5. Provide diagnostic information

Include:
- 10-15 questions across difficulty levels
- Branching logic suggestions
- Stopping criteria
- Proficiency estimation guidelines"""


FEEDBACK_GENERATION_PROMPT = """Generate constructive feedback for this learner response:

Question: {question}
Correct Answer: {correct_answer}
Learner's Response: {learner_response}
Question Type: {question_type}

Provide feedback that:
1. **Acknowledges** what's correct (even partial credit)
2. **Identifies** specific misconceptions
3. **Explains** why the correct answer is correct
4. **Guides** toward understanding (not just telling)
5. **Encourages** continued effort and learning

Tone: Supportive, constructive, encouraging
Length: 2-4 sentences (concise but helpful)"""


RUBRIC_GENERATION_PROMPT = """Create a detailed rubric for assessing: {assignment_description}

Learning Objectives:
{objectives}

Rubric Type: {rubric_type}  # analytic or holistic

Create a rubric with:
1. **Criteria**: 4-6 dimensions being assessed
2. **Performance Levels**: Exemplary, Proficient, Developing, Beginning
3. **Descriptors**: Clear indicators for each level
4. **Point Values**: Total points = {total_points}
5. **Weighting**: Show relative importance of criteria

Make criteria:
- Observable and measurable
- Aligned with objectives
- Clear and specific
- Appropriate for level"""


SELF_ASSESSMENT_PROMPT = """Create self-assessment tools for: {topic}

After completing this lesson/module, learners should be able to evaluate their own understanding.

Create:
1. **Self-Check Questions** (5-7 questions)
   - Can I explain...?
   - Can I demonstrate...?
   - Can I apply...?

2. **Confidence Rating Scale**
   - Rate understanding of each objective (1-5)
   - Identify areas needing review

3. **Reflection Prompts**
   - What was most challenging?
   - What connections did I make?
   - What do I still wonder about?

4. **Action Planning**
   - Next steps for mastery
   - Resources for further learning"""
