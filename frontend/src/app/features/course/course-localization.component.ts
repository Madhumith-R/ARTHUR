import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { firstValueFrom } from 'rxjs';
import { ApiService } from '../../core/services/api.service';

@Component({
  selector: 'app-course-localization',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterLink],
  template: `
    <section class="localization-page">
      <header class="header-row">
        <div>
          <h2>Course Localization</h2>
          <p>Translate and culturally adapt your course content for global learners.</p>
        </div>
        <a [routerLink]="['/courses', courseId, 'workspace']" class="back-link">Back to Workspace</a>
      </header>

      <div *ngIf="errorMessage" class="state error">{{ errorMessage }}</div>
      <div *ngIf="successMessage" class="state success">{{ successMessage }}</div>

      <article class="panel">
        <h3>Localization Settings</h3>
        <div class="grid">
          <label>
            <span>Target Language</span>
            <select [(ngModel)]="targetLanguage">
              <option *ngFor="let lang of languages" [value]="lang.code">
                {{ lang.name }} ({{ lang.code }})
              </option>
            </select>
          </label>

          <label>
            <span>Target Locale</span>
            <input [(ngModel)]="targetLocale" placeholder="e.g., es-ES" />
          </label>
        </div>

        <label class="checkbox-row">
          <input type="checkbox" [(ngModel)]="includeCulturalAdaptation" />
          Include cultural adaptation
        </label>

        <button type="button" (click)="runLocalization()" [disabled]="isBusy || !courseId">
          {{ isBusy ? 'Localizing...' : 'Localize Course' }}
        </button>
      </article>

      <article *ngIf="result" class="panel result-panel">
        <h3>Localization Result</h3>
        <p><strong>Status:</strong> {{ result.success ? 'Success' : 'Completed with issues' }}</p>
        <p><strong>Language:</strong> {{ result.target_language }}</p>
        <p><strong>Locale:</strong> {{ result.target_locale }}</p>
        <p><strong>Total Items:</strong> {{ result.summary?.total_items ?? 0 }}</p>
        <p><strong>Failed Items:</strong> {{ result.summary?.failed_items ?? 0 }}</p>
      </article>
    </section>
  `,
  styles: [
    `
      .localization-page {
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
        color: #666666;
      }

      .back-link {
        color: #1a1a1a;
        text-decoration: none;
        font-weight: 600;
      }

      .panel {
        border: 1px solid #d7d7d7;
        border-radius: 10px;
        background: #fbfbf9;
        padding: 1rem;
      }

      .panel h3 {
        margin: 0 0 0.75rem;
      }

      .grid {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 0.75rem;
      }

      label {
        display: flex;
        flex-direction: column;
        gap: 0.3rem;
      }

      input,
      select {
        border: 1px solid #cfcfcb;
        border-radius: 8px;
        padding: 0.55rem 0.7rem;
        background: #ffffff;
      }

      .checkbox-row {
        margin: 0.8rem 0;
        flex-direction: row;
        align-items: center;
        gap: 0.5rem;
      }

      button {
        border: 1px solid #1a1a1a;
        background: #1a1a1a;
        color: #f6f6f4;
        border-radius: 8px;
        padding: 0.5rem 0.75rem;
        cursor: pointer;
      }

      .state {
        padding: 0.75rem 0.9rem;
        border: 1px solid #d7d7d7;
        border-radius: 8px;
      }

      .state.error {
        background: #f7ecec;
        border-color: #dfc7c7;
        color: #782f2f;
      }

      .state.success {
        background: #edf5f1;
        border-color: #cde0d7;
        color: #24553d;
      }

      @media (max-width: 768px) {
        .grid {
          grid-template-columns: 1fr;
        }
      }
    `,
  ],
})
export class CourseLocalizationComponent implements OnInit {
  courseId = 0;
  languages: Array<{ code: string; name: string }> = [];
  targetLanguage = 'es';
  targetLocale = 'es-ES';
  includeCulturalAdaptation = true;
  isBusy = false;
  result: any = null;
  errorMessage = '';
  successMessage = '';

  constructor(
    private route: ActivatedRoute,
    private apiService: ApiService,
  ) {}

  async ngOnInit(): Promise<void> {
    const routeCourseId = Number(this.route.snapshot.paramMap.get('courseId'));
    this.courseId = Number.isFinite(routeCourseId) ? routeCourseId : 0;
    if (!this.courseId) {
      this.errorMessage = 'Missing course id.';
      return;
    }

    try {
      const response = await firstValueFrom(this.apiService.getSupportedLanguages());
      this.languages = response?.languages || [];
    } catch {
      this.languages = [
        { code: 'es', name: 'Spanish' },
        { code: 'fr', name: 'French' },
        { code: 'de', name: 'German' },
      ];
    }
  }

  async runLocalization(): Promise<void> {
    if (!this.courseId || !this.targetLanguage) {
      return;
    }

    this.isBusy = true;
    this.errorMessage = '';
    this.successMessage = '';
    this.result = null;

    try {
      this.result = await firstValueFrom(
        this.apiService.localizeCourse({
          course_id: this.courseId,
          target_language: this.targetLanguage,
          target_locale: this.targetLocale || undefined,
          include_cultural_adaptation: this.includeCulturalAdaptation,
        })
      );
      this.successMessage = 'Localization completed.';
    } catch {
      this.errorMessage = 'Localization failed. Verify backend and LLM provider configuration.';
    } finally {
      this.isBusy = false;
    }
  }
}
