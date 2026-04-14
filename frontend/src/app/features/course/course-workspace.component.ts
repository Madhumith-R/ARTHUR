import { Component, OnDestroy, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { ApiService, Course, LearningUnit, Module } from '../../core/services/api.service';

@Component({
  selector: 'app-course-workspace',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterLink],
  template: `
    <section class="workspace-page">
      <header class="header-row">
        <div>
          <h2>{{ course?.title || 'Course Workspace' }}</h2>
          <p>
            Manage modules and learning units, then continue to lessons and assessments.
          </p>
        </div>
        <a routerLink="/courses" class="back-link">Back to Courses</a>
      </header>

      <div *ngIf="error" class="state error">{{ error }}</div>
      <div *ngIf="statusMessage" class="state success">{{ statusMessage }}</div>

      <article class="panel create-module">
        <h3>Add Module</h3>
        <div class="form-row">
          <input
            type="text"
            [(ngModel)]="newModule.title"
            placeholder="Module title"
            aria-label="Module title"
          />
          <input
            type="text"
            [(ngModel)]="newModule.description"
            placeholder="Short module description"
            aria-label="Module description"
          />
          <button type="button" (click)="addModule()" [disabled]="isBusy || !newModule.title.trim()">
            Add Module
          </button>
        </div>
      </article>

      <div *ngIf="isLoading" class="state">Loading workspace...</div>

      <div *ngIf="!isLoading && modules.length === 0" class="state empty">
        No modules yet. Add your first module to start building learning units.
      </div>

      <section *ngFor="let module of modules" class="module-card">
        <div class="module-head">
          <div>
            <h3>{{ module.title }}</h3>
            <p>{{ module.description || 'No description provided.' }}</p>
          </div>
          <span class="badge">Module {{ module.sequence_order }}</span>
        </div>

        <div class="unit-form">
          <input
            type="text"
            [(ngModel)]="unitDrafts[module.id || 0].title"
            placeholder="Learning unit title"
            aria-label="Learning unit title"
          />
          <input
            type="text"
            [(ngModel)]="unitDrafts[module.id || 0].objectives"
            placeholder="Objectives (comma separated)"
            aria-label="Learning unit objectives"
          />
          <button
            type="button"
            (click)="addLearningUnit(module)"
            [disabled]="isBusy || !unitDrafts[module.id || 0].title.trim()">
            Add Learning Unit
          </button>
        </div>

        <div *ngIf="getUnits(module.id).length === 0" class="unit-empty">
          No learning units in this module yet.
        </div>

        <ul *ngIf="getUnits(module.id).length > 0" class="units-list">
          <li *ngFor="let unit of getUnits(module.id)">
            <div>
              <strong>{{ unit.sequence_order }}. {{ unit.title }}</strong>
              <p>{{ formatObjectives(unit.objectives) }}</p>
            </div>
            <div class="unit-actions">
              <button type="button" (click)="openLesson(unit.id)">Lesson</button>
              <button type="button" (click)="openAssessment(unit.id)">Assessment</button>
            </div>
          </li>
        </ul>
      </section>
    </section>
  `,
  styles: [
    `
      .workspace-page {
        display: flex;
        flex-direction: column;
        gap: 1rem;
      }

      .header-row {
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        gap: 1rem;
      }

      .header-row h2 {
        margin: 0;
      }

      .header-row p {
        margin: 0.35rem 0 0;
        color: #606060;
      }

      .back-link {
        text-decoration: none;
        font-weight: 600;
        color: #1a1a1a;
      }

      .state {
        padding: 0.8rem 1rem;
        border-radius: 8px;
        border: 1px solid #d7d7d7;
        background: #fbfbf9;
      }

      .state.error {
        color: #782f2f;
        background: #f7ecec;
        border-color: #dfc7c7;
      }

      .state.success {
        color: #24553d;
        background: #edf5f1;
        border-color: #cde0d7;
      }

      .panel,
      .module-card {
        background: #fbfbf9;
        border: 1px solid #d7d7d7;
        border-radius: 10px;
        padding: 1rem;
      }

      .panel h3,
      .module-head h3 {
        margin: 0 0 0.5rem;
      }

      .module-head {
        display: flex;
        justify-content: space-between;
        gap: 0.75rem;
      }

      .module-head p {
        margin: 0;
        color: #666666;
      }

      .badge {
        height: fit-content;
        padding: 0.2rem 0.55rem;
        border-radius: 999px;
        background: #ecece8;
        color: #343434;
        font-size: 0.75rem;
      }

      .form-row,
      .unit-form {
        display: grid;
        grid-template-columns: 1fr 1fr auto;
        gap: 0.6rem;
      }

      input {
        border: 1px solid #cfcfcb;
        background: #ffffff;
        border-radius: 8px;
        padding: 0.55rem 0.7rem;
      }

      button {
        border: 1px solid #1a1a1a;
        background: #1a1a1a;
        color: #f6f6f4;
        border-radius: 8px;
        padding: 0.5rem 0.75rem;
        cursor: pointer;
      }

      button:disabled {
        opacity: 0.55;
        cursor: not-allowed;
      }

      .units-list {
        list-style: none;
        margin: 0.8rem 0 0;
        padding: 0;
        display: flex;
        flex-direction: column;
        gap: 0.6rem;
      }

      .units-list li {
        border: 1px solid #d9d9d6;
        background: #f3f3f0;
        border-radius: 8px;
        padding: 0.7rem;
        display: flex;
        justify-content: space-between;
        gap: 0.75rem;
      }

      .units-list p {
        margin: 0.25rem 0 0;
        color: #666666;
        font-size: 0.85rem;
      }

      .unit-actions {
        display: flex;
        gap: 0.45rem;
        align-items: flex-start;
      }

      .unit-actions button {
        background: #ffffff;
        color: #1a1a1a;
        border-color: #c7c7c4;
      }

      .unit-empty {
        margin-top: 0.7rem;
        color: #666666;
        font-size: 0.9rem;
      }

      @media (max-width: 900px) {
        .form-row,
        .unit-form {
          grid-template-columns: 1fr;
        }

        .units-list li {
          flex-direction: column;
        }
      }
    `,
  ],
})
export class CourseWorkspaceComponent implements OnInit, OnDestroy {
  courseId = 0;
  course: Course | null = null;
  modules: Module[] = [];
  learningUnitsByModule: Record<number, LearningUnit[]> = {};
  unitDrafts: Record<number, { title: string; objectives: string }> = {};
  isLoading = false;
  isBusy = false;
  error = '';
  statusMessage = '';
  private statusTimer: ReturnType<typeof setTimeout> | null = null;

  newModule = {
    title: '',
    description: '',
  };

  constructor(
    private route: ActivatedRoute,
    private router: Router,
    private apiService: ApiService,
  ) {}

  ngOnInit(): void {
    const routeCourseId = Number(this.route.snapshot.paramMap.get('courseId'));
    this.courseId = Number.isFinite(routeCourseId) ? routeCourseId : 0;
    if (!this.courseId) {
      this.error = 'Missing course id for workspace.';
      return;
    }
    this.loadWorkspace();
  }

  ngOnDestroy(): void {
    if (this.statusTimer) {
      clearTimeout(this.statusTimer);
      this.statusTimer = null;
    }
  }

  loadWorkspace(): void {
    this.isLoading = true;
    this.error = '';

    this.apiService.getCourse(this.courseId).subscribe({
      next: (course) => {
        this.course = course;
      },
      error: () => {
        this.error = 'Could not load selected course.';
      },
    });

    this.apiService.getModules(this.courseId).subscribe({
      next: (modules) => {
        this.modules = (modules || []).sort((a, b) => a.sequence_order - b.sequence_order);
        this.modules.forEach((module) => {
          if (!module.id) {
            return;
          }
          this.unitDrafts[module.id] = this.unitDrafts[module.id] || { title: '', objectives: '' };
          this.loadUnits(module.id);
        });
        this.isLoading = false;
      },
      error: () => {
        this.error = 'Could not load modules for this course.';
        this.isLoading = false;
      },
    });
  }

  loadUnits(moduleId: number): void {
    this.apiService.getLearningUnits(moduleId).subscribe({
      next: (units) => {
        this.learningUnitsByModule[moduleId] = (units || []).sort((a, b) => a.sequence_order - b.sequence_order);
      },
      error: () => {
        this.learningUnitsByModule[moduleId] = [];
      },
    });
  }

  addModule(): void {
    if (!this.newModule.title.trim() || !this.courseId) {
      return;
    }

    this.isBusy = true;
    const nextOrder = this.modules.length + 1;
    this.apiService
      .createModule({
        course_id: this.courseId,
        title: this.newModule.title.trim(),
        description: this.newModule.description.trim() || `Module ${nextOrder}`,
        sequence_order: nextOrder,
        duration_hours: 2,
      })
      .subscribe({
        next: (created) => {
          this.modules = [...this.modules, created].sort((a, b) => a.sequence_order - b.sequence_order);
          if (created.id) {
            this.unitDrafts[created.id] = { title: '', objectives: '' };
            this.learningUnitsByModule[created.id] = [];
          }
          this.newModule = { title: '', description: '' };
          this.showStatus('Module added.');
          this.isBusy = false;
        },
        error: () => {
          this.error = 'Failed to create module.';
          this.isBusy = false;
        },
      });
  }

  addLearningUnit(module: Module): void {
    if (!module.id) {
      return;
    }
    const draft = this.unitDrafts[module.id] || { title: '', objectives: '' };
    if (!draft.title.trim()) {
      return;
    }

    this.isBusy = true;
    const existingUnits = this.getUnits(module.id);
    const objectives = draft.objectives
      .split(',')
      .map((item) => item.trim())
      .filter((item) => item.length > 0);

    this.apiService
      .createLearningUnit({
        module_id: module.id,
        title: draft.title.trim(),
        objectives: objectives.length ? objectives : ['Understand key concepts'],
        sequence_order: existingUnits.length + 1,
        unit_type: 'lesson',
        difficulty_level: this.course?.difficulty_level || 'intermediate',
        duration_minutes: 30,
      })
      .subscribe({
        next: (created) => {
          this.learningUnitsByModule[module.id!] = [...existingUnits, created].sort(
            (a, b) => a.sequence_order - b.sequence_order,
          );
          this.unitDrafts[module.id!] = { title: '', objectives: '' };
          this.showStatus('Learning unit added.');
          this.isBusy = false;
        },
        error: () => {
          this.error = 'Failed to create learning unit.';
          this.isBusy = false;
        },
      });
  }

  getUnits(moduleId?: number): LearningUnit[] {
    if (!moduleId) {
      return [];
    }
    return this.learningUnitsByModule[moduleId] || [];
  }

  formatObjectives(objectives: string[]): string {
    if (!Array.isArray(objectives) || objectives.length === 0) {
      return 'No objectives added.';
    }
    return objectives.join(' | ');
  }

  openLesson(learningUnitId?: number): void {
    if (!learningUnitId) {
      return;
    }
    this.router.navigate(['/lessons', learningUnitId]);
  }

  openAssessment(learningUnitId?: number): void {
    if (!learningUnitId) {
      return;
    }
    this.router.navigate(['/assessments', learningUnitId]);
  }

  private showStatus(message: string): void {
    this.error = '';
    this.statusMessage = message;
    if (this.statusTimer) {
      clearTimeout(this.statusTimer);
    }
    this.statusTimer = setTimeout(() => {
      this.statusMessage = '';
    }, 2500);
  }
}