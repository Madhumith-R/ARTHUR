import { Routes } from '@angular/router';
import { DashboardComponent } from './dashboard.component';
import { CourseWizardComponent } from './features/course/course-wizard.component';
import { CourseListComponent } from './features/course/course-list.component';
import { CourseWorkspaceComponent } from './features/course/course-workspace.component';
import { CourseLocalizationComponent } from './features/course/course-localization.component';
import { LessonGeneratorComponent } from './features/lesson/lesson-generator.component';
import { AssessmentBuilderComponent } from './features/assessment/assessment-builder.component';
import { LMSExportComponent } from './features/export/lms-export.component';
import { AnalyticsDashboardComponent } from './features/analytics/analytics-dashboard.component';

export const routes: Routes = [
  { path: '', redirectTo: '/dashboard', pathMatch: 'full' },
  { path: 'dashboard', component: DashboardComponent },
  { path: 'courses', component: CourseListComponent },
  { path: 'courses/create', component: CourseWizardComponent },
  { path: 'courses/:courseId/workspace', component: CourseWorkspaceComponent },
  { path: 'courses/:courseId/localization', component: CourseLocalizationComponent },
  { path: 'analytics/:courseId', component: AnalyticsDashboardComponent },
  { path: 'lessons/:learningUnitId', component: LessonGeneratorComponent },
  { path: 'assessments/:learningUnitId', component: AssessmentBuilderComponent },
  { path: 'export/:courseId', component: LMSExportComponent },
  { path: '**', redirectTo: '/dashboard' }
];
