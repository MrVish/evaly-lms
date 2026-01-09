import authService from './authService';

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
    user: {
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

class AdminService {
    private baseUrl = 'http://localhost:8000/api/v1/admin';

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

    async getDashboardStats(): Promise<AdminDashboardStats> {
        return this.request<AdminDashboardStats>('/dashboard/stats');
    }

    async getTeamMembers(teamId: string): Promise<TeamMembership[]> {
        return this.request<TeamMembership[]>(`/teams/${teamId}/members`);
    }

    async addTeamMember(teamId: string, membershipData: TeamMembershipCreate): Promise<TeamMembership> {
        return this.request<TeamMembership>(`/teams/${teamId}/members`, {
            method: 'POST',
            body: JSON.stringify(membershipData),
        });
    }

    async updateTeamMemberRole(teamId: string, membershipId: string, roleUpdate: TeamMembershipUpdate): Promise<TeamMembership> {
        return this.request<TeamMembership>(`/teams/${teamId}/members/${membershipId}`, {
            method: 'PUT',
            body: JSON.stringify(roleUpdate),
        });
    }

    async removeTeamMember(teamId: string, membershipId: string): Promise<void> {
        await this.request(`/teams/${teamId}/members/${membershipId}`, {
            method: 'DELETE',
        });
    }

    async inviteUser(invitation: UserInvitation): Promise<any> {
        return this.request('/users/invite', {
            method: 'POST',
            body: JSON.stringify(invitation),
        });
    }

    async getContentOverview(teamId?: string): Promise<ContentOverview[]> {
        const params = teamId ? `?team_id=${teamId}` : '';
        return this.request<ContentOverview[]>(`/content/overview${params}`);
    }

    async getSystemConfig(): Promise<SystemConfig> {
        return this.request<SystemConfig>('/system/config');
    }

    async updateSystemConfig(configUpdate: SystemConfigUpdate): Promise<SystemConfig> {
        return this.request<SystemConfig>('/system/config', {
            method: 'PUT',
            body: JSON.stringify(configUpdate),
        });
    }

    async getUsers(): Promise<any[]> {
        const token = authService.getToken();
        const response = await fetch('http://localhost:8000/api/v1/users', {
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`,
            },
        });

        if (!response.ok) {
            const error = await response.json().catch(() => ({ detail: 'Request failed' }));
            throw new Error(error.detail || 'Request failed');
        }

        return response.json();
    }

    async getModules(): Promise<any[]> {
        const token = authService.getToken();
        const response = await fetch('http://localhost:8000/api/v1/content/modules', {
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`,
            },
        });

        if (!response.ok) {
            const error = await response.json().catch(() => ({ detail: 'Request failed' }));
            throw new Error(error.detail || 'Request failed');
        }

        return response.json();
    }
}

export const adminService = new AdminService();