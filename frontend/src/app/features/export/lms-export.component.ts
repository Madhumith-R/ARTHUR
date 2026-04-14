import { Component, Input, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { MatChipsModule } from '@angular/material/chips';
import { MatCheckboxModule } from '@angular/material/checkbox';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute } from '@angular/router';
import { ApiService } from '../../core/services/api.service';

@Component({
  selector: 'app-lms-export',
  standalone: true,
  imports: [
    CommonModule,
    FormsModule,
    MatCardModule,
    MatButtonModule,
    MatIconModule,
    MatProgressSpinnerModule,
    MatChipsModule,
    MatCheckboxModule
  ],
  templateUrl: './lms-export.component.html',
  styleUrls: ['./lms-export.component.scss']
})
export class LMSExportComponent implements OnInit {
  @Input() courseId!: number;
  
  isExporting = false;
  exportResult: any = null;
  validationResult: any = null;
  exportedFiles: Array<{ filename: string; filepath?: string; size_kb?: number }> = [];
  errorMessage = '';
  successMessage = '';
  
  exportOptions = {
    include_assessments: true,
    language: 'en',
    validate_jsx: true,
    create_zip: true
  };

  constructor(
    private apiService: ApiService,
    private route: ActivatedRoute
  ) {}

  ngOnInit() {
    if (!this.courseId) {
      const paramId = Number(this.route.snapshot.paramMap.get('courseId'));
      this.courseId = Number.isFinite(paramId) ? paramId : 0;
    }

    if (!this.courseId) {
      this.errorMessage = 'Missing course id. Open export from Course List.';
      return;
    }

    this.loadExportedFiles();
  }

  async exportCourse() {
    if (!this.courseId) return;

    this.isExporting = true;
    this.exportResult = null;
    this.validationResult = null;
    this.errorMessage = '';
    this.successMessage = '';

    try {
      const request = {
        course_id: this.courseId,
        ...this.exportOptions
      };
      
      this.exportResult = await this.apiService.exportToLMS(request);

      // Validation details are optional and only shown when backend provides them.
      if (this.exportOptions.validate_jsx && this.exportResult.validation) {
        this.validationResult = this.exportResult.validation;
      }

      await this.loadExportedFiles();
      this.successMessage = 'Course export completed.';
      
      console.log('Export completed:', this.exportResult);
    } catch (error) {
      console.error('Error exporting course:', error);
      this.errorMessage = 'Failed to export course. Please try again.';
    } finally {
      this.isExporting = false;
    }
  }

  downloadExport() {
    if (!this.exportResult?.output_directory || !this.exportResult?.files?.length) return;
    this.successMessage = `Exported files are available in ${this.exportResult.output_directory}.`;
  }

  async loadExportedFiles() {
    if (!this.courseId) {
      this.exportedFiles = [];
      return;
    }

    try {
      const response = await this.apiService.listExportedFiles(this.courseId);
      this.exportedFiles = response?.files || [];
    } catch {
      this.exportedFiles = [];
    }
  }

  downloadFile(filename: string) {
    if (!filename) return;
    const url = this.apiService.getExportDownloadUrl(filename, this.exportResult?.output_directory);
    window.open(url, '_blank');
  }

  downloadValidationReport() {
    const reportPath = this.exportResult?.validation_report;
    if (!reportPath) return;

    const filename = String(reportPath).split('/').pop()?.split('\\').pop();
    if (!filename) return;

    const url = this.apiService.getArtifactDownloadUrl(filename, this.exportResult?.output_directory);
    window.open(url, '_blank');
  }

  downloadZipPackage() {
    const zipPath = this.exportResult?.zip_path;
    if (!zipPath) return;

    const filename = String(zipPath).split('/').pop()?.split('\\').pop();
    if (!filename) return;

    const url = this.apiService.getArtifactDownloadUrl(filename, this.exportResult?.output_directory);
    window.open(url, '_blank');
  }

  getValidationSummary(): string {
    if (!this.validationResult) return '';
    
    const { total_files, total_errors, total_warnings } = this.validationResult;
    return `${total_files} files validated: ${total_errors} errors, ${total_warnings} warnings`;
  }

  getExportedFileCount(): number {
    return this.exportedFiles.length || this.exportResult?.files?.length || 0;
  }
}
