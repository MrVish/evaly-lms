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

export type AuditActionSeverity = 'low' | 'medium' | 'high';