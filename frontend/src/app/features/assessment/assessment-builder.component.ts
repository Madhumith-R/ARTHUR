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
import { MatCheckboxModule } from '@angular/material/checkbox';
import { MatSliderModule } from '@angular/material/slider';
import { firstValueFrom } from 'rxjs';
import { ApiService } from '../../core/services/api.service';

@Component({
  selector: 'app-assessment-builder',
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
    MatCheckboxModule,
    MatSliderModule
  ],
  templateUrl: './assessment-builder.component.html',
  styleUrls: ['./assessment-builder.component.scss']
})
export class AssessmentBuilderComponent implements OnInit {
  @Input() learningUnitId!: number;
  
  assessmentForm!: FormGroup;
  isGenerating = false;
  generatedAssessment: any = null;
  generatedRubric: any = null;
  generatedFeedback: any = null;
  isGeneratingRubric = false;
  isGeneratingFeedback = false;
  errorMessage = '';
  successMessage = '';

  rubricDraft = {
    assignment_description: '',
    objectives: '',
    total_points: 100,
    rubric_type: 'analytic'
  };

  feedbackDraft = {
    learner_id: 1,
    question: '',
    learner_response: '',
    correct_answer: '',
    question_type: 'short_answer'
  };
  
  assessmentTypes = [
    { value: 'mcq', label: 'Multiple Choice Questions' },
    { value: 'subjective', label: 'Subjective Questions' },
    { value: 'scenario', label: 'Scenario-Based' },
    { value: 'conceptual', label: 'Conceptual Understanding' }
  ];
  
  bloomLevels = [
    { value: 'remember', label: 'Remember' },
    { value: 'understand', label: 'Understand' },
    { value: 'apply', label: 'Apply' },
    { value: 'analyze', label: 'Analyze' },
    { value: 'evaluate', label: 'Evaluate' },
    { value: 'create', label: 'Create' }
  ];
  
  difficulties = ['beginner', 'intermediate', 'advanced'];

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
    this.initializeForm();
    if (!this.learningUnitId) {
      this.errorMessage = 'Missing learning unit id. Open this page from Course Workspace.';
    }
  }

  initializeForm() {
    this.assessmentForm = this.fb.group({
      assessment_type: ['mcq', Validators.required],
      bloom_level: ['apply', Validators.required],
      difficulty: ['intermediate', Validators.required],
      count: [5, [Validators.required, Validators.min(1), Validators.max(50)]],
      include_rubric: [false],
      balanced: [false]
    });
  }

  async generateAssessment() {
    if (this.assessmentForm.invalid || !this.learningUnitId) return;

    this.isGenerating = true;
    this.errorMessage = '';
    this.successMessage = '';
    try {
      const request = {
        learning_unit_id: this.learningUnitId,
        ...this.assessmentForm.value
      };
      
      this.generatedAssessment = await firstValueFrom(this.apiService.generateAssessment(request));
      this.generatedRubric = null;
      this.generatedFeedback = null;
      this.successMessage = 'Assessment generated successfully.';
      console.log('Assessment generated:', this.generatedAssessment);
    } catch (error) {
      console.error('Error generating assessment:', error);
      this.errorMessage = 'Failed to generate assessment. Please try again.';
    } finally {
      this.isGenerating = false;
    }
  }

  async regenerateAssessment() {
    await this.generateAssessment();
  }

  async generateRubric() {
    if (!this.rubricDraft.assignment_description.trim()) {
      this.errorMessage = 'Add assignment description before generating rubric.';
      return;
    }

    this.isGeneratingRubric = true;
    this.errorMessage = '';
    try {
      this.generatedRubric = await firstValueFrom(
        this.apiService.generateRubric({
          assignment_description: this.rubricDraft.assignment_description,
          objectives: this.rubricDraft.objectives
            .split(',')
            .map((item) => item.trim())
            .filter((item) => item.length > 0),
          total_points: this.rubricDraft.total_points,
          rubric_type: this.rubricDraft.rubric_type,
        })
      );
      this.successMessage = 'Rubric generated.';
    } catch (error) {
      console.error('Error generating rubric:', error);
      this.errorMessage = 'Failed to generate rubric.';
    } finally {
      this.isGeneratingRubric = false;
    }
  }

  async generateFeedback() {
    if (!this.generatedAssessment?.id) {
      this.errorMessage = 'Generate an assessment before generating feedback.';
      return;
    }
    if (!this.feedbackDraft.question.trim() || !this.feedbackDraft.learner_response.trim()) {
      this.errorMessage = 'Add question and learner response to generate feedback.';
      return;
    }

    this.isGeneratingFeedback = true;
    this.errorMessage = '';
    try {
      this.generatedFeedback = await firstValueFrom(
        this.apiService.generateFeedback({
          learner_id: this.feedbackDraft.learner_id,
          assessment_id: this.generatedAssessment.id,
          question: this.feedbackDraft.question,
          learner_response: this.feedbackDraft.learner_response,
          correct_answer: this.feedbackDraft.correct_answer,
          question_type: this.feedbackDraft.question_type,
        })
      );
      this.successMessage = 'Personalized feedback generated.';
    } catch (error) {
      console.error('Error generating feedback:', error);
      this.errorMessage = 'Failed to generate feedback.';
    } finally {
      this.isGeneratingFeedback = false;
    }
  }

  downloadAssessment() {
    if (!this.generatedAssessment) return;
    
    const content = JSON.stringify(this.generatedAssessment, null, 2);
    const blob = new Blob([content], { type: 'application/json' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `assessment-${this.generatedAssessment.id}.json`;
    a.click();
    window.URL.revokeObjectURL(url);
  }
}
