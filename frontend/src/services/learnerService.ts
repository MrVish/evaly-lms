/**
 * Service for learner portal functionality with enhanced error handling and resilience
 * Requirements: 8.1, 8.2, 8.3, 8.4, 8.5
 */

import {
  LearningModule,
  ModuleWithPages,
  LearningProgress,
  Assessment,
  AssessmentAttempt,
  AssessmentSession,
  AssessmentEligibility,
  AttemptResult,
  LearnerDashboardData
} from '../types/learner';
import errorService from './errorService';

class LearnerService {
  private baseUrl = '/api/v1';

  private async makeRequest<T>(url: string, options: RequestInit = {}, operationType: string = 'default'): Promise<T> {
    const token = localStorage.getItem('authToken');
    
    const requestOptions = {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`,
        ...options.headers
      }
    };

    return errorService.apiRequest<T>(url, requestOptions, operationType);
  }

  // Module browsing and content access
  async getAssignedModules(): Promise<Array<LearningModule & { progress: LearningProgress }>> {
    return this.makeRequest<Array<LearningModule & { progress: LearningProgress }>>(
      `${this.baseUrl}/learner/modules`
    );
  }

  async getModuleContent(moduleId: string): Promise<ModuleWithPages> {
    // Get module info and pages separately
    const [module, pages] = await Promise.all([
      this.makeRequest<any>(`${this.baseUrl}/content/modules/${moduleId}`),
      this.makeRequest<any[]>(`${this.baseUrl}/content/modules/${moduleId}/pages`)
    ]);
    
    return {
      module,
      pages,
      version: { id: `${moduleId}_v1` } // Simple versioning
    };
  }

  async getModuleProgress(moduleId: string): Promise<LearningProgress> {
    return this.makeRequest<LearningProgress>(
      `${this.baseUrl}/learner/modules/${moduleId}/progress`
    );
  }

  // Assessment functionality with enhanced error handling
  async getModuleAssessment(moduleId: string): Promise<Assessment | null> {
    try {
      return await this.makeRequest<Assessment>(
        `${this.baseUrl}/assessments/module/${moduleId}`
      );
    } catch (error) {
      // Return null if no assessment found
      return null;
    }
  }

  async checkAssessmentEligibility(assessmentId: string): Promise<AssessmentEligibility> {
    return this.makeRequest<AssessmentEligibility>(
      `${this.baseUrl}/attempts/assessments/${assessmentId}/eligibility`,
      {},
      'assessment'
    );
  }

  async startAssessmentAttempt(assessmentId: string): Promise<AssessmentSession> {
    return this.makeRequest<AssessmentSession>(
      `${this.baseUrl}/attempts/assessments/${assessmentId}/start`,
      { method: 'POST' },
      'assessment'
    );
  }

  async getAssessmentSession(attemptId: string): Promise<AssessmentSession> {
    return this.makeRequest<AssessmentSession>(
      `${this.baseUrl}/attempts/${attemptId}/session`,
      {},
      'assessment'
    );
  }

  async submitAnswer(attemptId: string, questionId: string, selectedOptions: string[]): Promise<void> {
    await this.makeRequest(
      `${this.baseUrl}/attempts/${attemptId}/answers`,
      {
        method: 'POST',
        body: JSON.stringify({
          question_id: questionId,
          selected_options: selectedOptions
        })
      },
      'assessment'
    );
  }

  async submitAssessment(attemptId: string): Promise<AttemptResult> {
    return this.makeRequest<AttemptResult>(
      `${this.baseUrl}/attempts/${attemptId}/submit`,
      { method: 'POST' },
      'assessment'
    );
  }

  // Progress and history
  async getLearnerDashboard(): Promise<LearnerDashboardData> {
    return this.makeRequest<LearnerDashboardData>(
      `${this.baseUrl}/learner/dashboard`
    );
  }

  async getAssessmentHistory(): Promise<AssessmentAttempt[]> {
    return this.makeRequest<AssessmentAttempt[]>(
      `${this.baseUrl}/learner/attempts/history`
    );
  }

  async getModuleAssessmentHistory(moduleId: string): Promise<AssessmentAttempt[]> {
    return this.makeRequest<AssessmentAttempt[]>(
      `${this.baseUrl}/learner/modules/${moduleId}/attempts`
    );
  }

  // Time tracking with enhanced resilience
  async recordPageTime(sessionId: string, pageEvents: any[]): Promise<void> {
    try {
      await this.makeRequest(
        `${this.baseUrl}/time-tracking/sessions/${sessionId}/page-events`,
        {
          method: 'POST',
          body: JSON.stringify(pageEvents)
        },
        'time-tracking'
      );
    } catch (error) {
      // Time tracking errors are logged but don't interrupt user experience
      console.warn('Failed to record page time:', error);
      
      // If offline, the error service will queue this automatically
      if (!errorService.isConnected()) {
        console.log('Page time data queued for when connection is restored');
      }
    }
  }

  async recordQuestionTime(attemptId: string, questionEvents: any[]): Promise<void> {
    try {
      await this.makeRequest(
        `${this.baseUrl}/time-tracking/attempts/${attemptId}/question-events`,
        {
          method: 'POST',
          body: JSON.stringify(questionEvents)
        },
        'time-tracking'
      );
    } catch (error) {
      // Time tracking errors are logged but don't interrupt user experience
      console.warn('Failed to record question time:', error);
      
      // If offline, the error service will queue this automatically
      if (!errorService.isConnected()) {
        console.log('Question time data queued for when connection is restored');
      }
    }
  }

  // Utility methods
  formatDuration(seconds: number): string {
    if (seconds < 60) {
      return `${seconds}s`;
    } else if (seconds < 3600) {
      const minutes = Math.floor(seconds / 60);
      const remainingSeconds = seconds % 60;
      return remainingSeconds > 0 ? `${minutes}m ${remainingSeconds}s` : `${minutes}m`;
    } else {
      const hours = Math.floor(seconds / 3600);
      const minutes = Math.floor((seconds % 3600) / 60);
      return minutes > 0 ? `${hours}h ${minutes}m` : `${hours}h`;
    }
  }

  calculateCompletionPercentage(progress: LearningProgress): number {
    return Math.round((progress.pages_completed / progress.total_pages) * 100);
  }

  getProgressStatus(progress: LearningProgress): 'not_started' | 'in_progress' | 'completed' {
    if (progress.pages_completed === 0) return 'not_started';
    if (progress.pages_completed === progress.total_pages) return 'completed';
    return 'in_progress';
  }

  getProgressColor(status: string): string {
    switch (status) {
      case 'completed':
        return 'text-green-600 bg-green-100';
      case 'in_progress':
        return 'text-blue-600 bg-blue-100';
      default:
        return 'text-gray-600 bg-gray-100';
    }
  }

  getScoreColor(score: number, passPercentage: number): string {
    if (score >= passPercentage) {
      return 'text-green-600';
    } else {
      return 'text-red-600';
    }
  }

  // Enhanced error handling methods
  isOnline(): boolean {
    return errorService.isConnected();
  }

  getQueuedOperationsCount(): number {
    return errorService.getQueuedRequestsCount();
  }

  async forceSync(): Promise<void> {
    return errorService.forceSync();
  }

  formatErrorMessage(error: any): string {
    return errorService.handleApiError(error);
  }

  // Graceful degradation helpers
  canPerformOperation(operationType: 'assessment' | 'time-tracking' | 'content'): boolean {
    // Critical operations require online connection
    if (operationType === 'assessment' && !this.isOnline()) {
      return false;
    }
    
    // Time tracking can work offline (will be queued)
    if (operationType === 'time-tracking') {
      return true;
    }
    
    // Content viewing might work with cached data
    return true;
  }

  getOfflineMessage(operationType: string): string {
    switch (operationType) {
      case 'assessment':
        return 'Assessments require an internet connection. Please connect and try again.';
      case 'time-tracking':
        return 'Your progress is being tracked offline and will sync when connection is restored.';
      default:
        return 'Some features may be limited while offline.';
    }
  }
}

// Singleton instance
const learnerService = new LearnerService();

export default learnerService;