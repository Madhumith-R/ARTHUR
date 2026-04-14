import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule, ReactiveFormsModule, FormBuilder, FormGroup, Validators, FormArray } from '@angular/forms';
import { MatStepperModule } from '@angular/material/stepper';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatSelectModule } from '@angular/material/select';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatCardModule } from '@angular/material/card';
import { MatChipsModule } from '@angular/material/chips';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { Router } from '@angular/router';
import { firstValueFrom } from 'rxjs';
import { ApiService } from '../../core/services/api.service';

@Component({
  selector: 'app-course-wizard',
  standalone: true,
  imports: [
    CommonModule,
    FormsModule,
    ReactiveFormsModule,
    MatStepperModule,
    MatFormFieldModule,
    MatInputModule,
    MatSelectModule,
    MatButtonModule,
    MatIconModule,
    MatCardModule,
    MatChipsModule,
    MatProgressSpinnerModule
  ],
  templateUrl: './course-wizard.component.html',
  styleUrls: ['./course-wizard.component.scss']
})
export class CourseWizardComponent implements OnInit {
  courseForm!: FormGroup;
  modulesForm!: FormGroup;
  isGenerating = false;
  generatedOutline: any = null;
  createdCourse: any = null;
  createdModulesCount = 0;
  errorMessage = '';
  successMessage = '';

  difficultyLevels = ['beginner', 'intermediate', 'advanced'];

  constructor(
    private fb: FormBuilder,
    private apiService: ApiService,
    private router: Router
  ) {}

  ngOnInit() {
    this.initializeForms();
  }

  initializeForms() {
    this.courseForm = this.fb.group({
      title: ['', Validators.required],
      description: ['', Validators.required],
      difficulty_level: ['intermediate', Validators.required],
      estimated_duration_hours: [10, [Validators.required, Validators.min(1)]],
      instructor_id: [1, Validators.required] // Default to 1 for demo
    });

    this.modulesForm = this.fb.group({
      num_modules: [5, [Validators.required, Validators.min(1), Validators.max(20)]],
      modules: this.fb.array([])
    });
  }

  get modules(): FormArray {
    return this.modulesForm.get('modules') as FormArray;
  }

  async createCourse() {
    if (this.courseForm.invalid) return;

    this.isGenerating = true;
    this.errorMessage = '';
    this.successMessage = '';
    try {
      this.createdCourse = await this.apiService.createCourse(this.courseForm.value);
      this.successMessage = 'Course created successfully.';
      console.log('Course created:', this.createdCourse);
    } catch (error) {
      console.error('Error creating course:', error);
      this.errorMessage = 'Failed to create course. Please try again.';
    } finally {
      this.isGenerating = false;
    }
  }

  async generateOutline() {
    if (!this.createdCourse) return;

    this.isGenerating = true;
    this.errorMessage = '';
    try {
      const numModules = this.modulesForm.get('num_modules')?.value || 5;
      this.generatedOutline = await this.apiService.generateCourseOutline(
        this.createdCourse.id,
        numModules
      );
      this.successMessage = 'Outline generated successfully.';
      console.log('Generated outline:', this.generatedOutline);
    } catch (error) {
      console.error('Error generating outline:', error);
      this.errorMessage = 'Failed to generate course outline. Please try again.';
    } finally {
      this.isGenerating = false;
    }
  }

  async createModules() {
    if (!this.createdCourse) return;

    this.isGenerating = true;
    this.errorMessage = '';

    try {
      const numModules = this.modulesForm.get('num_modules')?.value || 5;
      const moduleTitles = this.extractModuleTitles(this.generatedOutline?.outline, numModules);

      const createPromises = moduleTitles.map((title, index) =>
        this.apiService.createModule({
          course_id: this.createdCourse.id,
          title,
          description: `Auto-generated module ${index + 1} for ${this.createdCourse.title}`,
          sequence_order: index + 1,
          duration_hours: 2
        })
      );

      const createdModules = await Promise.all(createPromises.map((obs) => firstValueFrom(obs)));
      this.createdModulesCount = createdModules.filter(Boolean).length;

      this.successMessage = `Created ${this.createdModulesCount} modules successfully.`;
    } catch (error) {
      console.error('Error creating modules:', error);
      this.errorMessage = 'Failed to create modules. Please try again.';
    } finally {
      this.isGenerating = false;
    }
  }

  async finishCourse() {
    if (this.createdCourse?.id) {
      this.router.navigate(['/courses', this.createdCourse.id, 'workspace']);
      return;
    }
    this.router.navigate(['/courses']);
  }

  private extractModuleTitles(outlineText: string | undefined, numModules: number): string[] {
    if (!outlineText) {
      return Array.from({ length: numModules }, (_, i) => `Module ${i + 1}`);
    }

    const titleMatches = outlineText
      .split('\n')
      .map((line) => line.trim())
      .filter((line) => /module\s*\d+/i.test(line))
      .slice(0, numModules)
      .map((line) => line.replace(/^[-*\d.\s]*/, '').trim());

    if (titleMatches.length >= numModules) {
      return titleMatches;
    }

    return [
      ...titleMatches,
      ...Array.from({ length: numModules - titleMatches.length }, (_, i) => `Module ${titleMatches.length + i + 1}`)
    ];
  }
}
