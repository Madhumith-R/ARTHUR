import { Component, OnDestroy, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router } from '@angular/router';
import { ApiService } from './core/services/api.service';

@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [CommonModule],
  template: `
    <div class="dashboard">
      <header class="dashboard-header">
        <h1>Course Automation Platform</h1>
        <p>AI-powered instructional design for modern educators</p>
      </header>

      <div class="quick-actions">
        <button class="action-btn primary" (click)="createCourse()">
          <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
            <path d="M10 5v10M5 10h10" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          </svg>
          <span>Create Course</span>
        </button>
        <button class="action-btn" (click)="viewCourses()">
          <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
            <path d="M3 4h14M3 10h14M3 16h14" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          </svg>
          <span>My Courses</span>
        </button>
        <button class="action-btn" (click)="exportToLMS()">
          <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
            <path d="M10 3v10m0 0l4-4m-4 4l-4-4m9 7v2a2 2 0 01-2 2H5a2 2 0 01-2-2v-2" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          </svg>
          <span>Export</span>
        </button>
      </div>

      <div class="stats-grid">
        <div class="stat-card">
          <div class="stat-label">Courses</div>
          <div class="stat-value">{{ courseCount }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">Lessons</div>
          <div class="stat-value">0</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">Assessments</div>
          <div class="stat-value">0</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">Exports</div>
          <div class="stat-value">0</div>
        </div>
      </div>

      <div class="features-section">
        <h2>Platform Capabilities</h2>
        <div class="features-grid">
          <div class="feature-card">
            <div class="feature-icon">
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
                <path d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
              </svg>
            </div>
            <h3>AI Content Generation</h3>
            <p>Intelligent lesson creation using local Ollama models</p>
          </div>

          <div class="feature-card">
            <div class="feature-icon">
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
                <path d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
              </svg>
            </div>
            <h3>Smart Assessments</h3>
            <p>Bloom's taxonomy-aligned evaluation tools</p>
          </div>

          <div class="feature-card">
            <div class="feature-icon">
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
                <path d="M12 6V4m0 2a2 2 0 100 4m0-4a2 2 0 110 4m-6 8a2 2 0 100-4m0 4a2 2 0 110-4m0 4v2m0-6V4m6 6v10m6-2a2 2 0 100-4m0 4a2 2 0 110-4m0 4v2m0-6V4" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
              </svg>
            </div>
            <h3>Adaptive Paths</h3>
            <p>Personalized learning experiences</p>
          </div>

          <div class="feature-card">
            <div class="feature-icon">
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
                <path d="M3 15a4 4 0 004 4h9a5 5 0 10-.1-9.999 5.002 5.002 0 10-9.78 2.096A4.001 4.001 0 003 15z" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
              </svg>
            </div>
            <h3>LMS Integration</h3>
            <p>Seamless Markdown + JSX export</p>
          </div>
        </div>
      </div>

      <div class="system-status">
        <div class="status-header">
          <h3>System Status</h3>
          <span class="status-badge online">Online</span>
        </div>
        <div class="status-items">
          <div class="status-item">
            <span class="status-dot"></span>
            <span class="status-text">Backend API</span>
            <span class="status-url">localhost:8000</span>
          </div>
          <div class="status-item">
            <span class="status-dot"></span>
            <span class="status-text">Ollama LLM</span>
            <span class="status-url">3 models available</span>
          </div>
        </div>
      </div>
    </div>
  `,
  styles: [`
    :host {
      --primary: #111111;
      --text-primary: #1a1a1a;
      --text-secondary: #666666;
      --border: #d7d7d7;
      --bg-card: #fbfbf9;
    }

    .dashboard {
      max-width: 1024px;
      margin: 0 auto;
    }

    .dashboard-header {
      margin-bottom: 3rem;
    }

    .dashboard-header h1 {
      font-size: 2rem;
      font-weight: 600;
      color: var(--text-primary);
      margin: 0 0 0.5rem 0;
      letter-spacing: -0.025em;
    }

    .dashboard-header p {
      font-size: 1rem;
      color: var(--text-secondary);
      margin: 0;
    }

    .quick-actions {
      display: flex;
      gap: 0.75rem;
      margin-bottom: 3rem;
      flex-wrap: wrap;
    }

    .action-btn {
      display: inline-flex;
      align-items: center;
      gap: 0.5rem;
      padding: 0.75rem 1.25rem;
      font-size: 0.875rem;
      font-weight: 500;
      border-radius: 8px;
      border: 1px solid var(--border);
      background: var(--bg-card);
      color: var(--text-primary);
      cursor: pointer;
      transition: all 0.15s ease;
    }

    .action-btn:hover {
      border-color: var(--primary);
      color: var(--primary);
      background: #efefeb;
    }

    .action-btn.primary {
      background: var(--primary);
      border-color: var(--primary);
      color: #f5f5f3;
    }

    .action-btn.primary:hover {
      background: #000000;
      border-color: #000000;
      color: #f5f5f3;
    }

    .stats-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
      gap: 1rem;
      margin-bottom: 3rem;
    }

    .stat-card {
      background: var(--bg-card);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 1.5rem;
    }

    .stat-label {
      font-size: 0.875rem;
      color: var(--text-secondary);
      margin-bottom: 0.5rem;
    }

    .stat-value {
      font-size: 2rem;
      font-weight: 600;
      color: var(--text-primary);
    }

    .features-section {
      margin-bottom: 3rem;
    }

    .features-section h2 {
      font-size: 1.25rem;
      font-weight: 600;
      color: var(--text-primary);
      margin: 0 0 1.5rem 0;
    }

    .features-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
      gap: 1rem;
    }

    .feature-card {
      background: var(--bg-card);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 1.5rem;
    }

    .feature-icon {
      width: 40px;
      height: 40px;
      border-radius: 8px;
      background: #ecece8;
      display: flex;
      align-items: center;
      justify-content: center;
      margin-bottom: 1rem;
      color: #2f2f2f;
    }

    .feature-card h3 {
      font-size: 1rem;
      font-weight: 600;
      color: var(--text-primary);
      margin: 0 0 0.5rem 0;
    }

    .feature-card p {
      font-size: 0.875rem;
      color: var(--text-secondary);
      margin: 0;
      line-height: 1.5;
    }

    .system-status {
      background: var(--bg-card);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 1.5rem;
    }

    .status-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 1rem;
    }

    .status-header h3 {
      font-size: 1rem;
      font-weight: 600;
      color: var(--text-primary);
      margin: 0;
    }

    .status-badge {
      font-size: 0.75rem;
      font-weight: 500;
      padding: 0.25rem 0.75rem;
      border-radius: 12px;
      background: #e4e4df;
      color: #292929;
    }

    .status-items {
      display: flex;
      flex-direction: column;
      gap: 0.75rem;
    }

    .status-item {
      display: flex;
      align-items: center;
      gap: 0.75rem;
      font-size: 0.875rem;
    }

    .status-dot {
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background: #3a3a3a;
    }

    .status-text {
      color: var(--text-primary);
      font-weight: 500;
    }

    .status-url {
      color: var(--text-secondary);
      margin-left: auto;
    }
  `]
})
export class DashboardComponent implements OnInit, OnDestroy {
  courseCount = 0;
  defaultCourseId: number | null = null;
  private refreshTimer: ReturnType<typeof setInterval> | null = null;

  constructor(
    private router: Router,
    private apiService: ApiService
  ) {}

  ngOnInit(): void {
    this.loadDashboardData();
    this.refreshTimer = setInterval(() => this.loadDashboardData(), 8000);
  }

  ngOnDestroy(): void {
    if (this.refreshTimer) {
      clearInterval(this.refreshTimer);
      this.refreshTimer = null;
    }
  }

  private loadDashboardData(): void {
    this.apiService.getCourses().subscribe({
      next: (courses) => {
        this.courseCount = courses.length;
        this.defaultCourseId = courses.length > 0 && courses[0].id ? courses[0].id : null;
      },
      error: () => {
        this.courseCount = 0;
        this.defaultCourseId = null;
      }
    });
  }

  createCourse() {
    this.router.navigate(['/courses/create']);
  }

  viewCourses() {
    this.router.navigate(['/courses']);
  }

  exportToLMS() {
    if (this.defaultCourseId) {
      this.router.navigate(['/export', this.defaultCourseId]);
      return;
    }
    this.router.navigate(['/courses']);
  }

  viewAnalytics() {
    if (this.defaultCourseId) {
      this.router.navigate(['/analytics', this.defaultCourseId]);
      return;
    }
    this.router.navigate(['/courses']);
  }
}
