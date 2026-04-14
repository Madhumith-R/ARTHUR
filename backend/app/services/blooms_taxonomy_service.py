"""Bloom's Taxonomy Classification Service."""
from typing import List, Optional, Dict, Any, Tuple
from sqlalchemy.orm import Session
from datetime import datetime
import json
import re

from app.models import LearningUnit, Assessment, Lesson
from app.llm.ollama_client import ollama_client, TaskType


class BloomsTaxonomyService:
    """Service for Bloom's Taxonomy classification and question generation."""
    
    # Bloom's Taxonomy levels (revised version)
    BLOOMS_LEVELS = {
        "remember": {
            "order": 1,
            "description": "Recall facts and basic concepts",
            "verbs": ["define", "list", "recall", "identify", "name", "state", "describe", "match"],
            "question_starters": ["What is", "List", "Define", "Identify", "Name", "Who", "When", "Where"]
        },
        "understand": {
            "order": 2,
            "description": "Explain ideas or concepts",
            "verbs": ["explain", "summarize", "paraphrase", "describe", "interpret", "compare", "discuss"],
            "question_starters": ["Explain", "Summarize", "Describe", "Compare", "Why", "How would you explain"]
        },
        "apply": {
            "order": 3,
            "description": "Use information in new situations",
            "verbs": ["apply", "demonstrate", "solve", "use", "implement", "execute", "carry out"],
            "question_starters": ["How would you use", "Apply", "Demonstrate", "Solve", "Calculate", "Implement"]
        },
        "analyze": {
            "order": 4,
            "description": "Draw connections among ideas",
            "verbs": ["analyze", "differentiate", "organize", "relate", "compare", "contrast", "examine"],
            "question_starters": ["Analyze", "Compare and contrast", "What is the relationship", "Differentiate", "Examine"]
        },
        "evaluate": {
            "order": 5,
            "description": "Justify a decision or course of action",
            "verbs": ["evaluate", "judge", "justify", "critique", "assess", "defend", "support"],
            "question_starters": ["Evaluate", "Judge", "Justify", "What would you recommend", "Critique", "Defend"]
        },
        "create": {
            "order": 6,
            "description": "Produce new or original work",
            "verbs": ["create", "design", "construct", "develop", "formulate", "compose", "invent"],
            "question_starters": ["Create", "Design", "Develop", "Construct", "Formulate", "How would you design"]
        }
    }
    
    @staticmethod
    async def classify_learning_objective(
        objective: str,
        context: str = ""
    ) -> Dict[str, Any]:
        """Classify a learning objective according to Bloom's Taxonomy."""
        
        # Simple keyword-based classification first
        objective_lower = objective.lower()
        detected_level = None
        confidence = 0.0
        
        for level, info in BloomsTaxonomyService.BLOOMS_LEVELS.items():
            for verb in info["verbs"]:
                if verb in objective_lower:
                    detected_level = level
                    confidence = 0.7
                    break
            if detected_level:
                break
        
        # Use LLM for more nuanced classification
        prompt = f"""Classify the following learning objective according to Bloom's Taxonomy (Revised).

Learning Objective: {objective}
{f"Context: {context}" if context else ""}

Bloom's Taxonomy Levels (in order):
1. Remember - Recall facts and basic concepts
2. Understand - Explain ideas or concepts
3. Apply - Use information in new situations
4. Analyze - Draw connections among ideas
5. Evaluate - Justify a decision or course of action
6. Create - Produce new or original work

Provide:
1. The most appropriate Bloom's level (remember/understand/apply/analyze/evaluate/create)
2. Confidence level (0-100%)
3. Brief justification for the classification
4. Suggested improvements to make the objective clearer

Format your response as:
Level: [level]
Confidence: [percentage]
Justification: [explanation]
Suggested Improvement: [improved objective]"""

        result = await ollama_client.generate(
            prompt=prompt,
            task_type=TaskType.ASSESSMENT,
            content_type="taxonomy_classification",
            temperature=0.2,  # Lower temperature for consistent classification
            max_tokens=500
        )
        
        if result["success"]:
            response = result["response"]
            
            # Parse LLM response
            llm_level = None
            llm_confidence = 0
            justification = ""
            suggested_improvement = ""
            
            for line in response.split("\n"):
                if line.startswith("Level:"):
                    llm_level = line.split(":")[1].strip().lower()
                elif line.startswith("Confidence:"):
                    try:
                        llm_confidence = int(re.search(r'\d+', line).group()) / 100
                    except:
                        llm_confidence = 0.5
                elif line.startswith("Justification:"):
                    justification = line.split(":", 1)[1].strip()
                elif line.startswith("Suggested Improvement:"):
                    suggested_improvement = line.split(":", 1)[1].strip()
            
            # Use LLM classification if confidence is high
            if llm_level and llm_confidence > confidence:
                detected_level = llm_level
                confidence = llm_confidence
        else:
            justification = "Automatic classification based on keyword matching"
            suggested_improvement = objective
        
        # Default to "understand" if no classification found
        if not detected_level:
            detected_level = "understand"
            confidence = 0.3
            justification = "Default classification - objective needs clearer action verb"
        
        return {
            "objective": objective,
            "bloom_level": detected_level,
            "bloom_order": BloomsTaxonomyService.BLOOMS_LEVELS[detected_level]["order"],
            "confidence": confidence,
            "justification": justification,
            "suggested_improvement": suggested_improvement,
            "level_description": BloomsTaxonomyService.BLOOMS_LEVELS[detected_level]["description"]
        }
    
    @staticmethod
    async def classify_multiple_objectives(
        objectives: List[str],
        context: str = ""
    ) -> Dict[str, Any]:
        """Classify multiple learning objectives."""
        
        classifications = []
        distribution = {level: 0 for level in BloomsTaxonomyService.BLOOMS_LEVELS.keys()}
        
        for objective in objectives:
            classification = await BloomsTaxonomyService.classify_learning_objective(
                objective, context
            )
            classifications.append(classification)
            distribution[classification["bloom_level"]] += 1
        
        # Calculate cognitive depth score (weighted average)
        total_weight = sum(c["bloom_order"] for c in classifications)
        avg_order = total_weight / len(classifications) if classifications else 0
        
        # Analyze balance
        recommendations = []
        if distribution["remember"] + distribution["understand"] > len(objectives) * 0.7:
            recommendations.append("Consider adding more higher-order thinking objectives (Apply, Analyze, Evaluate, Create)")
        
        if distribution["create"] == 0 and len(objectives) > 3:
            recommendations.append("No creative/synthesis objectives found - consider adding project-based outcomes")
        
        return {
            "total_objectives": len(objectives),
            "classifications": classifications,
            "distribution": distribution,
            "cognitive_depth_score": avg_order,
            "recommendations": recommendations,
            "average_confidence": sum(c["confidence"] for c in classifications) / len(classifications) if classifications else 0
        }
    
    @staticmethod
    async def generate_questions_by_level(
        topic: str,
        bloom_level: str,
        num_questions: int = 3,
        difficulty: str = "intermediate"
    ) -> Dict[str, Any]:
        """Generate assessment questions at specific Bloom's level."""
        
        if bloom_level not in BloomsTaxonomyService.BLOOMS_LEVELS:
            raise ValueError(f"Invalid Bloom's level: {bloom_level}")
        
        level_info = BloomsTaxonomyService.BLOOMS_LEVELS[bloom_level]
        
        prompt = f"""Generate {num_questions} assessment questions about "{topic}" at the "{bloom_level.upper()}" level of Bloom's Taxonomy.

Bloom's Level: {bloom_level.upper()} (Order {level_info['order']}/6)
Description: {level_info['description']}
Difficulty: {difficulty}

Key verbs for this level: {', '.join(level_info['verbs'])}
Question starters: {', '.join(level_info['question_starters'])}

Requirements:
1. Questions must specifically target {bloom_level}-level thinking
2. Include a mix of formats (MCQ, short answer, scenario-based)
3. Provide model answers or rubrics
4. Ensure questions are at {difficulty} difficulty
5. Make questions engaging and practical

Generate questions in this format:
Question 1: [question text]
Type: [MCQ/Short Answer/Essay]
Expected Response: [model answer or key points]
Bloom's Justification: [why this targets {bloom_level} level]
---
[Repeat for each question]"""

        result = await ollama_client.generate(
            prompt=prompt,
            task_type=TaskType.ASSESSMENT,
            content_type=topic,
            temperature=0.6,
            max_tokens=2000
        )
        
        if not result["success"]:
            raise Exception(f"Failed to generate questions: {result.get('error')}")
        
        return {
            "topic": topic,
            "bloom_level": bloom_level,
            "bloom_order": level_info["order"],
            "num_questions": num_questions,
            "difficulty": difficulty,
            "questions": result["response"],
            "metadata": {
                "model_used": result.get("model_used"),
                "level_description": level_info["description"]
            }
        }
    
    @staticmethod
    async def create_balanced_assessment(
        topic: str,
        total_questions: int = 10,
        difficulty: str = "intermediate",
        emphasis: str = "balanced"
    ) -> Dict[str, Any]:
        """Create assessment with balanced distribution across Bloom's levels."""
        
        # Define distribution based on emphasis
        distributions = {
            "balanced": {
                "remember": 2,
                "understand": 2,
                "apply": 3,
                "analyze": 2,
                "evaluate": 1,
                "create": 0
            },
            "foundational": {
                "remember": 3,
                "understand": 4,
                "apply": 2,
                "analyze": 1,
                "evaluate": 0,
                "create": 0
            },
            "advanced": {
                "remember": 1,
                "understand": 1,
                "apply": 2,
                "analyze": 3,
                "evaluate": 2,
                "create": 1
            }
        }
        
        distribution = distributions.get(emphasis, distributions["balanced"])
        
        # Adjust distribution to match total_questions
        scale_factor = total_questions / sum(distribution.values())
        scaled_distribution = {
            level: max(1, round(count * scale_factor))
            for level, count in distribution.items()
            if count > 0
        }
        
        # Generate questions for each level
        all_questions = []
        
        for level, count in scaled_distribution.items():
            questions_result = await BloomsTaxonomyService.generate_questions_by_level(
                topic=topic,
                bloom_level=level,
                num_questions=count,
                difficulty=difficulty
            )
            all_questions.append({
                "bloom_level": level,
                "bloom_order": BloomsTaxonomyService.BLOOMS_LEVELS[level]["order"],
                "count": count,
                "questions": questions_result["questions"]
            })
        
        return {
            "topic": topic,
            "total_questions": total_questions,
            "difficulty": difficulty,
            "emphasis": emphasis,
            "distribution": scaled_distribution,
            "questions_by_level": all_questions,
            "assessment_profile": {
                "lowest_level": min(q["bloom_order"] for q in all_questions),
                "highest_level": max(q["bloom_order"] for q in all_questions),
                "average_level": sum(q["bloom_order"] * q["count"] for q in all_questions) / total_questions
            }
        }
    
    @staticmethod
    async def analyze_course_cognitive_depth(
        db: Session,
        course_id: int
    ) -> Dict[str, Any]:
        """Analyze cognitive depth distribution across entire course."""
        
        from app.models import Module
        
        # Get all learning units
        modules = db.query(Module).filter(Module.course_id == course_id).all()
        
        all_objectives = []
        unit_analyses = []
        
        for module in modules:
            units = db.query(LearningUnit).filter(
                LearningUnit.module_id == module.id
            ).all()
            
            for unit in units:
                if unit.objectives:
                    objectives = [obj.strip() for obj in unit.objectives.split(",")]
                    all_objectives.extend(objectives)
                    
                    # Classify objectives for this unit
                    classification = await BloomsTaxonomyService.classify_multiple_objectives(
                        objectives,
                        context=f"{module.title} - {unit.title}"
                    )
                    
                    unit_analyses.append({
                        "unit_id": unit.id,
                        "unit_title": unit.title,
                        "module_title": module.title,
                        "classification": classification
                    })
        
        # Overall course classification
        if all_objectives:
            overall_classification = await BloomsTaxonomyService.classify_multiple_objectives(
                all_objectives,
                context="Entire course"
            )
        else:
            overall_classification = {
                "total_objectives": 0,
                "distribution": {},
                "cognitive_depth_score": 0
            }
        
        # Generate recommendations
        recommendations = []
        depth_score = overall_classification.get("cognitive_depth_score", 0)
        
        if depth_score < 2.5:
            recommendations.append("Course focuses heavily on lower-order thinking. Consider adding more application and analysis activities.")
        elif depth_score > 4.5:
            recommendations.append("Course is very advanced. Ensure foundational concepts are well-covered before higher-order tasks.")
        
        # Check progression
        avg_scores = [ua["classification"]["cognitive_depth_score"] for ua in unit_analyses]
        if len(avg_scores) > 3:
            early_avg = sum(avg_scores[:len(avg_scores)//2]) / (len(avg_scores)//2)
            late_avg = sum(avg_scores[len(avg_scores)//2:]) / (len(avg_scores) - len(avg_scores)//2)
            
            if late_avg <= early_avg:
                recommendations.append("Course doesn't show cognitive progression. Later units should involve higher-order thinking.")
        
        return {
            "course_id": course_id,
            "total_units": len(unit_analyses),
            "total_objectives": len(all_objectives),
            "overall_distribution": overall_classification.get("distribution", {}),
            "cognitive_depth_score": depth_score,
            "unit_analyses": unit_analyses,
            "recommendations": recommendations,
            "bloom_progression": {
                "early_course_avg": avg_scores[:len(avg_scores)//2] if len(avg_scores) > 3 else [],
                "late_course_avg": avg_scores[len(avg_scores)//2:] if len(avg_scores) > 3 else []
            }
        }
    
    @staticmethod
    def get_bloom_level_info(level: str) -> Dict[str, Any]:
        """Get information about a Bloom's taxonomy level."""
        return BloomsTaxonomyService.BLOOMS_LEVELS.get(level, {})
    
    @staticmethod
    def get_all_levels() -> Dict[str, Dict[str, Any]]:
        """Get information about all Bloom's taxonomy levels."""
        return BloomsTaxonomyService.BLOOMS_LEVELS
