/**
 * Service for progress tracking and completion functionality
 * Requirements: 8.1, 8.2, 8.4, 8.5
 */

import {
  CompletionRule,
  ModuleProgress,
  CompletionNotification,
  ProgressAnalytics,
  ProgressVisualizationData
} from '../types/learner';

class ProgressService {
  private baseUrl = '/api/v1';

  private async makeRequest<T>(url: string, options: RequestInit = {}): Promise<T> {
    const token = localStorage.getItem('authToken');
    
    try {
      const response = await fetch(url, {
        ...options,
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`,
          ...options.headers
        }
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.message || `Request failed: ${response.statusText}`);
      }

      return response.json();
    } catch (error) {
      if (error instanceof TypeError && error.message.includes('fetch')) {
        throw new Error('Network error: Please check your internet connection and try again.');
      }
      throw error;
    }
  }

  // Completion Rules Management
  async createCompletionRule(moduleId: string, ruleData: {
    rule_type: string;
    rule_config: Record<string, any>;
    replace_existing?: boolean;
  }): Promise<CompletionRule> {
    return this.makeRequest<CompletionRule>(
      `${this.baseUrl}/progress/modules/${moduleId}/completion-rules`,
      {
        method: 'POST',
        body: JSON.stringify(ruleData)
      }
    );
  }

  async getModuleCompletionRules(moduleId: string): Promise<CompletionRule[]> {
    return this.makeRequest<CompletionRule[]>(
      `${this.baseUrl}/progress/modules/${moduleId}/completion-rules`
    );
  }

  async updateCompletionRule(ruleId: string, ruleData: {
    rule_config?: Record<string, any>;
    is_active?: boolean;
  }): Promise<CompletionRule> {
    return this.makeRequest<CompletionRule>(
      `${this.baseUrl}/progress/completion-rules/${ruleId}`,
      {
        method: 'PUT',
        body: JSON.stringify(ruleData)
      }
    );
  }

  // Progress Tracking
  async getUserModuleProgress(userId: string, moduleId: string): Promise<ModuleProgress> {
    return this.makeRequest<ModuleProgress>(
      `${this.baseUrl}/progress/users/${userId}/modules/${moduleId}/progress`
    );
  }

  async getUserAllProgress(userId: string): Promise<ModuleProgress[]> {
    return this.makeRequest<ModuleProgress[]>(
      `${this.baseUrl}/progress/users/${userId}/progress`
    );
  }

  async updateProgressPageView(userId: string, moduleId: string, pageId: string): Promise<void> {
    await this.makeRequest(
      `${this.baseUrl}/progress/users/${userId}/modules/${moduleId}/progress/page-view?page_id=${pageId}`,
      { method: 'POST' }
    );
  }

  async recalculateUserModuleProgress(userId: string, moduleId: string): Promise<ModuleProgress> {
    return this.makeRequest<ModuleProgress>(
      `${this.baseUrl}/progress/users/${userId}/modules/${moduleId}/progress/recalculate`,
      { method: 'POST' }
    );
  }

  // Notifications
  async getUserNotifications(userId: string, unreadOnly: boolean = false): Promise<CompletionNotification[]> {
    return this.makeRequest<CompletionNotification[]>(
      `${this.baseUrl}/progress/users/${userId}/notifications?unread_only=${unreadOnly}`
    );
  }

  async markNotificationRead(userId: string, notificationId: string): Promise<void> {
    await this.makeRequest(
      `${this.baseUrl}/progress/users/${userId}/notifications/${notificationId}/read`,
      { method: 'POST' }
    );
  }

  async markAllNotificationsRead(userId: string): Promise<void> {
    await this.makeRequest(
      `${this.baseUrl}/progress/users/${userId}/notifications/read-all`,
      { method: 'POST' }
    );
  }

  // Dashboard and Analytics
  async getLearnerProgressDashboard(userId: string): Promise<{
    user_id: string;
    overall_stats: ProgressAnalytics;
    module_progress: Array<{
      module_id: string;
      module_title: string;
      completion_percentage: number;
      status: string;
      pages_completed: number;
      total_pages: number;
      time_spent_seconds: number;
      last_accessed_at?: string;
      completed_at?: string;
    }>;
    recent_notifications: CompletionNotification[];
    visualization_data: ProgressVisualizationData;
  }> {
    return this.makeRequest(
      `${this.baseUrl}/progress/users/${userId}/dashboard`
    );
  }

  // Utility methods for progress visualization
  getProgressColor(status: string): string {
    switch (status) {
      case 'completed':
        return 'bg-green-500';
      case 'in_progress':
        return 'bg-blue-500';
      default:
        return 'bg-gray-300';
    }
  }

  getProgressTextColor(status: string): string {
    switch (status) {
      case 'completed':
        return 'text-green-600';
      case 'in_progress':
        return 'text-blue-600';
      default:
        return 'text-gray-600';
    }
  }

  getStatusIcon(status: string): string {
    switch (status) {
      case 'completed':
        return '✓';
      case 'in_progress':
        return '⏳';
      default:
        return '○';
    }
  }

  formatCompletionPercentage(percentage: number): string {
    return `${Math.round(percentage)}%`;
  }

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

  getCompletionRuleDescription(rule: CompletionRule): string {
    switch (rule.rule_type) {
      case 'pages_viewed':
        return `View ${rule.rule_config.percentage}% of pages`;
      case 'time_spent':
        return `Spend at least ${this.formatDuration(rule.rule_config.minimum_seconds)}`;
      case 'assessment_passed':
        return rule.rule_config.required ? 'Pass the assessment' : 'Assessment optional';
      case 'combined':
        return `Combined rule (${rule.rule_config.operator})`;
      default:
        return 'Custom completion rule';
    }
  }

  // Progress calculation helpers
  calculateOverallProgress(progressRecords: ModuleProgress[]): ProgressAnalytics {
    const total = progressRecords.length;
    const completed = progressRecords.filter(p => p.status === 'completed').length;
    const inProgress = progressRecords.filter(p => p.status === 'in_progress').length;
    const notStarted = total - completed - inProgress;
    const totalTime = progressRecords.reduce((sum, p) => sum + p.time_spent_seconds, 0);
    
    return {
      total_modules: total,
      completed_modules: completed,
      in_progress_modules: inProgress,
      not_started_modules: notStarted,
      completion_rate: total > 0 ? (completed / total) * 100 : 0,
      total_time_spent: totalTime,
      average_completion_time: completed > 0 ? Math.floor(totalTime / completed) : undefined
    };
  }

  // Notification helpers
  getNotificationIcon(type: string): string {
    if (type === 'module_completed') return '🎉';
    if (type.startsWith('milestone_')) return '🎯';
    return '📢';
  }

  getNotificationColor(type: string): string {
    if (type === 'module_completed') return 'text-green-600 bg-green-50';
    if (type.startsWith('milestone_')) return 'text-blue-600 bg-blue-50';
    return 'text-gray-600 bg-gray-50';
  }

  // Error handling
  formatErrorMessage(error: Error): string {
    if (error.message.includes('Network error')) {
      return 'Unable to connect to the server. Please check your internet connection.';
    }
    if (error.message.includes('401')) {
      return 'Your session has expired. Please log in again.';
    }
    if (error.message.includes('403')) {
      return 'You do not have permission to access this content.';
    }
    if (error.message.includes('404')) {
      return 'The requested content was not found.';
    }
    return error.message || 'An unexpected error occurred. Please try again.';
  }
}

// Singleton instance
const progressService = new ProgressService();

export default progressService;