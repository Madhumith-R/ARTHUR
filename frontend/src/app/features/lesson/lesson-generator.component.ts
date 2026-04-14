import { Component, Input, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule, ReactiveFormsModule, FormBuilder, FormGroup, Validators } from '@angular/forms';
import { ActivatedRoute } from '@angular/router';
import { MatCardModule } from '@angular/material/card';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatSelectModule } from '@angular/material/select';
import { MatButtonModule } from '@angular/material/button';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { MatChipsModule } from '@angular/material/chips';
import { MatIconModule } from '@angular/material/icon';
import { MatTabsModule } from '@angular/material/tabs';
import { MatCheckboxModule } from '@angular/material/checkbox';
import { firstValueFrom } from 'rxjs';
import { ApiService } from '../../core/services/api.service';

@Component({
  selector: 'app-lesson-generator',
  standalone: true,
  imports: [
    CommonModule,
    FormsModule,
    ReactiveFormsModule,
    MatCardModule,
    MatFormFieldModule,
    MatInputModule,
    MatSelectModule,
    MatButtonModule,
    MatProgressSpinnerModule,
    MatChipsModule,
    MatIconModule,
    MatTabsModule,
    MatCheckboxModule
  ],
  templateUrl: './lesson-generator.component.html',
  styleUrls: ['./lesson-generator.component.scss']
})
export class LessonGeneratorComponent implements OnInit {
  @Input() learningUnitId!: number;
  
  lessonForm!: FormGroup;
  isGenerating = false;
  generatedLesson: any = null;
  isGeneratingMindmap = false;
  isGeneratingMentorScript = false;
  generatedMindmap: any = null;
  generatedMentorScript: any = null;
  cognitiveLoadMetrics: any = null;
  adaptedLesson: any = null;
  isAdaptingLesson = false;
  isClassifyingObjective = false;
  isAdjustingDifficulty = false;
  bloomClassification: any = null;
  adaptiveDifficultyResult: any = null;
  objectiveDraft = '';
  performanceScore = 70;
  learnerId = 1;
  errorMessage = '';
  successMessage = '';

  adaptOptions = {
    learner_level: 'intermediate',
    learning_style: 'visual',
    interests: '',
    performance_data: ''
  };
  
  lessonTypes = [
    { value: 'self_learning', label: 'Self-Learning' },
    { value: 'mentor_led', label: 'Mentor-Led' },
    { value: 'code_along', label: 'Live Code-Along' },
    { value: 'activity_based', label: 'Activity-Based' }
  ];
  
  bloomLevels = [
    { value: 'remember', label: 'Remember', order: 1 },
    { value: 'understand', label: 'Understand', order: 2 },
    { value: 'apply', label: 'Apply', order: 3 },
    { value: 'analyze', label: 'Analyze', order: 4 },
    { value: 'evaluate', label: 'Evaluate', order: 5 },
    { value: 'create', label: 'Create', order: 6 }
  ];
  
  languages = [
    { code: 'en', name: 'English' },
    { code: 'es', name: 'Spanish' },
    { code: 'fr', name: 'French' },
    { code: 'de', name: 'German' },
    { code: 'zh', name: 'Chinese' },
    { code: 'ar', name: 'Arabic' }
  ];

  constructor(
    private fb: FormBuilder,
    private apiService: ApiService,
    private route: ActivatedRoute
  ) {}

  ngOnInit() {
    if (!this.learningUnitId) {
      const paramId = Number(this.route.snapshot.paramMap.get('learningUnitId'));
      this.learningUnitId = Number.isFinite(paramId) ? paramId : 0;
    }
    this.learningUnitId = Number(this.learningUnitId);
    this.initializeForm();
    this.loadCognitiveLoadMetrics();
    if (!this.learningUnitId) {
      this.errorMessage = 'Missing learning unit id. Open this page from Course Workspace.';
    }
  }

  initializeForm() {
    this.lessonForm = this.fb.group({
      lesson_type: ['self_learning', Validators.required],
      bloom_level: ['apply'],
      include_scenarios: [false],
      language: ['en'],
      profile_id: [null]
    });
  }

  async generateLesson() {
    if (this.lessonForm.invalid || !this.learningUnitId) return;

    this.isGenerating = true;
    this.errorMessage = '';
    this.successMessage = '';
    try {
      const request = {
        learning_unit_id: this.learningUnitId,
        ...this.lessonForm.value
      };
      
      this.generatedLesson = await firstValueFrom(this.apiService.generateLesson(request));
      this.generatedMentorScript = null;
      this.adaptedLesson = null;
      this.successMessage = 'Lesson generated successfully.';
      console.log('Lesson generated:', this.generatedLesson);
    } catch (error) {
      console.error('Error generating lesson:', error);
      this.errorMessage = 'Failed to generate lesson. Please try again.';
    } finally {
      this.isGenerating = false;
    }
  }

  async regenerateLesson() {
    await this.generateLesson();
  }

  async generateMindmap() {
    if (!this.learningUnitId) return;

    this.isGeneratingMindmap = true;
    this.errorMessage = '';
    try {
      this.generatedMindmap = await firstValueFrom(this.apiService.generateMindmap(this.learningUnitId));
      this.successMessage = 'Mindmap generated.';
    } catch (error) {
      console.error('Error generating mindmap:', error);
      this.errorMessage = 'Failed to generate mindmap. Please try again.';
    } finally {
      this.isGeneratingMindmap = false;
    }
  }

  async generateMentorScript() {
    if (!this.generatedLesson?.id) {
      this.errorMessage = 'Generate a lesson first to create mentor script.';
      return;
    }

    this.isGeneratingMentorScript = true;
    this.errorMessage = '';
    try {
      this.generatedMentorScript = await firstValueFrom(
        this.apiService.generateMentorScript(this.generatedLesson.id)
      );
      this.successMessage = 'Mentor script generated.';
    } catch (error) {
      console.error('Error generating mentor script:', error);
      this.errorMessage = 'Failed to generate mentor script. Please try again.';
    } finally {
      this.isGeneratingMentorScript = false;
    }
  }

  async adaptLessonForLearner() {
    if (!this.generatedLesson?.id) {
      this.errorMessage = 'Generate a lesson first before adapting it.';
      return;
    }

    this.isAdaptingLesson = true;
    this.errorMessage = '';
    this.successMessage = '';
    try {
      this.adaptedLesson = await firstValueFrom(
        this.apiService.adaptLesson({
          lesson_id: this.generatedLesson.id,
          learner_level: this.adaptOptions.learner_level,
          learning_style: this.adaptOptions.learning_style,
          interests: this.adaptOptions.interests,
          performance_data: this.adaptOptions.performance_data
        })
      );
      this.successMessage = 'Adapted lesson generated.';
    } catch (error) {
      console.error('Error adapting lesson:', error);
      this.errorMessage = 'Failed to adapt lesson for learner profile.';
    } finally {
      this.isAdaptingLesson = false;
    }
  }

  async classifyObjective(): Promise<void> {
    if (!this.objectiveDraft.trim()) {
      this.errorMessage = 'Enter an objective to classify.';
      return;
    }

    this.isClassifyingObjective = true;
    this.errorMessage = '';
    try {
      this.bloomClassification = await firstValueFrom(
        this.apiService.classifyObjective(this.objectiveDraft.trim(), 'lesson authoring')
      );
      this.successMessage = 'Objective classification generated.';
    } catch (error) {
      console.error('Error classifying objective:', error);
      this.errorMessage = 'Failed to classify objective.';
    } finally {
      this.isClassifyingObjective = false;
    }
  }

  async adjustDifficulty(): Promise<void> {
    if (!this.learningUnitId) {
      this.errorMessage = 'Missing learning unit id for adaptive adjustment.';
      return;
    }

    this.isAdjustingDifficulty = true;
    this.errorMessage = '';
    try {
      this.adaptiveDifficultyResult = await firstValueFrom(
        this.apiService.adjustDifficulty({
          learner_id: this.learnerId,
          current_unit_id: this.learningUnitId,
          performance_score: this.performanceScore,
        })
      );
      this.successMessage = 'Adaptive difficulty recommendation generated.';
    } catch (error) {
      console.error('Error adjusting difficulty:', error);
      this.errorMessage = 'Failed to generate adaptive recommendation.';
    } finally {
      this.isAdjustingDifficulty = false;
    }
  }

  loadCognitiveLoadMetrics() {
    if (!this.learningUnitId) return;

    this.apiService.getCognitiveLoadMetrics(this.learningUnitId).subscribe({
      next: (metrics) => {
        this.cognitiveLoadMetrics = metrics;
      },
      error: () => {
        this.cognitiveLoadMetrics = null;
      }
    });
  }

  downloadLesson() {
    if (!this.generatedLesson) return;
    
    const blob = new Blob([this.generatedLesson.content], { type: 'text/markdown' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `lesson-${this.generatedLesson.id}.md`;
    a.click();
    window.URL.revokeObjectURL(url);
  }
}
