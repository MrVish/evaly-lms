export interface AdminDashboardStats {
    total_users: number;
    active_users: number;
    total_teams: number;
    total_modules: number;
    published_modules: number;
    total_assessments: number;
    recent_activity_count: number;
}

export interface TeamMembership {
    id: string;
    team_id: string;
    user_id: string;
    role: 'platform_admin' | 'team_admin' | 'content_author' | 'learner' | 'manager';
    created_at: string;
    user?: {
        id: string;
        email: string;
        name: string;
        status: string;
    };
}

export interface TeamMembershipCreate {
    user_id: string;
    role: 'platform_admin' | 'team_admin' | 'content_author' | 'learner' | 'manager';
}

export interface TeamMembershipUpdate {
    role: 'platform_admin' | 'team_admin' | 'content_author' | 'learner' | 'manager';
}

export interface UserInvitation {
    email: string;
    name: string;
    team_id: string;
    role: 'platform_admin' | 'team_admin' | 'content_author' | 'learner' | 'manager';
}

export interface ContentOverview {
    module_id: string;
    module_title: string;
    team_name: string;
    status: string;
    published_version?: number;
    last_updated: string;
    created_by_name: string;
    total_pages: number;
    has_assessment: boolean;
}

export interface SystemConfig {
    max_file_upload_size: number;
    session_timeout_minutes: number;
    max_assessment_attempts: number;
    default_pass_percentage: number;
    enable_audit_logging: boolean;
    enable_time_tracking: boolean;
    maintenance_mode: boolean;
}

export interface SystemConfigUpdate {
    max_file_upload_size?: number;
    session_timeout_minutes?: number;
    max_assessment_attempts?: number;
    default_pass_percentage?: number;
    enable_audit_logging?: boolean;
    enable_time_tracking?: boolean;
    maintenance_mode?: boolean;
}