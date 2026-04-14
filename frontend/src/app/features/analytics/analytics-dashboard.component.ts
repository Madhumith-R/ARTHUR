import { Component, OnDestroy, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { ApiService } from '../../core/services/api.service';
import { SkillTree3DComponent } from './skill-tree-3d.component';

@Component({
  selector: 'app-analytics-dashboard',
  standalone: true,
  imports: [CommonModule, RouterLink, SkillTree3DComponent],
  template: `
    <section class="analytics-page">
      <header class="header-row">
        <div>
          <h2>Analytics Dashboard</h2>
          <p>Performance, risk indicators, and adaptive path insights.</p>
        </div>
        <a routerLink="/courses" class="back-link">Back to Courses</a>
      </header>

      <div *ngIf="isLoading" class="state">Loading analytics...</div>
      <div *ngIf="error" class="state error">{{ error }}</div>

      <div *ngIf="!isLoading && !error" class="stats-grid">
        <article class="stat-card">
          <h3>At-Risk Learners</h3>
          <p class="value">{{ analytics?.at_risk_count ?? 0 }}</p>
        </article>
        <article class="stat-card">
          <h3>Total Learners</h3>
          <p class="value">{{ analytics?.comparison?.total_learners ?? 0 }}</p>
        </article>
        <article class="stat-card">
          <h3>Course Average</h3>
          <p class="value">{{ analytics?.comparison?.course_average ?? 'N/A' }}</p>
        </article>
        <article class="stat-card">
          <h3>Your Average</h3>
          <p class="value">{{ analytics?.comparison?.learner_average ?? 'N/A' }}</p>
        </article>
      </div>

      <div *ngIf="!isLoading && !error" class="panels">
        <article class="panel">
          <h3>Adaptive Path Snapshot</h3>
          <div *ngIf="adaptivePath; else noPath">
            <p><strong>Recommended Units:</strong> {{ adaptivePath.recommended_next?.length || 0 }}</p>
            <p><strong>Current Mastery:</strong> {{ adaptivePath.current_mastery | json }}</p>
          </div>
          <ng-template #noPath>
            <p>No adaptive path available yet.</p>
          </ng-template>
        </article>

        <article class="panel">
          <h3>At-Risk Details</h3>
          <div *ngIf="atRiskLearners.length; else noRisk">
            <ul>
              <li *ngFor="let item of atRiskLearners | slice:0:10">
                Learner {{ item.learner_id }} | Score {{ item.score }}
              </li>
            </ul>
          </div>
          <ng-template #noRisk>
            <p>No at-risk learners detected for current filters.</p>
          </ng-template>
        </article>
      </div>

      <app-skill-tree-3d *ngIf="!isLoading && !error"></app-skill-tree-3d>
    </section>
  `,
  styles: [`
    .analytics-page { display: flex; flex-direction: column; gap: 1rem; }
    .header-row { display: flex; justify-content: space-between; align-items: center; gap: 1rem; }
    .header-row h2 { margin: 0; }
    .header-row p { margin: 0.25rem 0 0; color: #666666; }
    .back-link { color: #1f1f1f; text-decoration: none; font-weight: 600; }

    .state { background: #fbfbf9; border: 1px solid #d7d7d7; border-radius: 8px; padding: 1rem; }
    .state.error { background: #f0efeb; color: #3a3a3a; border-color: #d0cfca; }

    .stats-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
      gap: 0.75rem;
    }
    .stat-card {
      background: #fbfbf9;
      border: 1px solid #d7d7d7;
      border-radius: 8px;
      padding: 0.85rem;
    }
    .stat-card h3 { margin: 0 0 0.35rem; font-size: 0.9rem; color: #666666; }
    .value { margin: 0; font-size: 1.35rem; font-weight: 700; color: #111111; }

    .panels {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
      gap: 0.75rem;
    }
    .panel {
      background: #fbfbf9;
      border: 1px solid #d7d7d7;
      border-radius: 8px;
      padding: 0.9rem;
    }
    .panel h3 { margin: 0 0 0.6rem; }
    .panel p { margin: 0.3rem 0; }
    .panel ul { margin: 0; padding-left: 1.1rem; }
  `],
})
export class AnalyticsDashboardComponent implements OnInit, OnDestroy {
  courseId = 1;
  analytics: any = null;
  adaptivePath: any = null;
  isLoading = false;
  error = '';
  private refreshTimer: ReturnType<typeof setInterval> | null = null;

  constructor(
    private route: ActivatedRoute,
    private apiService: ApiService,
  ) {}

  ngOnInit(): void {
    const idParam = this.route.snapshot.paramMap.get('courseId');
    this.courseId = idParam ? Number(idParam) : 1;
    this.loadAnalytics();
    this.refreshTimer = setInterval(() => this.loadAnalytics(false), 10000);
  }

  ngOnDestroy(): void {
    if (this.refreshTimer) {
      clearInterval(this.refreshTimer);
      this.refreshTimer = null;
    }
  }

  private loadAnalytics(showLoader = true): void {
    if (showLoader) {
      this.isLoading = true;
    }
    this.error = '';

    this.apiService.getAnalytics(this.courseId).subscribe({
      next: (response) => {
        this.analytics = response;
        this.loadAdaptivePath(showLoader);
      },
      error: () => {
        this.error = 'Failed to load analytics. Confirm backend is running and data exists.';
        if (showLoader) {
          this.isLoading = false;
        }
      },
    });
  }

  private loadAdaptivePath(showLoader = true): void {
    this.apiService.getAdaptivePath(1, this.courseId).subscribe({
      next: (response) => {
        this.adaptivePath = response;
        if (showLoader) {
          this.isLoading = false;
        }
      },
      error: () => {
        // Keep analytics visible even if adaptive path is unavailable.
        this.adaptivePath = null;
        if (showLoader) {
          this.isLoading = false;
        }
      },
    });
  }

  get atRiskLearners(): Array<{ learner_id: number; score: number }> {
    const learners = this.analytics?.at_risk_learners;
    if (!Array.isArray(learners)) {
      return [];
    }

    return learners as Array<{ learner_id: number; score: number }>;
  }
}
