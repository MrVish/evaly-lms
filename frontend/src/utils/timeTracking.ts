/**
 * Client-side time tracking utility with buffering and heartbeat mechanism
 * Implements requirements 4.1, 4.2, 4.3, 4.4
 */

interface PageTimeEvent {
  pageVersionId: string;
  enterAt: string;
  exitAt: string;
  activeTimeSeconds: number;
  clientEventId: string;
}

interface QuestionTimeEvent {
  questionId: string;
  enterAt: string;
  exitAt: string;
  activeTimeSeconds: number;
  clientEventId: string;
}

interface TimeTrackingConfig {
  heartbeatInterval: number; // milliseconds
  syncInterval: number; // milliseconds
  maxBufferSize: number;
  inactivityThreshold: number; // milliseconds
}

class TimeTracker {
  private config: TimeTrackingConfig;
  private isActive: boolean = true;
  private lastActivity: number = Date.now();
  private currentPageStart: number | null = null;
  private currentQuestionStart: number | null = null;
  private currentPageVersionId: string = '';
  private currentQuestionId: string = '';
  private pageEventBuffer: PageTimeEvent[] = [];
  private questionEventBuffer: QuestionTimeEvent[] = [];
  private heartbeatInterval: number | null = null;
  private syncInterval: number | null = null;
  private visibilityChangeHandler: () => void;
  private activityHandler: () => void;

  constructor(config: Partial<TimeTrackingConfig> = {}) {
    this.config = {
      heartbeatInterval: 5000, // 5 seconds
      syncInterval: 30000, // 30 seconds
      maxBufferSize: 50,
      inactivityThreshold: 30000, // 30 seconds
      ...config
    };

    // Bind event handlers
    this.visibilityChangeHandler = this.handleVisibilityChange.bind(this);
    this.activityHandler = this.handleActivity.bind(this);

    this.setupEventListeners();
    this.startHeartbeat();
    this.startSync();
  }

  private setupEventListeners(): void {
    // Requirement 4.3: Only count time when browser tab is visible and user activity is detected
    document.addEventListener('visibilitychange', this.visibilityChangeHandler);
    
    // Activity detection
    ['mousedown', 'mousemove', 'keypress', 'scroll', 'touchstart', 'click'].forEach(event => {
      document.addEventListener(event, this.activityHandler, { passive: true });
    });

    // Handle page unload
    window.addEventListener('beforeunload', () => {
      this.stopCurrentPageTracking();
      this.stopCurrentQuestionTracking();
      this.syncNow();
    });
  }

  private handleVisibilityChange(): void {
    if (document.hidden) {
      this.isActive = false;
      this.stopCurrentPageTracking();
      this.stopCurrentQuestionTracking();
    } else {
      this.isActive = true;
      this.lastActivity = Date.now();
    }
  }

  private handleActivity(): void {
    this.lastActivity = Date.now();
  }

  private isUserActive(): boolean {
    return !document.hidden && 
           this.isActive && 
           (Date.now() - this.lastActivity) < this.config.inactivityThreshold;
  }

  private startHeartbeat(): void {
    this.heartbeatInterval = window.setInterval(() => {
      if (this.isUserActive()) {
        this.sendHeartbeat();
      }
    }, this.config.heartbeatInterval);
  }

  private startSync(): void {
    this.syncInterval = window.setInterval(() => {
      this.syncBufferedEvents();
    }, this.config.syncInterval);
  }

  private async sendHeartbeat(): Promise<void> {
    try {
      await fetch('/api/v1/time-tracking/heartbeat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${this.getAuthToken()}`
        },
        body: JSON.stringify({
          timestamp: new Date().toISOString(),
          active: this.isUserActive()
        })
      });
    } catch (error) {
      console.warn('Heartbeat failed:', error);
    }
  }

  // Page-level time tracking
  startPageTracking(pageVersionId: string): void {
    // Stop any existing page tracking
    this.stopCurrentPageTracking();
    
    if (this.isUserActive()) {
      this.currentPageStart = Date.now();
      // Store the current page version ID for later use
      this.currentPageVersionId = pageVersionId;
    }
  }

  stopCurrentPageTracking(): void {
    if (this.currentPageStart) {
      const endTime = Date.now();
      const activeTime = Math.floor((endTime - this.currentPageStart) / 1000);
      
      if (activeTime > 0) {
        const event: PageTimeEvent = {
          pageVersionId: this.currentPageVersionId,
          enterAt: new Date(this.currentPageStart).toISOString(),
          exitAt: new Date(endTime).toISOString(),
          activeTimeSeconds: activeTime,
          clientEventId: this.generateEventId()
        };
        
        this.bufferPageEvent(event);
      }
      
      this.currentPageStart = null;
    }
  }

  // Question-level time tracking
  startQuestionTracking(questionId: string): void {
    // Stop any existing question tracking
    this.stopCurrentQuestionTracking();
    
    if (this.isUserActive()) {
      this.currentQuestionStart = Date.now();
      // Store the current question ID for later use
      this.currentQuestionId = questionId;
    }
  }

  stopCurrentQuestionTracking(): void {
    if (this.currentQuestionStart) {
      const endTime = Date.now();
      const activeTime = Math.floor((endTime - this.currentQuestionStart) / 1000);
      
      if (activeTime > 0) {
        const event: QuestionTimeEvent = {
          questionId: this.currentQuestionId,
          enterAt: new Date(this.currentQuestionStart).toISOString(),
          exitAt: new Date(endTime).toISOString(),
          activeTimeSeconds: activeTime,
          clientEventId: this.generateEventId()
        };
        
        this.bufferQuestionEvent(event);
      }
      
      this.currentQuestionStart = null;
    }
  }

  private bufferPageEvent(event: PageTimeEvent): void {
    this.pageEventBuffer.push(event);
    
    // Auto-sync if buffer is getting full
    if (this.pageEventBuffer.length >= this.config.maxBufferSize) {
      this.syncBufferedEvents();
    }
  }

  private bufferQuestionEvent(event: QuestionTimeEvent): void {
    this.questionEventBuffer.push(event);
    
    // Auto-sync if buffer is getting full
    if (this.questionEventBuffer.length >= this.config.maxBufferSize) {
      this.syncBufferedEvents();
    }
  }

  // Requirement 4.4: Store time tracking data locally and sync when connection is restored
  private async syncBufferedEvents(): Promise<void> {
    if (this.pageEventBuffer.length === 0 && this.questionEventBuffer.length === 0) {
      return;
    }

    try {
      // Sync page events
      if (this.pageEventBuffer.length > 0) {
        await this.syncPageEvents([...this.pageEventBuffer]);
        this.pageEventBuffer = [];
      }

      // Sync question events
      if (this.questionEventBuffer.length > 0) {
        await this.syncQuestionEvents([...this.questionEventBuffer]);
        this.questionEventBuffer = [];
      }
    } catch (error) {
      console.warn('Failed to sync time tracking events:', error);
      // Events remain in buffer for retry
    }
  }

  private async syncPageEvents(events: PageTimeEvent[]): Promise<void> {
    const sessionId = this.getCurrentSessionId();
    if (!sessionId) return;

    const response = await fetch(`/api/v1/time-tracking/sessions/${sessionId}/page-events`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${this.getAuthToken()}`
      },
      body: JSON.stringify(events)
    });

    if (!response.ok) {
      throw new Error(`Failed to sync page events: ${response.statusText}`);
    }
  }

  private async syncQuestionEvents(events: QuestionTimeEvent[]): Promise<void> {
    const attemptId = this.getCurrentAttemptId();
    if (!attemptId) return;

    const response = await fetch(`/api/v1/time-tracking/attempts/${attemptId}/question-events`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${this.getAuthToken()}`
      },
      body: JSON.stringify(events)
    });

    if (!response.ok) {
      throw new Error(`Failed to sync question events: ${response.statusText}`);
    }
  }

  // Force immediate sync
  async syncNow(): Promise<void> {
    await this.syncBufferedEvents();
  }

  // Cleanup
  destroy(): void {
    if (this.heartbeatInterval) {
      clearInterval(this.heartbeatInterval);
    }
    if (this.syncInterval) {
      clearInterval(this.syncInterval);
    }

    document.removeEventListener('visibilitychange', this.visibilityChangeHandler);
    ['mousedown', 'mousemove', 'keypress', 'scroll', 'touchstart', 'click'].forEach(event => {
      document.removeEventListener(event, this.activityHandler);
    });

    this.stopCurrentPageTracking();
    this.stopCurrentQuestionTracking();
    this.syncNow();
  }

  // Helper methods (to be implemented based on app state management)
  private getCurrentSessionId(): string | null {
    // This should return the current learning session ID from app state
    return localStorage.getItem('currentSessionId');
  }

  private getCurrentAttemptId(): string | null {
    // This should return the current assessment attempt ID from app state
    return localStorage.getItem('currentAttemptId');
  }

  private getAuthToken(): string {
    // This should return the current auth token
    return localStorage.getItem('authToken') || '';
  }

  private generateEventId(): string {
    return `${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
  }
}

// Singleton instance
let timeTracker: TimeTracker | null = null;

export const initializeTimeTracking = (config?: Partial<TimeTrackingConfig>): TimeTracker => {
  if (timeTracker) {
    timeTracker.destroy();
  }
  timeTracker = new TimeTracker(config);
  return timeTracker;
};

export const getTimeTracker = (): TimeTracker | null => {
  return timeTracker;
};

export const destroyTimeTracking = (): void => {
  if (timeTracker) {
    timeTracker.destroy();
    timeTracker = null;
  }
};

export { TimeTracker };
export type { PageTimeEvent, QuestionTimeEvent, TimeTrackingConfig };