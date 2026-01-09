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
  due_date?: string;
  notes?: string;
}

export interface BulkAssignmentCreate {
  module_id: string;
  user_ids: string[];
  assignment_type?: 'mandatory' | 'optional' | 'recommended';
  due_date?: string;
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

export interface AssignmentSummary {
  total_assignments: number;
  assigned: number;
  in_progress: number;
  completed: number;
  overdue: number;
  completion_rate: number;
}

export interface UserAssignmentSummary {
  user_id: string;
  user_name: string;
  user_email: string;
  assignments: AssignmentSummary;
  recent_assignments: ModuleAssignment[];
}