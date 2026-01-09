/**
 * Type definitions for authoring studio
 * Requirements: 1.1, 1.2, 1.3, 2.1, 2.4, 2.5
 */

export interface ModuleCreate {
  title: string;
  description?: string;
}

export interface ModuleUpdate {
  title: string;
  description?: string;
}

export interface PageCreate {
  title: string;
  content_json: Record<string, any>;
  order_index: number;
}

export interface PageUpdate {
  title: string;
  content_json: Record<string, any>;
  order_index: number;
}

export interface QuestionBankCreate {
  name: string;
  description?: string;
}

export interface QuestionBankUpdate {
  name: string;
  description?: string;
}

export interface QuestionBank {
  id: string;
  team_id: string;
  name: string;
  description?: string;
  created_at: string;
}

export interface QuestionBankWithQuestions extends QuestionBank {
  questions: Question[];
}

export interface QuestionOptionCreate {
  option_text: string;
  is_correct: boolean;
  order_index: number;
}

export interface QuestionOption {
  id: string;
  question_id: string;
  option_text: string;
  is_correct: boolean;
  order_index: number;
}

export interface QuestionCreate {
  type: 'mcq_single' | 'mcq_multiple' | 'true_false';
  prompt: string;
  explanation?: string;
  difficulty_tag?: string;
  options: QuestionOptionCreate[];
}

export interface QuestionUpdate extends QuestionCreate {}

export interface Question {
  id: string;
  bank_id: string;
  type: 'mcq_single' | 'mcq_multiple' | 'true_false';
  prompt: string;
  explanation?: string;
  difficulty_tag?: string;
  created_at: string;
  options: QuestionOption[];
}

export interface AssessmentCreate {
  title: string;
  description?: string;
  module_id?: string;
  max_attempts: number;
  pass_percentage: number;
  time_limit_seconds?: number;
  randomization_config: Record<string, any>;
}

export interface AssessmentUpdate extends AssessmentCreate {}

export interface Assessment {
  id: string;
  team_id: string;
  module_id?: string;
  title: string;
  description?: string;
  max_attempts: number;
  pass_percentage: number;
  time_limit_seconds?: number;
  randomization_config: Record<string, any>;
  status: string;
  created_at: string;
}

export interface AssessmentWithQuestionBanks extends Assessment {
  question_banks: QuestionBank[];
}

export interface AssessmentQuestionBankAdd {
  question_bank_id: string;
  questions_to_select: number;
}

export interface AssessmentQuestionBankConfig {
  question_bank_id: string;
  questions_to_select: number;
  bank_name: string;
}

export interface PublishResponse {
  version?: {
    id: string;
    module_id: string;
    version_number: number;
    published_at: string;
    published_by: string;
    content_hash: string;
  };
  message: string;
}

export interface AssessmentPublishResponse {
  success: boolean;
  message: string;
  assessment: Assessment;
}

export interface ModulePreview {
  module: {
    id: string;
    title: string;
    description?: string;
    status: string;
    created_at: string;
    updated_at: string;
  };
  pages: Array<{
    id: string;
    module_id: string;
    title: string;
    content_json: Record<string, any>;
    order_index: number;
    updated_at: string;
  }>;
  is_preview: boolean;
}