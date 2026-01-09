import authService from './authService';

export interface ModuleAssignment {
  id: string;
  module_id: string;
  user_id: string;
  assigned_by: string;
  assignment_type: 'mandatory' | 'optional' | 'recommended';
  status: 'assigned' | 'in_progress' | 'completed' | 'overdue';
  due_date?: string;
  assigned_at: string;
  started_at?: string;
  completed_at?: string;
  notes?: string;
}

export interface ModuleAssignmentCreate {
  module_id: string;
  user_id: string;
  assignment_type?: 'mandatory' | 'optional' | 'recommended';
  due_date?: string; // ISO string format
  notes?: string;
}

export interface BulkAssignmentCreate {
  module_id: string;
  user_ids: string[];
  assignment_type?: 'mandatory' | 'optional' | 'recommended';
  due_date?: string; // ISO string format
  notes?: string;
}

export interface BulkAssignmentResponse {
  bulk_assignment_id: string;
  total_users: number;
  successful: number;
  failed: number;
  successful_assignments: Array<{ user_id: string; assignment_id: string }>;
  failed_assignments: Array<{ user_id: string; error: string }>;
}

export interface EnrollmentGroup {
  id: string;
  team_id: string;
  name: string;
  description?: string;
  created_by: string;
  created_at: string;
}

export interface EnrollmentGroupCreate {
  team_id: string;
  name: string;
  description?: string;
}

export interface GroupMembershipCreate {
  user_ids: string[];
}

export class EnrollmentService {
  private baseUrl = 'http://localhost:8000/api/v1/enrollment';

  private async request<T>(endpoint: string, options: RequestInit = {}): Promise<T> {
    const token = authService.getToken();
    const response = await fetch(`${this.baseUrl}${endpoint}`, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`,
        ...options.headers,
      },
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Request failed' }));
      throw new Error(error.detail || 'Request failed');
    }

    return response.json();
  }

  // Assignment Management
  static async assignModuleToUser(assignmentData: ModuleAssignmentCreate): Promise<ModuleAssignment> {
    const service = new EnrollmentService();
    return service.request<ModuleAssignment>('/assignments', {
      method: 'POST',
      body: JSON.stringify(assignmentData),
    });
  }

  static async bulkAssignModule(assignmentData: BulkAssignmentCreate): Promise<BulkAssignmentResponse> {
    const service = new EnrollmentService();
    return service.request<BulkAssignmentResponse>('/assignments/bulk', {
      method: 'POST',
      body: JSON.stringify(assignmentData),
    });
  }

  static async getUserAssignments(
    userId: string, 
    statusFilter?: string
  ): Promise<ModuleAssignment[]> {
    const service = new EnrollmentService();
    const params = statusFilter ? `?status_filter=${statusFilter}` : '';
    return service.request<ModuleAssignment[]>(`/assignments/user/${userId}${params}`);
  }

  static async getModuleAssignments(
    moduleId: string, 
    statusFilter?: string
  ): Promise<ModuleAssignment[]> {
    const service = new EnrollmentService();
    const params = statusFilter ? `?status_filter=${statusFilter}` : '';
    return service.request<ModuleAssignment[]>(`/assignments/module/${moduleId}${params}`);
  }

  static async updateAssignmentStatus(
    assignmentId: string, 
    status: string
  ): Promise<ModuleAssignment> {
    const service = new EnrollmentService();
    console.log('🔄 Updating assignment status:', { assignmentId, status });
    
    try {
      const result = await service.request<ModuleAssignment>(`/assignments/${assignmentId}/status`, {
        method: 'PUT',
        body: JSON.stringify({ status }),
      });
      console.log('✅ Assignment status updated:', result);
      return result;
    } catch (error) {
      console.error('❌ Failed to update assignment status:', error);
      throw error;
    }
  }

  static async getMyAssignments(statusFilter?: string): Promise<ModuleAssignment[]> {
    const service = new EnrollmentService();
    const params = statusFilter ? `?status_filter=${statusFilter}` : '';
    console.log('🔗 Calling API:', `${service.baseUrl}/my-assignments${params}`);
    
    try {
      const result = await service.request<ModuleAssignment[]>(`/my-assignments${params}`);
      console.log('✅ API response:', result);
      return result;
    } catch (error) {
      console.error('❌ API error:', error);
      throw error;
    }
  }

  // Enrollment Groups
  static async createEnrollmentGroup(groupData: EnrollmentGroupCreate): Promise<EnrollmentGroup> {
    const service = new EnrollmentService();
    return service.request<EnrollmentGroup>('/groups', {
      method: 'POST',
      body: JSON.stringify(groupData),
    });
  }

  static async addUsersToGroup(
    groupId: string, 
    membershipData: GroupMembershipCreate
  ): Promise<any> {
    const service = new EnrollmentService();
    return service.request(`/groups/${groupId}/members`, {
      method: 'POST',
      body: JSON.stringify(membershipData),
    });
  }

  static async assignModuleToGroup(
    groupId: string, 
    assignmentData: ModuleAssignmentCreate
  ): Promise<any> {
    const service = new EnrollmentService();
    return service.request(`/groups/${groupId}/assign-module`, {
      method: 'POST',
      body: JSON.stringify(assignmentData),
    });
  }

  static async getOverdueAssignments(teamId?: string): Promise<ModuleAssignment[]> {
    const service = new EnrollmentService();
    const params = teamId ? `?team_id=${teamId}` : '';
    return service.request<ModuleAssignment[]>(`/assignments/overdue${params}`);
  }
}