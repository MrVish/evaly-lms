/**
 * Authentication service for handling login/logout and token management
 */

interface LoginResponse {
  access_token: string;
  token_type: string;
  user_id: string;
  email: string;
  name: string;
  team_memberships?: Array<{
    team_id: string;
    role: string;
  }>;
}

interface User {
  id: string;
  email: string;
  name: string;
  team_memberships?: Array<{
    team_id: string;
    role: string;
  }>;
}

class AuthService {
  private baseUrl = '/api/v1';

  async login(email: string, password: string): Promise<LoginResponse> {
    const response = await fetch(`${this.baseUrl}/auth/login`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ email, password }),
    });

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      throw new Error(errorData.detail || 'Login failed');
    }

    const loginResponse = await response.json();
    
    // Store token and user info
    localStorage.setItem('authToken', loginResponse.access_token);
    localStorage.setItem('user', JSON.stringify({
      id: loginResponse.user_id,
      email: loginResponse.email,
      name: loginResponse.name,
      team_memberships: loginResponse.team_memberships || [],
    }));

    return loginResponse;
  }

  logout(): void {
    localStorage.removeItem('authToken');
    localStorage.removeItem('user');
  }

  getToken(): string | null {
    return localStorage.getItem('authToken');
  }

  getUser(): User | null {
    const userStr = localStorage.getItem('user');
    if (!userStr) return null;
    
    try {
      return JSON.parse(userStr);
    } catch {
      return null;
    }
  }

  isAuthenticated(): boolean {
    return !!this.getToken();
  }

  async getCurrentUser(): Promise<User> {
    const token = this.getToken();
    if (!token) {
      throw new Error('No authentication token');
    }

    const response = await fetch(`${this.baseUrl}/auth/me`, {
      headers: {
        'Authorization': `Bearer ${token}`,
      },
    });

    if (!response.ok) {
      if (response.status === 401) {
        this.logout();
        throw new Error('Session expired');
      }
      throw new Error('Failed to get user info');
    }

    return response.json();
  }
}

const authService = new AuthService();
export default authService;