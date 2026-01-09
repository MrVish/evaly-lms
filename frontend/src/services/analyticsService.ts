/**
 * Frontend service for comprehensive analytics
 * Requirements 6.1-6.5: Complete analytics and reporting system
 */

interface SessionAnalytics {
  summary: {
    total_sessions: number;
    completed_sessions: number;
    completion_rate: number;
    total_time_seconds: number;
    average_session_time: number;
  };
  page_analytics: Array<{
    page_version_id: string;
    total_time_seconds: number;
    view_count: number;
    average_time_seconds: number;
  }>;
}

interface QuestionAnalytics {
  question_analytics: Array<{
    question_id: string;
    total_time_seconds: number;
    attempt_count: number;
    average_time_seconds: number;
    min_time_seconds: number;
    max_time_seconds: number;
  }>;
}

interface UserTimeSummary {
  user_id: string;
  learning_summary: {
    total_sessions: number;
    completed_sessions: number;
    total_time_seconds: number;
  };
  assessment_summary: {
    total_attempts: number;
    completed_attempts: number;
    total_time_seconds: number;
  };
  overall_time_seconds: number;
}

interface CompletionMetrics {
  total_learners: number;
  completed_learners: number;
  completion_rate: number;
  in_progress_learners: number;
  not_started_learners: number;
}

interface PerformanceMetrics {
  total_attempts: number;
  passed_attempts: number;
  failed_attempts: number;
  pass_rate: number;
  average_score: number;
  score_distribution: Record<string, number>;
}

interface TimeMetrics {
  total_time_seconds: number;
  average_time_seconds: number;
  median_time_seconds: number;
  min_time_seconds: number;
  max_time_seconds: number;
}

interface ModuleAnalytics {
  module_id: string;
  module_title: string;
  completion_metrics: CompletionMetrics;
  time_metrics: TimeMetrics;
  page_analytics: Array<any>;
}

interface AssessmentAnalytics {
  assessment_id: string;
  assessment_title: string;
  performance_metrics: PerformanceMetrics;
  time_metrics: TimeMetrics;
  question_analytics: Array<any>;
}

interface QuestionEffectiveness {
  question_id: string;
  question_prompt: string;
  difficulty_index: number;
  discrimination_index: number;
  total_attempts: number;
  correct_attempts: number;
  average_time_seconds: number;
  is_effective: boolean;
}

interface TeamAnalytics {
  team_id: string;
  team_name: string;
  date_range: {
    start_date?: string;
    end_date?: string;
  };
  learner_count: number;
  module_analytics: ModuleAnalytics[];
  assessment_analytics: AssessmentAnalytics[];
  overall_completion_rate: number;
  overall_pass_rate: number;
  total_learning_time_seconds: number;
}

interface AnalyticsDashboardData {
  team_analytics?: TeamAnalytics;
  module_analytics: ModuleAnalytics[];
  assessment_analytics: AssessmentAnalytics[];
  question_effectiveness: QuestionEffectiveness[];
  filters_applied: AnalyticsFilters;
}

interface ReportConfig {
  report_type: 'completion_summary' | 'performance_summary' | 'time_analytics' | 'question_effectiveness' | 'comprehensive';
  filters: AnalyticsFilters;
  include_charts?: boolean;
  format?: string;
}

interface ReportResult {
  report_id: string;
  report_type: string;
  generated_at: string;
  data: any;
  download_url?: string;
}

interface AnalyticsFilters {
  userId?: string;
  moduleVersionId?: string;
  assessmentId?: string;
  questionId?: string;
  teamId?: string;
  startDate?: string;
  endDate?: string;
  moduleId?: string;
}

class AnalyticsService {
  private baseUrl = '/api/v1/analytics';
  private timeTrackingUrl = '/api/v1/time-tracking';

  private async makeRequest<T>(url: string, options: RequestInit = {}): Promise<T> {
    const token = localStorage.getItem('authToken');
    const response = await fetch(url, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`,
        ...options.headers
      }
    });

    if (!response.ok) {
      throw new Error(`Request failed: ${response.statusText}`);
    }

    return response.json();
  }

  private buildQueryString(filters: AnalyticsFilters): string {
    const params = new URLSearchParams();
    
    Object.entries(filters).forEach(([key, value]) => {
      if (value !== undefined && value !== null) {
        params.append(key, value.toString());
      }
    });

    return params.toString();
  }

  /**
   * Get comprehensive analytics dashboard data
   * Requirement 6.5: Implement analytics dashboard with filtering and visualization
   */
  async getDashboardData(filters: AnalyticsFilters = {}): Promise<AnalyticsDashboardData> {
    const queryString = this.buildQueryString(filters);
    const url = `${this.baseUrl}/dashboard${queryString ? `?${queryString}` : ''}`;
    return this.makeRequest<AnalyticsDashboardData>(url);
  }

  /**
   * Get team analytics
   * Requirement 6.1: Display completion rates by module and team within specified time windows
   */
  async getTeamAnalytics(teamId: string, startDate?: string, endDate?: string): Promise<TeamAnalytics> {
    const params = new URLSearchParams();
    if (startDate) params.append('start_date', startDate);
    if (endDate) params.append('end_date', endDate);
    
    const url = `${this.baseUrl}/teams/${teamId}${params.toString() ? `?${params.toString()}` : ''}`;
    return this.makeRequest<TeamAnalytics>(url);
  }

  /**
   * Get module analytics
   * Requirement 6.1: Display completion rates by module
   */
  async getModuleAnalytics(moduleId: string, filters: AnalyticsFilters = {}): Promise<ModuleAnalytics> {
    const queryString = this.buildQueryString(filters);
    const url = `${this.baseUrl}/modules/${moduleId}${queryString ? `?${queryString}` : ''}`;
    return this.makeRequest<ModuleAnalytics>(url);
  }

  /**
   * Get assessment analytics
   * Requirement 6.2: Show average scores, pass rates, and score distributions for assessments
   */
  async getAssessmentAnalytics(assessmentId: string, filters: AnalyticsFilters = {}): Promise<AssessmentAnalytics> {
    const queryString = this.buildQueryString(filters);
    const url = `${this.baseUrl}/assessments/${assessmentId}${queryString ? `?${queryString}` : ''}`;
    return this.makeRequest<AssessmentAnalytics>(url);
  }

  /**
   * Get question effectiveness analysis
   * Requirement 6.4: Show difficulty index and most-missed questions
   */
  async getQuestionEffectiveness(filters: AnalyticsFilters = {}): Promise<QuestionEffectiveness[]> {
    const queryString = this.buildQueryString(filters);
    const url = `${this.baseUrl}/questions/effectiveness${queryString ? `?${queryString}` : ''}`;
    return this.makeRequest<QuestionEffectiveness[]>(url);
  }

  /**
   * Generate analytics report
   */
  async generateReport(config: ReportConfig): Promise<ReportResult> {
    return this.makeRequest<ReportResult>(`${this.baseUrl}/reports/generate`, {
      method: 'POST',
      body: JSON.stringify(config)
    });
  }

  /**
   * Export analytics data in specified format
   */
  async exportData(request: any): Promise<any> {
    return this.makeRequest<any>(`${this.baseUrl}/export`, {
      method: 'POST',
      body: JSON.stringify(request)
    });
  }

  /**
   * Get visualization data for charts
   */
  async getVisualizationData(filters: AnalyticsFilters, chartType: string): Promise<any> {
    const queryString = this.buildQueryString(filters);
    const params = new URLSearchParams(queryString);
    params.append('chart_type', chartType);
    
    const url = `${this.baseUrl}/visualization-data?${params.toString()}`;
    return this.makeRequest<any>(url);
  }

  /**
   * Schedule a recurring report
   */
  async scheduleReport(config: any): Promise<any> {
    return this.makeRequest<any>(`${this.baseUrl}/reports/schedule`, {
      method: 'POST',
      body: JSON.stringify(config)
    });
  }

  /**
   * Get summary statistics for dashboard
   */
  async getSummaryStatistics(filters: AnalyticsFilters = {}): Promise<any> {
    const queryString = this.buildQueryString(filters);
    const url = `${this.baseUrl}/summary-stats${queryString ? `?${queryString}` : ''}`;
    return this.makeRequest<any>(url);
  }

  /**
   * Get time metrics summary
   * Requirement 6.3: Display time metrics including average time per module, page, and question
   */
  async getTimeMetricsSummary(filters: AnalyticsFilters = {}): Promise<any> {
    const queryString = this.buildQueryString(filters);
    const url = `${this.baseUrl}/time-metrics/summary${queryString ? `?${queryString}` : ''}`;
    return this.makeRequest<any>(url);
  }

  // Legacy time tracking methods (keeping for backward compatibility)
  
  /**
   * Get session analytics with optional filters
   */
  async getSessionAnalytics(filters: AnalyticsFilters = {}): Promise<SessionAnalytics> {
    const queryString = this.buildQueryString(filters);
    const url = `${this.timeTrackingUrl}/analytics/sessions${queryString ? `?${queryString}` : ''}`;
    return this.makeRequest<SessionAnalytics>(url);
  }

  /**
   * Get question analytics with optional filters
   */
  async getQuestionAnalytics(filters: AnalyticsFilters = {}): Promise<QuestionAnalytics> {
    const queryString = this.buildQueryString(filters);
    const url = `${this.timeTrackingUrl}/analytics/questions${queryString ? `?${queryString}` : ''}`;
    return this.makeRequest<QuestionAnalytics>(url);
  }

  /**
   * Get time summary for a specific user
   */
  async getUserTimeSummary(userId: string): Promise<UserTimeSummary> {
    return this.makeRequest<UserTimeSummary>(`${this.timeTrackingUrl}/users/${userId}/summary`);
  }

  /**
   * Get time summary for the current user
   */
  async getMyTimeSummary(): Promise<UserTimeSummary> {
    return this.makeRequest<UserTimeSummary>(`${this.timeTrackingUrl}/users/me/summary`);
  }

  /**
   * Format time duration in seconds to human-readable format
   */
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

  /**
   * Calculate engagement metrics from analytics data
   */
  calculateEngagementMetrics(analytics: SessionAnalytics) {
    const { summary } = analytics;
    
    return {
      completionRate: summary.completion_rate * 100,
      averageSessionDuration: this.formatDuration(summary.average_session_time),
      totalLearningTime: this.formatDuration(summary.total_time_seconds),
      engagementScore: this.calculateEngagementScore(analytics)
    };
  }

  /**
   * Calculate a simple engagement score based on completion rate and time spent
   */
  private calculateEngagementScore(analytics: SessionAnalytics): number {
    const { summary } = analytics;
    
    // Simple scoring algorithm (can be enhanced)
    const completionWeight = 0.6;
    const timeWeight = 0.4;
    
    const completionScore = summary.completion_rate * 100;
    const timeScore = Math.min(summary.average_session_time / 1800, 1) * 100; // Cap at 30 minutes
    
    return Math.round(completionScore * completionWeight + timeScore * timeWeight);
  }

  /**
   * Get page performance insights
   */
  getPageInsights(analytics: SessionAnalytics) {
    const { page_analytics } = analytics;
    
    if (page_analytics.length === 0) {
      return {
        mostEngaging: null,
        leastEngaging: null,
        averageTimePerPage: 0
      };
    }

    const sortedByTime = [...page_analytics].sort((a, b) => b.average_time_seconds - a.average_time_seconds);
    const totalTime = page_analytics.reduce((sum, page) => sum + page.total_time_seconds, 0);
    
    return {
      mostEngaging: sortedByTime[0],
      leastEngaging: sortedByTime[sortedByTime.length - 1],
      averageTimePerPage: totalTime / page_analytics.length,
      totalPages: page_analytics.length
    };
  }

  /**
   * Get question difficulty insights
   */
  getQuestionInsights(analytics: QuestionAnalytics) {
    const { question_analytics } = analytics;
    
    if (question_analytics.length === 0) {
      return {
        mostDifficult: null,
        easiest: null,
        averageTimePerQuestion: 0
      };
    }

    const sortedByTime = [...question_analytics].sort((a, b) => b.average_time_seconds - a.average_time_seconds);
    const totalTime = question_analytics.reduce((sum, q) => sum + q.total_time_seconds, 0);
    const totalAttempts = question_analytics.reduce((sum, q) => sum + q.attempt_count, 0);
    
    return {
      mostDifficult: sortedByTime[0],
      easiest: sortedByTime[sortedByTime.length - 1],
      averageTimePerQuestion: totalAttempts > 0 ? totalTime / totalAttempts : 0,
      totalQuestions: question_analytics.length
    };
  }
}

// Singleton instance
const analyticsService = new AnalyticsService();

export default analyticsService;
export type { 
  SessionAnalytics, QuestionAnalytics, UserTimeSummary, AnalyticsFilters,
  CompletionMetrics, PerformanceMetrics, TimeMetrics, ModuleAnalytics,
  AssessmentAnalytics, QuestionEffectiveness, TeamAnalytics, 
  AnalyticsDashboardData, ReportConfig, ReportResult
};