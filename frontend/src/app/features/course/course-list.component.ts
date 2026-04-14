import { Component, OnDestroy, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router, RouterLink } from '@angular/router';
import { ApiService, Course } from '../../core/services/api.service';

@Component({
  selector: 'app-course-list',
  standalone: true,
  imports: [CommonModule, RouterLink],
  template: `
    <section class="course-list-page">
      <div class="header-row">
        <div>
          <h2>My Courses</h2>
          <p>Manage, export, and continue building your courses.</p>
        </div>
        <a class="primary-btn" routerLink="/courses/create">Create Course</a>
      </div>

      <div *ngIf="isLoading" class="state">Loading courses...</div>
      <div *ngIf="error" class="state error">{{ error }}</div>

      <div *ngIf="!isLoading && !error && courses.length === 0" class="state empty">
        <p>No courses found.</p>
        <a class="secondary-btn" routerLink="/courses/create">Create your first course</a>
      </div>

      <div *ngIf="!isLoading && courses.length > 0" class="grid">
        <article *ngFor="let course of courses" class="card">
          <div class="card-head">
            <h3>{{ course.title }}</h3>
            <span class="badge">{{ course.status || 'draft' }}</span>
          </div>

          <p class="desc">{{ course.description }}</p>

          <div class="meta">
            <span>{{ course.difficulty_level || 'intermediate' }}</span>
            <span>{{ course.estimated_duration_hours || 0 }}h</span>
          </div>

          <div class="actions">
            <button type="button" (click)="openWorkspace(course.id)">Workspace</button>
            <button type="button" (click)="openLocalization(course.id)">Localization</button>
            <button type="button" (click)="openAnalytics(course.id)">Analytics</button>
            <button type="button" (click)="openExport(course.id)">Export</button>
            <button type="button" (click)="deleteCourse(course.id)">Delete</button>
          </div>
        </article>
      </div>
    </section>
  `,
  styles: [`
    .course-list-page { display: flex; flex-direction: column; gap: 1rem; }
    .header-row { display: flex; justify-content: space-between; align-items: center; gap: 1rem; }
    .header-row h2 { margin: 0; font-size: 1.5rem; }
    .header-row p { margin: 0.25rem 0 0; color: #6b7280; }

    .primary-btn, .secondary-btn {
      border-radius: 8px; padding: 0.55rem 0.9rem; text-decoration: none; font-weight: 600;
    }
    .primary-btn { background: #2563eb; color: #fff; }
    .secondary-btn { background: #eff6ff; color: #1d4ed8; }

    .state { padding: 1rem; border-radius: 8px; background: #fff; border: 1px solid #e5e7eb; }
    .state.error { color: #b91c1c; background: #fef2f2; border-color: #fecaca; }
    .state.empty { text-align: center; }

    .grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
      gap: 1rem;
    }

    .card {
      border: 1px solid #e5e7eb;
      border-radius: 10px;
      padding: 1rem;
      background: #fff;
      display: flex;
      flex-direction: column;
      gap: 0.75rem;
    }

    .card-head { display: flex; justify-content: space-between; gap: 0.5rem; align-items: center; }
    .card-head h3 { margin: 0; font-size: 1rem; }
    .badge { font-size: 0.75rem; padding: 0.2rem 0.5rem; border-radius: 999px; background: #eef2ff; color: #3730a3; }
    .desc { margin: 0; color: #374151; line-height: 1.5; }

    .meta { display: flex; gap: 0.75rem; color: #6b7280; font-size: 0.85rem; }

    .actions { display: flex; gap: 0.5rem; margin-top: auto; }
    .actions button {
      border: 1px solid #d1d5db;
      background: #fff;
      color: #111827;
      border-radius: 8px;
      padding: 0.45rem 0.75rem;
      cursor: pointer;
    }
    .actions button:hover { border-color: #2563eb; color: #2563eb; }
  `]
})
export class CourseListComponent implements OnInit, OnDestroy {
  courses: Course[] = [];
  isLoading = false;
  error = '';
  private refreshTimer: ReturnType<typeof setInterval> | null = null;

  constructor(
    private apiService: ApiService,
    private router: Router
  ) {}

  ngOnInit(): void {
    this.loadCourses();
    this.refreshTimer = setInterval(() => this.loadCourses(false), 5000);
  }

  ngOnDestroy(): void {
    if (this.refreshTimer) {
      clearInterval(this.refreshTimer);
      this.refreshTimer = null;
    }
  }

  loadCourses(showLoader = true): void {
    if (showLoader) {
      this.isLoading = true;
    }
    this.error = '';

    this.apiService.getCourses().subscribe({
      next: (courses) => {
        this.courses = courses;
        if (showLoader) {
          this.isLoading = false;
        }
      },
      error: () => {
        this.error = 'Could not load courses. Make sure backend API is running.';
        if (showLoader) {
          this.isLoading = false;
        }
      }
    });
  }

  openExport(courseId?: number): void {
    if (!courseId) return;
    this.router.navigate(['/export', courseId]);
  }

  openAnalytics(courseId?: number): void {
    if (!courseId) return;
    this.router.navigate(['/analytics', courseId]);
  }

  openWorkspace(courseId?: number): void {
    if (!courseId) return;
    this.router.navigate(['/courses', courseId, 'workspace']);
  }

  openLocalization(courseId?: number): void {
    if (!courseId) return;
    this.router.navigate(['/courses', courseId, 'localization']);
  }

  deleteCourse(courseId?: number): void {
    if (!courseId) return;
    const confirmDelete = window.confirm('Delete this course? This cannot be undone.');
    if (!confirmDelete) return;

    this.apiService.deleteCourse(courseId).subscribe({
      next: () => {
        this.courses = this.courses.filter((c) => c.id !== courseId);
      },
      error: () => {
        this.error = 'Failed to delete course.';
      }
    });
  }
}
