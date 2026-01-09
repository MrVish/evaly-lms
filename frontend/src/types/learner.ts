/**
 * Type definitions for learner portal
 * Requirements: 8.1, 8.2, 8.3, 8.4, 8.5
 */

export interface LearningModule {
  id: string;
  title: string;
  description?: string;
  status: 'draft' | 'published' | 'archived';
  published_version_id?: string;
  created_at: string;
  updated_at: string;
}

export interface ModulePage {
  id: string;
  module_id: string;
  title: string;
  content_json: Record<string, any>;
  order_index: number;
  updated_at: string;
}

export interface ModuleVersion {
  id: string;
  module_id: string;
  version_number: number;
  published_at: string;
  published_by: string;
  content_hash: string;
}

export interface ModuleWithPages {
  module: LearningModule;
  pages: ModulePage[];
  version?: ModuleVersion;
}

export interface LearningProgress {
  module_id: string;
  user_id: string;
  completion_percentage: number;
  pages_completed: number;
  total_pages: number;
  time_spent_seconds: number;
  last_accessed_at?: string;
  completed_at?: string;
  status: 'not_started' | 'in_progress' | 'completed';
}

// Progress tracking and completion types
export interface CompletionRule {
  id: string;
  module_id: string;
  rule_type: 'pages_viewed' | 'time_spent' | 'assessment_passed' | 'combined';
  rule_config: Record<string, any>;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface ModuleProgress {
  id: string;
  user_id: string;
  module_id: string;
  completion_percentage: number;
  pages_completed: number;
  total_pages: number;
  time_spent_seconds: number;
  assessment_score?: number;
  assessment_passed?: boolean;
  status: 'not_started' | 'in_progress' | 'completed';
  last_accessed_at?: string;
  completed_at?: string;
  created_at: string;
  updated_at: string;
}

export interface CompletionNotification {
  id: string;
  user_id: string;
  module_id: string;
  notification_type: string;
  title: string;
  message: string;
  is_read: boolean;
  created_at: string;
}

export interface ProgressAnalytics {
  total_modules: number;
  completed_modules: number;
  in_progress_modules: number;
  not_started_modules: number;
  completion_rate: number;
  total_time_spent: number;
  average_completion_time?: number;
}

export interface ProgressVisualizationData {
  daily_progress: Array<{ date: string; progress: number; time_spent: number }>;
  module_breakdown: Array<{ module_id: string; module_title: string; completion_percentage: number }>;
  time_distribution: Array<{ category: string; time_spent: number }>;
  completion_trends: Array<{ period: string; completions: number }>;
}

export interface Assessment {
  id: string;
  title: string;
  description?: string;
  module_id?: string;
  max_attempts: number;
  pass_percentage: number;
  time_limit_seconds?: number;
  status: string;
  created_at: string;
}

export interface AssessmentAttempt {
  id: string;
  assessment_id: string;
  user_id: string;
  attempt_number: number;
  status: 'in_progress' | 'submitted' | 'expired';
  started_at: string;
  submitted_at?: string;
  score_percentage?: number;
  passed?: boolean;
  total_time_seconds: number;
}

export interface AssessmentSession {
  attempt_id: string;
  assessment_id: string;
  assessment_title: string;
  max_attempts: number;
  attempt_number: number;
  time_limit_seconds?: number;
  pass_percentage: number;
  questions: SessionQuestion[];
  status: 'in_progress' | 'submitted' | 'expired';
  started_at: string;
  total_time_seconds: number;
}

export interface SessionQuestion {
  id: string;
  type: string;
  prompt: string;
  options: SessionQuestionOption[];
  answered: boolean;
  selected_options: string[];
}

export interface SessionQuestionOption {
  id: string;
  option_text: string;
  order_index: number;
}

export interface AssessmentEligibility {
  eligible: boolean;
  reason?: string;
  attempts_used: number;
  max_attempts: number;
  has_in_progress: boolean;
  in_progress_attempt_id?: string;
}

export interface AttemptResult {
  attempt_id: string;
  score_percentage: number;
  passed: boolean;
  total_questions: number;
  correct_answers: number;
  total_time_seconds: number;
  submitted_at: string;
}

export interface LearnerDashboardData {
  assigned_modules: Array<LearningModule & { progress: LearningProgress }>;
  recent_attempts: AssessmentAttempt[];
  overall_progress: {
    modules_completed: number;
    total_modules: number;
    total_time_spent: number;
    average_score: number;
  };
}