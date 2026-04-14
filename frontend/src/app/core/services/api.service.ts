import { Injectable } from '@angular/core';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Observable, firstValueFrom, map } from 'rxjs';
import { environment } from '../../../environments/environment';

export interface Course {
  id?: number;
  title: string;
  description: string;
  instructor_id: number;
  difficulty_level: 'beginner' | 'intermediate' | 'advanced';
  estimated_duration_hours: number;
  status?: string;
  created_at?: string;
  updated_at?: string;
}

export interface Module {
  id?: number;
  course_id: number;
  title: string;
  description: string;
  sequence_order: number;
  duration_hours?: number;
}

export interface LearningUnit {
  id?: number;
  module_id: number;
  title: string;
  objectives: string[];
  sequence_order: number;
  unit_type?: string;
  difficulty_level?: 'beginner' | 'intermediate' | 'advanced';
  duration_minutes?: number;
}

export interface LessonGenerateRequest {
  learning_unit_id: number;
  include_scenarios?: boolean;
  bloom_level?: string;
  prerequisites?: string[];
}

export interface AssessmentGenerateRequest {
  learning_unit_id: number;
  assessment_type?: 'mcq' | 'subjective' | 'scenario' | 'conceptual';
  bloom_level?: string;
  difficulty: 'beginner' | 'intermediate' | 'advanced';
  count?: number;
  num_questions?: number;
  question_types?: string[];
}

export interface LessonAdaptRequest {
  lesson_id: number;
  learner_level: string;
  learning_style: string;
  interests?: string;
  performance_data?: string;
}

export interface RubricGenerateRequest {
  assignment_description: string;
  objectives: string[];
  total_points?: number;
  rubric_type?: string;
}

export interface FeedbackGenerateRequest {
  learner_id: number;
  assessment_id: number;
  question: string;
  learner_response: string;
  correct_answer: string;
  question_type?: string;
}

export interface LMSExportRequest {
  course_id: number;
  include_assessments?: boolean;
  language?: string;
  validate_jsx?: boolean;
  create_zip?: boolean;
}

export interface LocalizationRequest {
  course_id: number;
  target_language: string;
  target_locale?: string;
  include_cultural_adaptation?: boolean;
}

export interface AdaptiveDifficultyRequest {
  learner_id: number;
  current_unit_id: number;
  performance_score: number;
}

@Injectable({
  providedIn: 'root'
})
export class ApiService {
  private apiUrl = environment.apiUrl;
  
  private httpOptions = {
    headers: new HttpHeaders({
      'Content-Type': 'application/json'
    })
  };

  constructor(private http: HttpClient) { }

  private normalizeCourse(raw: any): Course {
    return {
      id: raw.id,
      title: raw.title,
      description: raw.description,
      instructor_id: raw.instructor_id,
      difficulty_level: raw.difficulty_level || raw.skill_level || 'intermediate',
      estimated_duration_hours: raw.estimated_duration_hours ?? 0,
      status: raw.status || (raw.is_published ? 'published' : 'draft'),
      created_at: raw.created_at,
      updated_at: raw.updated_at,
    };
  }

  // Course Management
  getCourses(): Observable<Course[]> {
    return this.http.get<any[]>(`${this.apiUrl}/api/courses`).pipe(
      map((courses) => (courses || []).map((course) => this.normalizeCourse(course)))
    );
  }

  getCourse(id: number): Observable<Course> {
    return this.http.get<any>(`${this.apiUrl}/api/courses/${id}`).pipe(
      map((course) => this.normalizeCourse(course))
    );
  }

  createCourse(course: any): Promise<Course> {
    return firstValueFrom(
      this.http.post<any>(`${this.apiUrl}/api/courses`, course, this.httpOptions).pipe(
        map((created) => this.normalizeCourse(created))
      )
    );
  }

  updateCourse(id: number, course: Course): Observable<Course> {
    return this.http.put<any>(`${this.apiUrl}/api/courses/${id}`, course, this.httpOptions).pipe(
      map((updated) => this.normalizeCourse(updated))
    );
  }

  deleteCourse(id: number): Observable<void> {
    return this.http.delete<void>(`${this.apiUrl}/api/courses/${id}`);
  }

  generateCourseOutline(courseId: number, numModules: number = 5): Promise<any> {
    return firstValueFrom(this.http.post<any>(`${this.apiUrl}/api/courses/${courseId}/outline?num_modules=${numModules}`, {}, this.httpOptions));
  }

  // Module Management
  getModules(courseId: number): Observable<Module[]> {
    return this.http.get<Module[]>(`${this.apiUrl}/api/courses/${courseId}/modules`);
  }

  createModule(module: Module): Observable<Module> {
    return this.http.post<Module>(`${this.apiUrl}/api/courses/modules`, module, this.httpOptions);
  }

  // Learning Unit Management
  getLearningUnits(moduleId: number): Observable<LearningUnit[]> {
    return this.http.get<LearningUnit[]>(`${this.apiUrl}/api/courses/modules/${moduleId}/learning-units`);
  }

  createLearningUnit(lu: LearningUnit): Observable<LearningUnit> {
    return this.http.post<LearningUnit>(`${this.apiUrl}/api/courses/learning-units`, lu, this.httpOptions);
  }

  // Generation Endpoints
  generateLesson(request: LessonGenerateRequest): Observable<any> {
    const payload = {
      learning_unit_id: request.learning_unit_id,
      include_scenarios: request.include_scenarios ?? false,
      bloom_level: request.bloom_level,
      prerequisites: request.prerequisites
    };

    return this.http.post(`${this.apiUrl}/api/lessons/generate`, payload, this.httpOptions);
  }

  adaptLesson(request: LessonAdaptRequest): Observable<any> {
    return this.http.post(`${this.apiUrl}/api/lessons/adapt`, request, this.httpOptions);
  }

  generateAssessment(request: AssessmentGenerateRequest): Observable<any> {
    const questionTypeMap: Record<string, string[]> = {
      mcq: ['multiple_choice'],
      subjective: ['short_answer'],
      scenario: ['scenario'],
      conceptual: ['short_answer']
    };

    const bloomRaw = request.bloom_level ?? 'apply';
    const payload = {
      learning_unit_id: request.learning_unit_id,
      bloom_level: bloomRaw.charAt(0).toUpperCase() + bloomRaw.slice(1),
      num_questions: request.num_questions ?? request.count ?? 5,
      question_types: request.question_types ?? questionTypeMap[request.assessment_type ?? 'mcq'],
      difficulty: request.difficulty
    };

    return this.http.post(`${this.apiUrl}/api/assessments/generate`, payload, this.httpOptions);
  }

  generateRubric(request: RubricGenerateRequest): Observable<any> {
    const payload = {
      assignment_description: request.assignment_description,
      objectives: request.objectives,
      total_points: request.total_points ?? 100,
      rubric_type: request.rubric_type ?? 'analytic'
    };
    return this.http.post(`${this.apiUrl}/api/assessments/rubric`, payload, this.httpOptions);
  }

  generateFeedback(request: FeedbackGenerateRequest): Observable<any> {
    const payload = {
      learner_id: request.learner_id,
      assessment_id: request.assessment_id,
      question: request.question,
      learner_response: request.learner_response,
      correct_answer: request.correct_answer,
      question_type: request.question_type ?? 'short_answer'
    };
    return this.http.post(`${this.apiUrl}/api/assessments/feedback`, payload, this.httpOptions);
  }

  generateMindmap(learningUnitId: number): Observable<any> {
    return this.http.post(`${this.apiUrl}/api/mindmaps/generate`, 
      { learning_unit_id: learningUnitId }, 
      this.httpOptions
    );
  }

  generateMentorScript(lessonId: number): Observable<any> {
    return this.http.post(`${this.apiUrl}/api/mentor-scripts/generate`, 
      { lesson_id: lessonId }, 
      this.httpOptions
    );
  }

  // LMS Export
  exportToLMS(request: LMSExportRequest): Promise<any> {
    const payload = {
      course_id: request.course_id,
      output_dir: 'backend/exports',
      validate_jsx: request.validate_jsx ?? true,
      create_zip: request.create_zip ?? true
    };

    return firstValueFrom(this.http.post(`${this.apiUrl}/api/export/course`, payload, this.httpOptions));
  }

  listExportedFiles(courseId: number, outputDir?: string): Promise<any> {
    const params = outputDir ? `?output_dir=${outputDir}` : '';
    return firstValueFrom(this.http.get(`${this.apiUrl}/api/export/course/${courseId}/files${params}`));
  }

  getExportDownloadUrl(filename: string, outputDir?: string): string {
    const encoded = encodeURIComponent(filename);
    const query = outputDir ? `?output_dir=${encodeURIComponent(outputDir)}` : '';
    return `${this.apiUrl}/api/export/download/${encoded}${query}`;
  }

  getArtifactDownloadUrl(filename: string, outputDir?: string): string {
    const encoded = encodeURIComponent(filename);
    const query = outputDir ? `?output_dir=${encodeURIComponent(outputDir)}` : '';
    return `${this.apiUrl}/api/export/artifact/${encoded}${query}`;
  }

  // Analytics
  getAnalytics(courseId: number): Observable<any> {
    return this.http.get(`${this.apiUrl}/api/analytics/course/${courseId}`);
  }

  getCognitiveLoadMetrics(learningUnitId: number): Observable<any> {
    return this.http.get(`${this.apiUrl}/api/analytics/cognitive-load/${learningUnitId}`);
  }

  // Adaptive Learning
  getAdaptivePath(userId: number, courseId: number): Observable<any> {
    return this.http.get(`${this.apiUrl}/api/adaptive/path/${userId}/${courseId}`);
  }

  adjustDifficulty(request: AdaptiveDifficultyRequest): Observable<any> {
    return this.http.post(`${this.apiUrl}/api/adaptive/adjust-difficulty`, request, this.httpOptions);
  }

  getSupportedLanguages(): Observable<any> {
    return this.http.get(`${this.apiUrl}/api/localization/languages`);
  }

  localizeCourse(request: LocalizationRequest): Observable<any> {
    return this.http.post(`${this.apiUrl}/api/localization/course`, request, this.httpOptions);
  }

  classifyObjective(objective: string, context: string = ''): Observable<any> {
    return this.http.post(`${this.apiUrl}/api/blooms/classify`, { objective, context }, this.httpOptions);
  }

  classifyObjectives(objectives: string[], context: string = ''): Observable<any> {
    return this.http.post(
      `${this.apiUrl}/api/blooms/classify-multiple`,
      { objectives, context },
      this.httpOptions
    );
  }
}
