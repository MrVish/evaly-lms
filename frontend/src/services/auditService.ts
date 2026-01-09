import authService from './authService';

export interface AuditLog {
  id: string;
  user_id?: string;
  team_id?: string;
  action: string;
  resource_type: string;
  resource_id?: string;
  details?: Record<string, any>;
  ip_address?: string;
  user_agent?: string;
  timestamp: string;
  user_name?: string;
  team_name?: string;
}

export interface ContentChangeLog {
  id: string;
  module_id: string;
  user_id: string;
  change_type: string;
  field_changes?: Record<string, any>;
  version_created?: string;
  timestamp: string;
  user_name?: string;
  module_title?: string;
}

export interface AuditLogFilter {
  user_id?: string;
  team_id?: string;
  action?: string;
  resource_type?: string;
  resource_id?: string;
  start_date?: string;
  end_date?: string;
  ip_address?: string;
}

export interface AuditLogListResponse {
  logs: AuditLog[];
  total: number;
  skip: number;
  limit: number;
}

export interface ContentChangeLogListResponse {
  logs: ContentChangeLog[];
  total: number;
  skip: number;
  limit: number;
}

export interface UserActivitySummary {
  user_id: string;
  period_days: number;
  total_actions: number;
  action_breakdown: Record<string, number>;
  first_activity?: string;
  last_activity?: string;
}

export interface TeamActivitySummary {
  team_id: string;
  period_days: number;
  total_actions: number;
  active_users: number;
  user_activity: Record<string, number>;
  action_breakdown: Record<string, number>;
}

export interface AuditLogSearchRequest {
  search_term: string;
  team_id?: string;
  skip?: number;
  limit?: number;
}

class AuditService {
  private baseUrl = '/api/v1/audit';

  private async request<T>(endpoint: string, options: RequestInit = {}): Promise<T> {
    const token = authService.getToken();
    const response = await fetch(`${this.baseUrl}${endpoint}`, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...(token && { Authorization: `Bearer ${token}` }),
        ...options.headers,
      },
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({ message: 'Request failed' }));
      throw new Error(error.message || `HTTP ${response.status}`);
    }

    return response.json();
  }

  async getAuditLogs(
    filters: AuditLogFilter = {},
    skip: number = 0,
    limit: number = 100
  ): Promise<AuditLogListResponse> {
    const params = new URLSearchParams({
      skip: skip.toString(),
      limit: limit.toString(),
    });

    // Add filters to params
    Object.entries(filters).forEach(([key, value]) => {
      if (value !== undefined && value !== null && value !== '') {
        params.append(key, value.toString());
      }
    });

    return this.request<AuditLogListResponse>(`/logs?${params}`);
  }

  async searchAuditLogs(searchRequest: AuditLogSearchRequest): Promise<AuditLogListResponse> {
    return this.request<AuditLogListResponse>('/logs/search', {
      method: 'POST',
      body: JSON.stringify(searchRequest),
    });
  }

  async getContentChangeLogs(
    filters: {
      module_id?: string;
      user_id?: string;
      change_type?: string;
      start_date?: string;
      end_date?: string;
    } = {},
    skip: number = 0,
    limit: number = 100
  ): Promise<ContentChangeLogListResponse> {
    const params = new URLSearchParams({
      skip: skip.toString(),
      limit: limit.toString(),
    });

    Object.entries(filters).forEach(([key, value]) => {
      if (value !== undefined && value !== null && value !== '') {
        params.append(key, value.toString());
      }
    });

    return this.request<ContentChangeLogListResponse>(`/content-changes?${params}`);
  }

  async getUserActivitySummary(userId: string, days: number = 30): Promise<UserActivitySummary> {
    return this.request<UserActivitySummary>(`/user-activity/${userId}?days=${days}`);
  }

  async getTeamActivitySummary(teamId: string, days: number = 30): Promise<TeamActivitySummary> {
    return this.request<TeamActivitySummary>(`/team-activity/${teamId}?days=${days}`);
  }

  // Helper methods for common audit actions
  getActionDisplayName(action: string): string {
    const actionNames: Record<string, string> = {
      login: 'Login',
      logout: 'Logout',
      login_failed: 'Login Failed',
      create_module: 'Create Module',
      update_module: 'Update Module',
      publish_module: 'Publish Module',
      archive_module: 'Archive Module',
      delete_module: 'Delete Module',
      create_assessment: 'Create Assessment',
      update_assessment: 'Update Assessment',
      publish_assessment: 'Publish Assessment',
      delete_assessment: 'Delete Assessment',
      create_question_bank: 'Create Question Bank',
      update_question_bank: 'Update Question Bank',
      delete_question_bank: 'Delete Question Bank',
      create_question: 'Create Question',
      update_question: 'Update Question',
      delete_question: 'Delete Question',
      start_module: 'Start Module',
      complete_module: 'Complete Module',
      start_assessment: 'Start Assessment',
      submit_assessment: 'Submit Assessment',
      complete_assessment: 'Complete Assessment',
      create_user: 'Create User',
      update_user: 'Update User',
      deactivate_user: 'Deactivate User',
      create_team: 'Create Team',
      update_team: 'Update Team',
      add_team_member: 'Add Team Member',
      remove_team_member: 'Remove Team Member',
      update_user_role: 'Update User Role',
      reset_attempt: 'Reset Attempt',
      system_backup: 'System Backup',
      system_maintenance: 'System Maintenance',
    };

    return actionNames[action] || action.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
  }

  getResourceTypeDisplayName(resourceType: string): string {
    const resourceNames: Record<string, string> = {
      user: 'User',
      team: 'Team',
      team_membership: 'Team Membership',
      learning_module: 'Learning Module',
      module_version: 'Module Version',
      module_page: 'Module Page',
      assessment: 'Assessment',
      question_bank: 'Question Bank',
      question: 'Question',
      assessment_attempt: 'Assessment Attempt',
      learning_session: 'Learning Session',
      system: 'System',
    };

    return resourceNames[resourceType] || resourceType.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
  }

  formatTimestamp(timestamp: string): string {
    return new Date(timestamp).toLocaleString();
  }

  getActionSeverity(action: string): 'low' | 'medium' | 'high' {
    const highSeverityActions = [
      'delete_module', 'delete_assessment', 'delete_question_bank', 'delete_question',
      'deactivate_user', 'remove_team_member', 'reset_attempt', 'login_failed'
    ];
    
    const mediumSeverityActions = [
      'create_user', 'update_user', 'create_team', 'update_team',
      'add_team_member', 'update_user_role', 'publish_module', 'publish_assessment'
    ];

    if (highSeverityActions.includes(action)) return 'high';
    if (mediumSeverityActions.includes(action)) return 'medium';
    return 'low';
  }
}

export const auditService = new AuditService();