"""Content Generators - Mindmaps, Slides, and Mentor Scripts."""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from datetime import datetime
import json

from app.models import LearningUnit, Lesson
from app.llm.ollama_client import ollama_client, TaskType


class MindmapService:
    """Service for generating structured mindmaps."""
    
    @staticmethod
    async def generate_mindmap(
        topic: str,
        subtopics: List[str] = None,
        depth: int = 3,
        style: str = "hierarchical"
    ) -> Dict[str, Any]:
        """Generate a structured mindmap for a topic."""
        
        prompt = f"""Create a detailed mindmap for the topic: "{topic}"

Requirements:
1. Depth: {depth} levels of hierarchy
2. Style: {style}
3. {'Include these subtopics: ' + ', '.join(subtopics) if subtopics else 'Identify key subtopics automatically'}

Mindmap Structure (use indentation to show hierarchy):
- Use '-' for level 1 (main branches)
- Use '  •' for level 2 (sub-branches)
- Use '    ◦' for level 3 (details)

Make it:
- Logically organized
- Progressive (simple to complex)
- Learner-friendly
- Comprehensive yet concise

Format Example:
Main Topic
- Branch 1
  • Sub-branch 1.1
    ◦ Detail 1.1.1
    ◦ Detail 1.1.2
  • Sub-branch 1.2
- Branch 2
  • Sub-branch 2.1

Generate the mindmap:"""

        result = await ollama_client.generate(
            prompt=prompt,
            task_type=TaskType.CONCEPTUAL,
            content_type=topic,
            temperature=0.6,
            max_tokens=2000
        )
        
        if not result["success"]:
            return {"success": False, "error": result.get("error")}
        
        return {
            "success": True,
            "topic": topic,
            "mindmap_text": result["response"],
            "depth": depth,
            "style": style,
            "metadata": {
                "model_used": result.get("model_used"),
                "generated_at": datetime.utcnow().isoformat()
            }
        }
    
    @staticmethod
    async def generate_concept_map(
        concepts: List[str],
        show_relationships: bool = True
    ) -> Dict[str, Any]:
        """Generate a concept map showing relationships between concepts."""
        
        prompt = f"""Create a concept map showing relationships between these concepts:
{', '.join(concepts)}

{'''Show explicit relationships with labels like:
- "is a type of"
- "causes"
- "requires"
- "leads to"
- "is part of"''' if show_relationships else ''}

Format using Mermaid syntax for easy visualization:
```mermaid
graph TD
  ConceptA[Concept A] -->|relationship| ConceptB[Concept B]
  ConceptB -->|relationship| ConceptC[Concept C]
```

Generate a clear, educational concept map."""

        result = await ollama_client.generate(
            prompt=prompt,
            task_type=TaskType.CONCEPTUAL,
            content_type="concept_map",
            temperature=0.5,
            max_tokens=1500
        )
        
        return {
            "success": result["success"],
            "concepts": concepts,
            "concept_map": result.get("response", ""),
            "format": "mermaid"
        }


class SlideGeneratorService:
    """Service for generating slide deck content."""
    
    @staticmethod
    async def generate_slides(
        topic: str,
        learning_objectives: List[str],
        duration_minutes: int = 30,
        include_speaker_notes: bool = True
    ) -> Dict[str, Any]:
        """Generate slide deck with speaker notes."""
        
        estimated_slides = max(5, duration_minutes // 3)
        
        prompt = f"""Create a slide deck for teaching: "{topic}"

Duration: {duration_minutes} minutes (~{estimated_slides} slides)
Learning Objectives:
{chr(10).join(f'- {obj}' for obj in learning_objectives)}

Slide Design Principles:
1. **Low Cognitive Load**: One main idea per slide
2. **Visual**: Suggest images/diagrams where helpful
3. **Minimal Text**: Bullet points, not paragraphs
4. **Progressive**: Build complexity gradually
5. **Engaging**: Include interactive elements

For each slide provide:
---
SLIDE [number]: [Title]

Content:
- [bullet point 1]
- [bullet point 2]
- [visual suggestion]

{'Speaker Notes: [what to say, timing, emphasis points]' if include_speaker_notes else ''}
---

Generate {estimated_slides} slides following this format:"""

        result = await ollama_client.generate(
            prompt=prompt,
            task_type=TaskType.CONCEPTUAL,
            content_type=topic,
            temperature=0.7,
            max_tokens=3500
        )
        
        if not result["success"]:
            return {"success": False, "error": result.get("error")}
        
        return {
            "success": True,
            "topic": topic,
            "estimated_slides": estimated_slides,
            "duration_minutes": duration_minutes,
            "slides_content": result["response"],
            "includes_speaker_notes": include_speaker_notes,
            "learning_objectives": learning_objectives
        }
    
    @staticmethod
    async def generate_slide_with_visuals(
        slide_title: str,
        key_points: List[str],
        visual_type: str = "diagram"
    ) -> Dict[str, Any]:
        """Generate individual slide with visual description."""
        
        prompt = f"""Create a slide with visual elements:

Title: {slide_title}

Key Points:
{chr(10).join(f'- {point}' for point in key_points)}

Visual Type: {visual_type}

Provide:
1. Slide content (concise bullet points)
2. Detailed description of {visual_type} to include
3. Layout suggestion
4. Color scheme recommendation
5. Speaker notes

Make it visually engaging and pedagogically sound."""

        result = await ollama_client.generate(
            prompt=prompt,
            task_type=TaskType.CONCEPTUAL,
            content_type=slide_title,
            temperature=0.7,
            max_tokens=1000
        )
        
        return {
            "success": result["success"],
            "slide": result.get("response", ""),
            "visual_type": visual_type
        }


class MentorScriptService:
    """Service for generating cinematic mentor teaching scripts."""
    
    @staticmethod
    async def generate_mentor_script(
        topic: str,
        duration_minutes: int,
        learning_objectives: List[str],
        target_audience: str = "intermediate learners",
        include_activities: bool = True
    ) -> Dict[str, Any]:
        """Generate cinematic teaching screenplay for mentors."""
        
        prompt = f"""Create a cinematic teaching script for a mentor to deliver a {duration_minutes}-minute session on: "{topic}"

Target Audience: {target_audience}

Learning Objectives:
{chr(10).join(f'- {obj}' for obj in learning_objectives)}

Script Structure (like a movie screenplay):

**OPENING (First 2-3 minutes)**
- Hook: Captivating opening to grab attention
- Context: Why this matters
- Roadmap: What we'll cover

**ACT 1: SETUP (20% of time)**
- Introduce core concept
- Build on prior knowledge
- Establish foundation

**ACT 2: DEVELOPMENT (50% of time)**
- Deep dive into concepts
- Examples and demonstrations
- {'Interactive activities' if include_activities else 'Guided exploration'}
- Address anticipated confusion
- Whiteboard prompts

**ACT 3: RESOLUTION (20% of time)**
- Synthesis and integration
- Real-world applications
- Callbacks to earlier concepts

**CLOSING (Final 5-10% of time)**
- Key takeaways
- Preview next session
- Reflection prompt

For each section, provide:
[TIMESTAMP: XX:XX]
**Mentor Action**: [what to do]
**What to Say**: "Dialogue here..."
**Emphasis**: [key points to stress]
**Anticipated Questions**: [likely student questions]
**Whiteboard/Demo**: [what to write/show]
{'**Activity**: [interactive element]' if include_activities else ''}

Style: Conversational, engaging, like telling a story. Use metaphors, examples, and analogies.

Create the complete script:"""

        result = await ollama_client.generate(
            prompt=prompt,
            task_type=TaskType.CONCEPTUAL,
            content_type=topic,
            temperature=0.8,  # Higher for more creative narrative
            max_tokens=4000
        )
        
        if not result["success"]:
            return {"success": False, "error": result.get("error")}
        
        return {
            "success": True,
            "topic": topic,
            "duration_minutes": duration_minutes,
            "script": result["response"],
            "learning_objectives": learning_objectives,
            "target_audience": target_audience,
            "includes_activities": include_activities,
            "metadata": {
                "model_used": result.get("model_used"),
                "generated_at": datetime.utcnow().isoformat()
            }
        }
    
    @staticmethod
    async def generate_whiteboard_sequence(
        topic: str,
        key_concepts: List[str],
        build_order: str = "progressive"
    ) -> Dict[str, Any]:
        """Generate whiteboard drawing sequence for live teaching."""
        
        prompt = f"""Create a whiteboard drawing sequence for teaching: "{topic}"

Key Concepts to Illustrate:
{chr(10).join(f'{i+1}. {concept}' for i, concept in enumerate(key_concepts))}

Build Order: {build_order}

For each whiteboard step, provide:
**STEP [number]**
- What to Draw: [specific elements]
- How to Draw: [sequence, placement]
- While Drawing, Say: "..."
- Emphasis: [pause points, highlights]
- Timing: [~XX seconds]

Make it:
- Visual and clear
- Progressive (builds understanding)
- Interactive (pause for student participation)
- Memorable (use colors, shapes, connections)

Generate the complete whiteboard sequence:"""

        result = await ollama_client.generate(
            prompt=prompt,
            task_type=TaskType.CONCEPTUAL,
            content_type=topic,
            temperature=0.7,
            max_tokens=2000
        )
        
        return {
            "success": result["success"],
            "topic": topic,
            "whiteboard_sequence": result.get("response", ""),
            "key_concepts": key_concepts
        }
