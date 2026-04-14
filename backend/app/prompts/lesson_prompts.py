"""Prompt templates for lesson generation."""

LESSON_GENERATION_SYSTEM_PROMPT = """You are an expert instructional designer and subject matter expert. 
Create engaging, pedagogically sound lessons that:
- Are clear and well-structured
- Use active learning principles
- Include real-world examples
- Provide appropriate scaffolding
- Align with learning objectives
- Use evidence-based teaching strategies"""

def create_lesson_prompt(
    topic: str,
    objectives: list[str],
    difficulty: str,
    duration_minutes: int,
    prerequisites: list[str] = None,
    include_code: bool = False
) -> str:
    """Create prompt for lesson generation."""
    
    prereq_section = ""
    if prerequisites:
        prereq_section = f"\n\nPrerequisites:\n" + "\n".join(f"- {p}" for p in prerequisites)
    
    code_section = ""
    if include_code:
        code_section = "\n\n**Important**: Include code examples, programming exercises, and technical demonstrations."
    
    objectives_list = "\n".join(f"{i+1}. {obj}" for i, obj in enumerate(objectives))
    
    return f"""Create a comprehensive {difficulty} level lesson on: **{topic}**

Duration: {duration_minutes} minutes

Learning Objectives:
{objectives_list}{prereq_section}{code_section}

Structure your lesson with:

1. **Introduction (5-10%)**
   - Engaging hook to capture interest
   - Relevance and real-world context
   - Preview of what will be learned

2. **Main Content (60-70%)**
   - Break into 3-5 digestible sections
   - Each section: concept → example → explanation
   - Use analogies and metaphors
   - Include visuals descriptions (diagrams, charts, illustrations)
   - Progressive complexity

3. **Practice Activities (15-20%)**
   - Hands-on exercises aligned with objectives
   - Mix of guided and independent practice
   - Immediate application opportunities

4. **Assessment & Reflection (5-10%)**
   - Self-check questions
   - Reflection prompts
   - Connection to next steps

5. **Summary & Resources (5%)**
   - Key takeaways (3-5 bullet points)
   - Additional learning resources
   - Preview of advanced topics

Make it engaging, clear, and actionable. Use conversational but professional tone."""


ADAPTIVE_LESSON_PROMPT = """Based on the learner's profile and performance, adapt the following lesson:

Learner Profile:
- Current Level: {learner_level}
- Learning Style: {learning_style}
- Interests: {interests}
- Previous Performance: {performance_data}

Original Lesson:
{original_lesson}

Adapt by:
1. Adjusting difficulty and pacing
2. Using preferred learning style (visual/auditory/kinesthetic)
3. Adding scaffolding for struggling areas or challenges for mastery
4. Including relevant interest-based examples
5. Recommending personalized next steps

Provide the adapted lesson maintaining all learning objectives."""


SCENARIO_BASED_PROMPT = """Create a realistic, scenario-based learning activity for: **{topic}**

Difficulty Level: {difficulty}
Duration: {duration_minutes} minutes

Learning Objectives:
{objectives}

Design a scenario that:
1. **Context**: Realistic workplace/real-world situation
2. **Challenge**: Problem to solve requiring application of concepts
3. **Decisions**: 2-4 decision points with consequences
4. **Resources**: Information and tools available
5. **Outcome**: Clear success criteria
6. **Reflection**: Debriefing questions for learning transfer

Make it immersive and engaging. Include character roles, constraints, and authentic details."""


BLOOM_TAXONOMY_PROMPT = """Create learning content for Bloom's Taxonomy level: **{bloom_level}**

Topic: {topic}
Target Level: {bloom_level} ({bloom_description})

{level_specific_instructions}

Ensure activities and assessments clearly target the specified cognitive level."""

BLOOM_LEVEL_INSTRUCTIONS = {
    "Remember": """Focus on:
- Recall of facts, terms, concepts
- Recognition and retrieval
- Activities: Flashcards, matching, labeling, listing
- Verbs: define, list, identify, name, recall, recognize""",
    
    "Understand": """Focus on:
- Explaining ideas and concepts
- Interpreting, summarizing, paraphrasing
- Activities: Explaining in own words, summarizing, comparing
- Verbs: describe, explain, summarize, interpret, classify""",
    
    "Apply": """Focus on:
- Using knowledge in new situations
- Executing procedures
- Activities: Solving problems, demonstrations, simulations
- Verbs: apply, demonstrate, solve, use, execute, implement""",
    
    "Analyze": """Focus on:
- Breaking down information
- Finding patterns and relationships
- Activities: Case studies, categorizing, examining
- Verbs: analyze, compare, contrast, examine, differentiate""",
    
    "Evaluate": """Focus on:
- Making judgments based on criteria
- Critiquing and justifying
- Activities: Debates, reviews, critiques, recommendations
- Verbs: evaluate, judge, critique, justify, defend, assess""",
    
    "Create": """Focus on:
- Producing original work
- Designing and constructing
- Activities: Design projects, propose solutions, create artifacts
- Verbs: create, design, construct, develop, formulate, invent"""
}
