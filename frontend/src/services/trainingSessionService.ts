/**
 * Training Session Service
 * Handles learning sessions, progress tracking, and time logging
 */

import authService from './authService';

export interface LearningSession {
  id: string;
  user_id: string;
  module_version_id: string;
  status: 'in_progress' | 'completed';
  started_at: string;
  completed_at?: string;
  total_time_seconds: number;
}

export interface PageTimeEvent {
  id: string;
  learning_session_id: string;
  page_version_id: string;
  enter_at: string;
  exit_at: string;
  active_time_seconds: number;
  client_event_id: string;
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
}

export interface SessionStartRequest {
  module_id: string;
  assignment_id?: string;
}

export interface PageViewRequest {
  session_id: string;
  page_id: string;
  enter_at: string;
  exit_at: string;
  active_time_seconds: number;
  client_event_id: string;
}

export interface SessionHeartbeat {
  session_id: string;
  timestamp: string;
  active_time_seconds: number;
}

class TrainingSessionService {
  private baseUrl = '/api/v1';
  private currentSession: LearningSession | null = null;
  private sessionTimer: number | null = null;
  private pageStartTime: Date | null = null;
  private totalActiveTime = 0;
  private isPageActive = true;

  constructor() {
    // Listen for page visibility changes
    document.addEventListener('visibilitychange', this.handleVisibilityChange.bind(this));
    
    // Listen for beforeunload to save session data
    window.addEventListener('beforeunload', this.handleBeforeUnload.bind(this));
    
    // Listen for focus/blur events
    window.addEventListener('focus', this.handleFocus.bind(this));
    window.addEventListener('blur', this.handleBlur.bind(this));
  }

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

  /**
   * Start a new learning session
   */
  async startSession(moduleId: string, assignmentId?: string): Promise<LearningSession> {
    console.log('🚀 Starting learning session for module:', moduleId);
    
    try {
      const session = await this.request<LearningSession>('/learner/sessions/start', {
        method: 'POST',
        body: JSON.stringify({
          module_id: moduleId,
          assignment_id: assignmentId
        })
      });

      this.currentSession = session;
      this.startSessionTimer();
      
      console.log('✅ Learning session started:', session);
      return session;
    } catch (error) {
      console.error('❌ Failed to start learning session:', error);
      throw error;
    }
  }

  /**
   * Get current session or create a new one
   */
  async getCurrentSession(moduleId: string): Promise<LearningSession | null> {
    if (this.currentSession) {
      return this.currentSession;
    }

    try {
      const session = await this.request<LearningSession>(`/learner/sessions/current/${moduleId}`);
      this.currentSession = session;
      this.startSessionTimer();
      return session;
    } catch (error) {
      console.log('No current session found, will need to start new one');
      return null;
    }
  }

  /**
   * End the current learning session
   */
  async endSession(): Promise<void> {
    if (!this.currentSession) {
      return;
    }

    console.log('🏁 Ending learning session:', this.currentSession.id);

    try {
      await this.request(`/learner/sessions/${this.currentSession.id}/end`, {
        method: 'POST',
        body: JSON.stringify({
          total_time_seconds: this.totalActiveTime
        })
      });

      this.stopSessionTimer();
      this.currentSession = null;
      
      console.log('✅ Learning session ended');
    } catch (error) {
      console.error('❌ Failed to end learning session:', error);
    }
  }

  /**
   * Log page view time
   */
  async logPageView(pageId: string, enterTime: Date, exitTime: Date): Promise<void> {
    if (!this.currentSession) {
      console.warn('No active session to log page view');
      return;
    }

    const activeTimeSeconds = Math.floor((exitTime.getTime() - enterTime.getTime()) / 1000);
    const clientEventId = `${this.currentSession.id}-${pageId}-${enterTime.getTime()}`;

    console.log('📄 Logging page view:', {
      pageId,
      activeTimeSeconds,
      clientEventId
    });

    try {
      await this.request('/learner/sessions/page-view', {
        method: 'POST',
        body: JSON.stringify({
          session_id: this.currentSession.id,
          page_id: pageId,
          enter_at: enterTime.toISOString(),
          exit_at: exitTime.toISOString(),
          active_time_seconds: activeTimeSeconds,
          client_event_id: clientEventId
        })
      });

      console.log('✅ Page view logged');
    } catch (error) {
      console.error('❌ Failed to log page view:', error);
    }
  }

  /**
   * Send heartbeat to keep session alive
   */
  async sendHeartbeat(): Promise<void> {
    if (!this.currentSession) {
      return;
    }

    try {
      await this.request('/learner/sessions/heartbeat', {
        method: 'POST',
        body: JSON.stringify({
          session_id: this.currentSession.id,
          timestamp: new Date().toISOString(),
          active_time_seconds: this.totalActiveTime
        })
      });

      console.log('💓 Heartbeat sent');
    } catch (error) {
      console.error('❌ Failed to send heartbeat:', error);
    }
  }

  /**
   * Get module progress
   */
  async getModuleProgress(moduleId: string): Promise<ModuleProgress> {
    return this.request<ModuleProgress>(`/learner/modules/${moduleId}/progress`);
  }

  /**
   * Update module progress
   */
  async updateProgress(moduleId: string, progressData: Partial<ModuleProgress>): Promise<ModuleProgress> {
    return this.request<ModuleProgress>(`/learner/modules/${moduleId}/progress`, {
      method: 'PUT',
      body: JSON.stringify(progressData)
    });
  }

  /**
   * Start tracking time for a page
   */
  startPageTracking(pageId: string): void {
    console.log('⏱️ Starting page tracking for:', pageId);
    this.pageStartTime = new Date();
    this.isPageActive = true;
  }

  /**
   * Stop tracking time for a page
   */
  async stopPageTracking(pageId: string): Promise<void> {
    if (!this.pageStartTime) {
      return;
    }

    console.log('⏹️ Stopping page tracking for:', pageId);
    const exitTime = new Date();
    await this.logPageView(pageId, this.pageStartTime, exitTime);
    this.pageStartTime = null;
  }

  /**
   * Get current session info
   */
  getCurrentSessionInfo(): LearningSession | null {
    return this.currentSession;
  }

  /**
   * Get total active time in seconds
   */
  getTotalActiveTime(): number {
    return this.totalActiveTime;
  }

  // Private methods for session management

  private startSessionTimer(): void {
    if (this.sessionTimer) {
      clearInterval(this.sessionTimer);
    }

    // Send heartbeat every 30 seconds
    this.sessionTimer = setInterval(() => {
      if (this.isPageActive) {
        this.totalActiveTime += 30;
        this.sendHeartbeat();
      }
    }, 30000);
  }

  private stopSessionTimer(): void {
    if (this.sessionTimer) {
      clearInterval(this.sessionTimer);
      this.sessionTimer = null;
    }
  }

  private handleVisibilityChange(): void {
    if (document.hidden) {
      this.isPageActive = false;
      console.log('📱 Page hidden - pausing time tracking');
    } else {
      this.isPageActive = true;
      console.log('📱 Page visible - resuming time tracking');
    }
  }

  private handleFocus(): void {
    this.isPageActive = true;
    console.log('🎯 Window focused - resuming time tracking');
  }

  private handleBlur(): void {
    this.isPageActive = false;
    console.log('🎯 Window blurred - pausing time tracking');
  }

  private handleBeforeUnload(): void {
    // Synchronously save session data before page unload
    if (this.currentSession && this.pageStartTime) {
      const exitTime = new Date();
      const activeTimeSeconds = Math.floor((exitTime.getTime() - this.pageStartTime.getTime()) / 1000);
      this.totalActiveTime += activeTimeSeconds;
      
      // Use sendBeacon for reliable data sending during page unload
      const data = JSON.stringify({
        session_id: this.currentSession.id,
        total_time_seconds: this.totalActiveTime,
        timestamp: new Date().toISOString()
      });

      navigator.sendBeacon(
        `${this.baseUrl}/learner/sessions/heartbeat`,
        new Blob([data], { type: 'application/json' })
      );
    }
  }
}

// Export singleton instance
export const trainingSessionService = new TrainingSessionService();
export default trainingSessionService;