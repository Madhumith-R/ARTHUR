"""LMS export service for generating Markdown + inline JSX."""
import os
import zipfile
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime
import re

from app.models import Course, Module, LearningUnit, Lesson, Assessment


class JSXValidator:
    """Validates JSX content for LMS compliance."""
    
    # Forbidden patterns (const, let, var declarations)
    FORBIDDEN_PATTERNS = [
        r'\bconst\s+\w+\s*=',
        r'\blet\s+\w+\s*=',
        r'\bvar\s+\w+\s*=',
        r'^\s*import\s+',
        r'^\s*export\s+(?!default\s+function)',
    ]
    
    @staticmethod
    def validate_jsx(content: str) -> Dict[str, Any]:
        """
        Validate JSX content for LMS compliance.
        Returns validation result with errors/warnings.
        """
        errors = []
        warnings = []
        line_number = 0
        
        for line_number, line in enumerate(content.split('\n'), 1):
            # Skip comments
            if line.strip().startswith('//'):
                continue
            
            # Check for forbidden patterns
            for pattern in JSXValidator.FORBIDDEN_PATTERNS:
                if re.search(pattern, line):
                    errors.append({
                        "line": line_number,
                        "content": line.strip(),
                        "error": f"Forbidden pattern detected: {pattern}",
                        "type": "declaration"
                    })
            
            # Check for balanced braces
            if line.count('{') != line.count('}'):
                warnings.append({
                    "line": line_number,
                    "content": line.strip(),
                    "warning": "Unbalanced curly braces - verify JSX syntax",
                    "type": "syntax"
                })
            
            # Check for proper className instead of class
            if re.search(r'\bclass=', line) and not re.search(r'\bclassName=', line):
                warnings.append({
                    "line": line_number,
                    "content": line.strip(),
                    "warning": "Use 'className' instead of 'class' in JSX",
                    "type": "jsx_attribute"
                })
        
        is_valid = len(errors) == 0
        
        return {
            "valid": is_valid,
            "errors": errors,
            "warnings": warnings,
            "total_errors": len(errors),
            "total_warnings": len(warnings),
            "lines_checked": line_number
        }
    
    @staticmethod
    def auto_fix_common_issues(content: str) -> Tuple[str, List[str]]:
        """
        Automatically fix common JSX issues.
        Returns (fixed_content, list_of_fixes_applied).
        """
        fixes_applied = []
        
        # Replace class= with className=
        if re.search(r'\bclass=', content):
            content = re.sub(r'\bclass=', 'className=', content)
            fixes_applied.append("Replaced 'class=' with 'className='")
        
        # Remove standalone const/let/var declarations
        # (This is aggressive - only use if content has violations)
        for pattern in [r'\bconst\s+', r'\blet\s+', r'\bvar\s+']:
            if re.search(pattern, content):
                fixes_applied.append(f"WARNING: Found variable declaration - manual review needed")
        
        return content, fixes_applied


class LMSExporter:
    """Exports course content to LMS-compatible format (Markdown + inline JSX)."""
    
    @staticmethod
    def sanitize_filename(text: str) -> str:
        """Convert text to safe filename."""
        # Remove special characters, replace spaces with hyphens
        safe = re.sub(r'[^\w\s-]', '', text)
        safe = re.sub(r'[-\s]+', '-', safe)
        return safe.lower().strip('-')
    
    @staticmethod
    def escape_jsx_content(text: str) -> str:
        """Escape content for JSX (handle curly braces, quotes)."""
        # Escape curly braces that aren't part of JSX expressions
        text = text.replace('{', '&#123;').replace('}', '&#125;')
        return text
    
    @staticmethod
    def convert_markdown_to_jsx(markdown: str) -> str:
        """
        Convert Markdown to inline JSX components.
        NO const/let/var declarations - only inline JSX.
        """
        jsx_content = []
        
        # Split into sections
        sections = markdown.split('\n\n')
        
        for section in sections:
            section = section.strip()
            if not section:
                continue
            
            # Headers
            if section.startswith('# '):
                title = section[2:].strip()
                jsx_content.append(f'<h1 className="lesson-title">{LMSExporter.escape_jsx_content(title)}</h1>')
            elif section.startswith('## '):
                title = section[3:].strip()
                jsx_content.append(f'<h2 className="section-title">{LMSExporter.escape_jsx_content(title)}</h2>')
            elif section.startswith('### '):
                title = section[4:].strip()
                jsx_content.append(f'<h3 className="subsection-title">{LMSExporter.escape_jsx_content(title)}</h3>')
            
            # Code blocks
            elif section.startswith('```'):
                lines = section.split('\n')
                language = lines[0].replace('```', '').strip() or 'text'
                code = '\n'.join(lines[1:-1]) if len(lines) > 2 else ''
                jsx_content.append(
                    f'<pre className="code-block"><code className="language-{language}">'
                    f'{LMSExporter.escape_jsx_content(code)}</code></pre>'
                )
            
            # Lists
            elif section.startswith('- ') or section.startswith('* '):
                items = [line.lstrip('- *').strip() for line in section.split('\n') if line.strip()]
                list_items = ''.join(
                    f'<li>{LMSExporter.escape_jsx_content(item)}</li>' 
                    for item in items
                )
                jsx_content.append(f'<ul className="lesson-list">{list_items}</ul>')
            
            # Numbered lists
            elif re.match(r'^\d+\.', section):
                items = [re.sub(r'^\d+\.\s*', '', line).strip() for line in section.split('\n') if line.strip()]
                list_items = ''.join(
                    f'<li>{LMSExporter.escape_jsx_content(item)}</li>' 
                    for item in items
                )
                jsx_content.append(f'<ol className="lesson-ordered-list">{list_items}</ol>')
            
            # Blockquotes
            elif section.startswith('> '):
                quote_text = section.replace('> ', '').strip()
                jsx_content.append(
                    f'<blockquote className="lesson-quote">{LMSExporter.escape_jsx_content(quote_text)}</blockquote>'
                )
            
            # Regular paragraphs
            else:
                # Handle inline formatting
                text = section
                # Bold: **text** -> <strong>text</strong>
                text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
                # Italic: *text* -> <em>text</em>
                text = re.sub(r'\*(.+?)\*', r'<em>\1</em>', text)
                # Inline code: `code` -> <code>code</code>
                text = re.sub(r'`(.+?)`', r'<code className="inline-code">\1</code>', text)
                # Links: [text](url) -> <a href="url">text</a>
                text = re.sub(r'\[(.+?)\]\((.+?)\)', r'<a href="\2" target="_blank">\1</a>', text)
                
                jsx_content.append(f'<p className="lesson-paragraph">{text}</p>')
        
        return '\n'.join(jsx_content)
    
    @staticmethod
    def export_lesson(lesson: Lesson, learning_unit: LearningUnit) -> str:
        """
        Export single lesson to JSX format.
        Returns inline JSX (NO const/let/var).
        """
        duration_minutes = 30
        if learning_unit.description:
            match = re.search(r'(\d+)\s*minutes', learning_unit.description, re.IGNORECASE)
            if match:
                duration_minutes = int(match.group(1))

        complexity = learning_unit.complexity_level or 0.6
        if complexity < 0.4:
            unit_difficulty = "beginner"
        elif complexity < 0.75:
            unit_difficulty = "intermediate"
        else:
            unit_difficulty = "advanced"

        unit_type = "lesson"
        if learning_unit.description and "Type:" in learning_unit.description:
            unit_type = learning_unit.description.split("Type:", 1)[1].split(";", 1)[0].strip()

        metadata_section = f'''<div className="lesson-metadata">
  <div className="metadata-item">
    <span className="label">Duration:</span>
        <span className="value">{duration_minutes} minutes</span>
  </div>
  <div className="metadata-item">
    <span className="label">Difficulty:</span>
        <span className="value">{unit_difficulty}</span>
  </div>
  <div className="metadata-item">
    <span className="label">Type:</span>
        <span className="value">{unit_type}</span>
  </div>
</div>'''
        
        objectives = learning_unit.learning_outcomes or learning_unit.learner_objectives or []
        if isinstance(objectives, str):
            objectives = [o.strip() for o in objectives.split(',') if o.strip()]
        objectives_section = '<div className="learning-objectives"><h3>Learning Objectives</h3><ul className="objectives-list">'
        for obj in objectives:
            objectives_section += f'<li>{LMSExporter.escape_jsx_content(obj.strip())}</li>'
        objectives_section += '</ul></div>'
        
        content_jsx = LMSExporter.convert_markdown_to_jsx(lesson.content)
        
        full_lesson = f'''<div className="lesson-container">
  <div className="lesson-header">
    <h1 className="lesson-main-title">{LMSExporter.escape_jsx_content(learning_unit.title)}</h1>
    {metadata_section}
  </div>
  
  {objectives_section}
  
  <div className="lesson-content">
    {content_jsx}
  </div>
  
  <div className="lesson-footer">
    <p className="completion-note">Complete this lesson to unlock the next topic</p>
  </div>
</div>'''
        
        return full_lesson
    
    @staticmethod
    def export_assessment(assessment: Assessment, learning_unit: LearningUnit) -> str:
        """
        Export assessment to JSX format.
        Returns inline JSX (NO const/let/var).
        """
        questions_payload = assessment.questions
        if isinstance(questions_payload, list):
            questions_text = "\n".join(
                f"- {q.get('question') or q.get('prompt') or str(q)}" if isinstance(q, dict) else f"- {str(q)}"
                for q in questions_payload
            )
        elif isinstance(questions_payload, dict):
            questions_text = "\n".join(f"- {k}: {v}" for k, v in questions_payload.items())
        else:
            questions_text = str(questions_payload or "")

        questions_jsx = LMSExporter.convert_markdown_to_jsx(questions_text)
        passing_score = max(50, int((assessment.difficulty_score or 0.6) * 100))
        time_limit_minutes = 30
        
        assessment_jsx = f'''<div className="assessment-container">
  <div className="assessment-header">
    <h1 className="assessment-title">{LMSExporter.escape_jsx_content(assessment.title)}</h1>
    <div className="assessment-metadata">
      <div className="metadata-item">
        <span className="label">Time Limit:</span>
                <span className="value">{time_limit_minutes} minutes</span>
      </div>
      <div className="metadata-item">
        <span className="label">Passing Score:</span>
                <span className="value">{passing_score}%</span>
      </div>
    </div>
  </div>
  
  <div className="assessment-instructions">
        <p>Complete the following questions to assess your understanding.</p>
  </div>
  
  <div className="assessment-questions">
    {questions_jsx}
  </div>
  
  <div className="assessment-actions">
    <button className="btn-submit" type="submit">Submit Assessment</button>
    <button className="btn-save" type="button">Save Progress</button>
  </div>
</div>'''
        
        return assessment_jsx
    
    @staticmethod
    def export_module(
        module: Module,
        learning_units: List[LearningUnit],
        lessons: Dict[int, Lesson],
        assessments: Dict[int, List[Assessment]]
    ) -> str:
        """Export module with all units, lessons, and assessments."""
        units_content = []
        
        for unit in learning_units:
            unit_section = f'<div className="learning-unit" id="unit-{unit.id}">'
            unit_section += f'<h2 className="unit-title">{LMSExporter.escape_jsx_content(unit.title)}</h2>'
            
            # Add lesson if exists
            if unit.id in lessons:
                lesson_jsx = LMSExporter.export_lesson(lessons[unit.id], unit)
                unit_section += lesson_jsx
            
            # Add assessments if exist
            if unit.id in assessments:
                for assessment in assessments[unit.id]:
                    assessment_jsx = LMSExporter.export_assessment(assessment, unit)
                    unit_section += assessment_jsx
            
            unit_section += '</div>'
            units_content.append(unit_section)
        
        module_jsx = f'''<div className="module-container">
  <div className="module-header">
    <h1 className="module-title">{LMSExporter.escape_jsx_content(module.title)}</h1>
    <p className="module-description">{LMSExporter.escape_jsx_content(module.description)}</p>
    <div className="module-metadata">
            <span className="duration">Duration: {round((module.estimated_duration or 0) / 60, 2)} hours</span>
    </div>
  </div>
  
  <div className="module-content">
    {''.join(units_content)}
  </div>
</div>'''
        
        return module_jsx
    
    @staticmethod
    def export_course(
        course: Course,
        modules: List[Module],
        all_units: Dict[int, List[LearningUnit]],
        all_lessons: Dict[int, Lesson],
        all_assessments: Dict[int, List[Assessment]],
        output_dir: str = "backend/exports"
    ) -> Dict[str, str]:
        """
        Export entire course to LMS format.
        Returns dict of filenames and their JSX content.
        """
        os.makedirs(output_dir, exist_ok=True)
        
        exports = {}
        course_slug = LMSExporter.sanitize_filename(course.title)
        
        # Export each module
        for module in modules:
            module_slug = LMSExporter.sanitize_filename(module.title)
            units = all_units.get(module.id, [])
            
            module_jsx = LMSExporter.export_module(
                module=module,
                learning_units=units,
                lessons=all_lessons,
                assessments=all_assessments
            )
            
            filename = f"{course_slug}-module-{module.order_index}-{module_slug}.jsx"
            filepath = os.path.join(output_dir, filename)
            
            # Add import comment (but NO const declarations)
            full_content = f'''// LMS Export: {course.title} - {module.title}
// Generated: {datetime.now().isoformat()}
// Format: Inline JSX (No variable declarations)

{module_jsx}
'''
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(full_content)
            
            exports[filename] = filepath
        
        # Create course index file
        index_content = f'''// Course Index: {course.title}
// Description: {course.description}
// Total Modules: {len(modules)}
// Difficulty: {course.skill_level}
// Duration: {round(sum((m.estimated_duration or 0) for m in modules) / 60, 2)} hours

<div className="course-overview">
  <h1>{LMSExporter.escape_jsx_content(course.title)}</h1>
  <p className="course-description">{LMSExporter.escape_jsx_content(course.description)}</p>
  
  <div className="course-modules">
    <h2>Modules</h2>
    <ol className="modules-list">
'''
        
        for module in modules:
            module_slug = LMSExporter.sanitize_filename(module.title)
            index_content += f'      <li><a href="{course_slug}-module-{module.order_index}-{module_slug}.jsx">{LMSExporter.escape_jsx_content(module.title)}</a></li>\n'
        
        index_content += '''    </ol>
  </div>
</div>
'''
        
        index_filename = f"{course_slug}-index.jsx"
        index_filepath = os.path.join(output_dir, index_filename)
        
        with open(index_filepath, 'w', encoding='utf-8') as f:
            f.write(index_content)
        
        exports[index_filename] = index_filepath
        
        return exports
    
    @staticmethod
    def validate_exports(exports: Dict[str, str]) -> Dict[str, Any]:
        """
        Validate all exported JSX files for compliance.
        Returns validation report.
        """
        validation_results = {}
        total_errors = 0
        total_warnings = 0
        
        for filename, filepath in exports.items():
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            
            result = JSXValidator.validate_jsx(content)
            validation_results[filename] = result
            total_errors += result["total_errors"]
            total_warnings += result["total_warnings"]
        
        return {
            "all_valid": total_errors == 0,
            "total_files": len(exports),
            "total_errors": total_errors,
            "total_warnings": total_warnings,
            "files": validation_results,
            "summary": f"Validated {len(exports)} files: {total_errors} errors, {total_warnings} warnings"
        }
    
    @staticmethod
    def package_for_lms(
        exports: Dict[str, str],
        course: Course,
        output_filename: Optional[str] = None
    ) -> str:
        """
        Package all exports into a ZIP file for LMS import.
        Returns path to ZIP file.
        """
        if not output_filename:
            course_slug = LMSExporter.sanitize_filename(course.title)
            output_filename = f"{course_slug}-lms-export-{datetime.now().strftime('%Y%m%d-%H%M%S')}.zip"
        
        output_dir = os.path.dirname(list(exports.values())[0])
        zip_path = os.path.join(output_dir, output_filename)
        
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            # Add course metadata
            metadata = {
                "title": course.title,
                "description": course.description,
                "difficulty": course.skill_level,
                "duration_hours": None,
                "exported_at": datetime.now().isoformat(),
                "format": "JSX (Inline only, no variable declarations)",
                "files": list(exports.keys())
            }
            
            import json
            zipf.writestr(
                "course-metadata.json",
                json.dumps(metadata, indent=2)
            )
            
            # Add README
            readme_content = f"""# {course.title} - LMS Export

## Course Information
- **Description**: {course.description}
- **Difficulty**: {course.skill_level}
- **Duration**: See course metadata in LMS
- **Exported**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Format
This course is exported in **inline JSX format** compatible with modern LMS platforms.

### JSX Compliance
- ✅ All JSX is inline (no const/let/var declarations)
- ✅ Uses `className` instead of `class`
- ✅ All values are hardcoded directly in JSX
- ✅ Ready for LMS import

## Files Included
{chr(10).join(f'- {filename}' for filename in exports.keys())}

## Import Instructions
1. Extract this ZIP file
2. Import files into your LMS content management system
3. Follow your LMS-specific import process
4. Verify all modules are properly linked

## Support
Generated by Course Automation Platform
"""
            zipf.writestr("README.md", readme_content)
            
            # Add all export files
            for filename, filepath in exports.items():
                zipf.write(filepath, arcname=filename)
        
        return zip_path
    
    @staticmethod
    def generate_validation_report(
        validation_results: Dict[str, Any],
        output_path: str
    ) -> str:
        """Generate detailed validation report in Markdown."""
        
        report = f"""# LMS Export Validation Report

**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Summary
- **Total Files**: {validation_results['total_files']}
- **Total Errors**: {validation_results['total_errors']}
- **Total Warnings**: {validation_results['total_warnings']}
- **Status**: {'✅ PASSED' if validation_results['all_valid'] else '❌ FAILED'}

---

## Detailed Results

"""
        
        for filename, result in validation_results['files'].items():
            status_icon = "✅" if result['valid'] else "❌"
            report += f"### {status_icon} {filename}\n\n"
            report += f"- **Lines Checked**: {result['lines_checked']}\n"
            report += f"- **Errors**: {result['total_errors']}\n"
            report += f"- **Warnings**: {result['total_warnings']}\n\n"
            
            if result['errors']:
                report += "#### Errors\n\n"
                for error in result['errors']:
                    report += f"- **Line {error['line']}**: {error['error']}\n"
                    report += f"  ```\n  {error['content']}\n  ```\n\n"
            
            if result['warnings']:
                report += "#### Warnings\n\n"
                for warning in result['warnings']:
                    report += f"- **Line {warning['line']}**: {warning['warning']}\n"
                    report += f"  ```\n  {warning['content']}\n  ```\n\n"
            
            report += "---\n\n"
        
        # Write report
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(report)
        
        return output_path
