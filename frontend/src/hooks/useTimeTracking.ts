import { useEffect, useRef, useCallback } from 'react';
import { getTimeTracker, initializeTimeTracking, destroyTimeTracking, TimeTrackingConfig } from '../utils/timeTracking';

/**
 * React hook for page-level time tracking
 * Requirement 4.1: Track active time spent on training pages
 */
export const usePageTimeTracking = (pageVersionId: string, enabled: boolean = true) => {
  const tracker = getTimeTracker();
  const pageVersionIdRef = useRef(pageVersionId);

  useEffect(() => {
    pageVersionIdRef.current = pageVersionId;
  }, [pageVersionId]);

  useEffect(() => {
    if (!tracker || !enabled) return;

    tracker.startPageTracking(pageVersionId);

    return () => {
      tracker.stopCurrentPageTracking();
    };
  }, [tracker, pageVersionId, enabled]);
};

/**
 * React hook for question-level time tracking
 * Requirement 4.2: Track time spent per individual question
 */
export const useQuestionTimeTracking = (questionId: string, enabled: boolean = true) => {
  const tracker = getTimeTracker();
  const questionIdRef = useRef(questionId);

  useEffect(() => {
    questionIdRef.current = questionId;
  }, [questionId]);

  useEffect(() => {
    if (!tracker || !enabled || !questionId) return;

    tracker.startQuestionTracking(questionId);

    return () => {
      tracker.stopCurrentQuestionTracking();
    };
  }, [tracker, questionId, enabled]);
};

/**
 * React hook for initializing time tracking system
 */
export const useTimeTrackingSystem = (config?: Partial<TimeTrackingConfig>) => {
  const trackerRef = useRef(getTimeTracker());

  useEffect(() => {
    if (!trackerRef.current) {
      trackerRef.current = initializeTimeTracking(config);
    }

    return () => {
      destroyTimeTracking();
      trackerRef.current = null;
    };
  }, []);

  const syncNow = useCallback(async () => {
    if (trackerRef.current) {
      await trackerRef.current.syncNow();
    }
  }, []);

  return {
    tracker: trackerRef.current,
    syncNow
  };
};

/**
 * React hook for learning session management
 */
export const useLearningSession = (moduleVersionId: string) => {
  const sessionIdRef = useRef<string | null>(null);

  const startSession = useCallback(async () => {
    try {
      const response = await fetch('/api/v1/time-tracking/sessions', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('authToken')}`
        },
        body: JSON.stringify({
          module_version_id: moduleVersionId
        })
      });

      if (response.ok) {
        const session = await response.json();
        sessionIdRef.current = session.id;
        localStorage.setItem('currentSessionId', session.id);
        return session;
      }
    } catch (error) {
      console.error('Failed to start learning session:', error);
    }
    return null;
  }, [moduleVersionId]);

  const completeSession = useCallback(async () => {
    if (!sessionIdRef.current) return null;

    try {
      const response = await fetch(`/api/v1/time-tracking/sessions/${sessionIdRef.current}/complete`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('authToken')}`
        }
      });

      if (response.ok) {
        const session = await response.json();
        localStorage.removeItem('currentSessionId');
        sessionIdRef.current = null;
        return session;
      }
    } catch (error) {
      console.error('Failed to complete learning session:', error);
    }
    return null;
  }, []);

  useEffect(() => {
    // Initialize session ID from localStorage if available
    const storedSessionId = localStorage.getItem('currentSessionId');
    if (storedSessionId) {
      sessionIdRef.current = storedSessionId;
    }
  }, []);

  return {
    sessionId: sessionIdRef.current,
    startSession,
    completeSession
  };
};

/**
 * React hook for assessment attempt time tracking
 */
export const useAssessmentTimeTracking = (attemptId: string) => {
  useEffect(() => {
    if (attemptId) {
      localStorage.setItem('currentAttemptId', attemptId);
    }

    return () => {
      localStorage.removeItem('currentAttemptId');
    };
  }, [attemptId]);

  return {
    attemptId
  };
};