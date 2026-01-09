/**
 * Service for authoring studio functionality
 * Requirements: 1.1, 1.2, 1.3, 2.1, 2.4, 2.5
 */

import {
  ModuleCreate,
  ModuleUpdate,
  PageCreate,
  PageUpdate,
  QuestionBankCreate,
  QuestionBankUpdate,
  QuestionBank,
  QuestionBankWithQuestions,
  QuestionCreate,
  QuestionUpdate,
  Question,
  AssessmentCreate,
  AssessmentUpdate,
  Assessment,
  AssessmentWithQuestionBanks,
  AssessmentQuestionBankAdd,
  PublishResponse,
  AssessmentPublishResponse,
  ModulePreview
} from '../types/authoring';
import { LearningModule, ModulePage } from '../types/learner';

class AuthoringService {
  private baseUrl = '/api/v1';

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
      const errorData = await response.json().catch(() => ({}));
      throw new Error(errorData.message || `Request failed: ${response.statusText}`);
    }

    return response.json();
  }

  // Module Management
  async createModule(moduleData: ModuleCreate): Promise<LearningModule> {
    return this.makeRequest<LearningModule>(
      `${this.baseUrl}/content/modules`,
      {
        method: 'POST',
        body: JSON.stringify(moduleData)
      }
    );
  }

  async updateModule(moduleId: string, moduleData: ModuleUpdate): Promise<LearningModule> {
    return this.makeRequest<LearningModule>(
      `${this.baseUrl}/content/modules/${moduleId}`,
      {
        method: 'PUT',
        body: JSON.stringify(moduleData)
      }
    );
  }

  async getModule(moduleId: string): Promise<LearningModule> {
    return this.makeRequest<LearningModule>(
      `${this.baseUrl}/content/modules/${moduleId}`
    );
  }

  async getTeamModules(): Promise<LearningModule[]> {
    return this.makeRequest<LearningModule[]>(
      `${this.baseUrl}/content/modules`
    );
  }

  async deleteModule(moduleId: string): Promise<void> {
    await this.makeRequest(
      `${this.baseUrl}/content/modules/${moduleId}`,
      { method: 'DELETE' }
    );
  }

  // Page Management
  async createPage(moduleId: string, pageData: PageCreate): Promise<ModulePage> {
    return this.makeRequest<ModulePage>(
      `${this.baseUrl}/content/modules/${moduleId}/pages`,
      {
        method: 'POST',
        body: JSON.stringify(pageData)
      }
    );
  }

  async updatePage(pageId: string, pageData: PageUpdate): Promise<ModulePage> {
    return this.makeRequest<ModulePage>(
      `${this.baseUrl}/content/pages/${pageId}`,
      {
        method: 'PUT',
        body: JSON.stringify(pageData)
      }
    );
  }

  async getModulePages(moduleId: string): Promise<ModulePage[]> {
    return this.makeRequest<ModulePage[]>(
      `${this.baseUrl}/content/modules/${moduleId}/pages`
    );
  }

  async deletePage(pageId: string): Promise<void> {
    await this.makeRequest(
      `${this.baseUrl}/content/pages/${pageId}`,
      { method: 'DELETE' }
    );
  }

  // Module Publishing and Preview
  async publishModule(moduleId: string): Promise<PublishResponse> {
    return this.makeRequest<PublishResponse>(
      `${this.baseUrl}/content/modules/${moduleId}/publish`,
      { method: 'POST' }
    );
  }

  async previewModule(moduleId: string): Promise<ModulePreview> {
    return this.makeRequest<ModulePreview>(
      `${this.baseUrl}/content/modules/${moduleId}/preview`
    );
  }

  // Question Bank Management
  async createQuestionBank(bankData: QuestionBankCreate): Promise<QuestionBank> {
    return this.makeRequest<QuestionBank>(
      `${this.baseUrl}/assessments/question-banks`,
      {
        method: 'POST',
        body: JSON.stringify(bankData)
      }
    );
  }

  async updateQuestionBank(bankId: string, bankData: QuestionBankUpdate): Promise<QuestionBank> {
    return this.makeRequest<QuestionBank>(
      `${this.baseUrl}/assessments/question-banks/${bankId}`,
      {
        method: 'PUT',
        body: JSON.stringify(bankData)
      }
    );
  }

  async getQuestionBanks(): Promise<QuestionBank[]> {
    return this.makeRequest<QuestionBank[]>(
      `${this.baseUrl}/assessments/question-banks`
    );
  }

  async getQuestionBank(bankId: string): Promise<QuestionBankWithQuestions> {
    return this.makeRequest<QuestionBankWithQuestions>(
      `${this.baseUrl}/assessments/question-banks/${bankId}`
    );
  }

  async deleteQuestionBank(bankId: string): Promise<void> {
    await this.makeRequest(
      `${this.baseUrl}/assessments/question-banks/${bankId}`,
      { method: 'DELETE' }
    );
  }

  // Question Management
  async createQuestion(bankId: string, questionData: QuestionCreate): Promise<Question> {
    return this.makeRequest<Question>(
      `${this.baseUrl}/assessments/question-banks/${bankId}/questions`,
      {
        method: 'POST',
        body: JSON.stringify(questionData)
      }
    );
  }

  async updateQuestion(questionId: string, questionData: QuestionUpdate): Promise<Question> {
    return this.makeRequest<Question>(
      `${this.baseUrl}/assessments/questions/${questionId}`,
      {
        method: 'PUT',
        body: JSON.stringify(questionData)
      }
    );
  }

  async getQuestion(questionId: string): Promise<Question> {
    return this.makeRequest<Question>(
      `${this.baseUrl}/assessments/questions/${questionId}`
    );
  }

  async getBankQuestions(bankId: string): Promise<Question[]> {
    return this.makeRequest<Question[]>(
      `${this.baseUrl}/assessments/question-banks/${bankId}/questions`
    );
  }

  async deleteQuestion(questionId: string): Promise<void> {
    await this.makeRequest(
      `${this.baseUrl}/assessments/questions/${questionId}`,
      { method: 'DELETE' }
    );
  }

  // Assessment Management
  async createAssessment(assessmentData: AssessmentCreate): Promise<Assessment> {
    return this.makeRequest<Assessment>(
      `${this.baseUrl}/assessments/`,
      {
        method: 'POST',
        body: JSON.stringify(assessmentData)
      }
    );
  }

  async updateAssessment(assessmentId: string, assessmentData: AssessmentUpdate): Promise<Assessment> {
    return this.makeRequest<Assessment>(
      `${this.baseUrl}/assessments/${assessmentId}`,
      {
        method: 'PUT',
        body: JSON.stringify(assessmentData)
      }
    );
  }

  async getAssessments(): Promise<Assessment[]> {
    return this.makeRequest<Assessment[]>(
      `${this.baseUrl}/assessments/`
    );
  }

  async getAssessment(assessmentId: string): Promise<AssessmentWithQuestionBanks> {
    return this.makeRequest<AssessmentWithQuestionBanks>(
      `${this.baseUrl}/assessments/${assessmentId}`
    );
  }

  async deleteAssessment(assessmentId: string): Promise<void> {
    await this.makeRequest(
      `${this.baseUrl}/assessments/${assessmentId}`,
      { method: 'DELETE' }
    );
  }

  async publishAssessment(assessmentId: string): Promise<AssessmentPublishResponse> {
    return this.makeRequest<AssessmentPublishResponse>(
      `${this.baseUrl}/assessments/${assessmentId}/publish`,
      { method: 'POST' }
    );
  }

  // Assessment Question Bank Configuration
  async addQuestionBankToAssessment(
    assessmentId: string, 
    config: AssessmentQuestionBankAdd
  ): Promise<{ success: boolean; message: string }> {
    return this.makeRequest<{ success: boolean; message: string }>(
      `${this.baseUrl}/assessments/${assessmentId}/question-banks`,
      {
        method: 'POST',
        body: JSON.stringify(config)
      }
    );
  }

  async removeQuestionBankFromAssessment(assessmentId: string, bankId: string): Promise<void> {
    await this.makeRequest(
      `${this.baseUrl}/assessments/${assessmentId}/question-banks/${bankId}`,
      { method: 'DELETE' }
    );
  }

  // Utility methods
  getQuestionTypeLabel(type: string): string {
    switch (type) {
      case 'mcq_single':
        return 'Single Choice';
      case 'mcq_multiple':
        return 'Multiple Choice';
      case 'true_false':
        return 'True/False';
      default:
        return type;
    }
  }

  getStatusColor(status: string): string {
    switch (status) {
      case 'published':
        return 'text-green-600 bg-green-100';
      case 'draft':
        return 'text-yellow-600 bg-yellow-100';
      case 'archived':
        return 'text-gray-600 bg-gray-100';
      default:
        return 'text-gray-600 bg-gray-100';
    }
  }

  validateQuestionOptions(type: string, options: { is_correct: boolean }[]): string | null {
    const correctCount = options.filter(opt => opt.is_correct).length;

    switch (type) {
      case 'mcq_single':
        if (correctCount !== 1) {
          return 'Single choice questions must have exactly one correct answer';
        }
        break;
      case 'mcq_multiple':
        if (correctCount < 1) {
          return 'Multiple choice questions must have at least one correct answer';
        }
        break;
      case 'true_false':
        if (options.length !== 2 || correctCount !== 1) {
          return 'True/False questions must have exactly two options with one correct answer';
        }
        break;
    }

    return null;
  }
}

// Singleton instance
const authoringService = new AuthoringService();

export default authoringService;