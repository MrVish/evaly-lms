/**
 * Comprehensive error handling and resilience service for the frontend.
 * Implements client-side error recovery mechanisms and offline support.
 */

interface ErrorResponse {
  error_code: string;
  message: string;
  correlation_id?: string;
  timestamp?: string;
  details?: Record<string, any>;
}

interface RetryConfig {
  maxAttempts: number;
  baseDelay: number;
  maxDelay: number;
  exponentialBase: number;
  jitter: boolean;
}

interface OfflineQueueItem {
  id: string;
  url: string;
  method: string;
  body?: any;
  headers?: Record<string, string>;
  timestamp: number;
  retryCount: number;
}

class ErrorService {
  private retryConfigs: Map<string, RetryConfig> = new Map();
  private offlineQueue: OfflineQueueItem[] = [];
  private isOnline: boolean = navigator.onLine;
  private errorListeners: ((error: Error) => void)[] = [];

  constructor() {
    this.setupDefaultRetryConfigs();
    this.setupOnlineOfflineHandlers();
    this.setupGlobalErrorHandlers();
    this.loadOfflineQueue();
  }

  private setupDefaultRetryConfigs() {
    // Time tracking operations - more aggressive retry
    this.retryConfigs.set('time-tracking', {
      maxAttempts: 5,
      baseDelay: 500,
      maxDelay: 10000,
      exponentialBase: 1.5,
      jitter: true
    });

    // Assessment submissions - moderate retry
    this.retryConfigs.set('assessment', {
      maxAttempts: 3,
      baseDelay: 1000,
      maxDelay: 30000,
      exponentialBase: 2,
      jitter: true
    });

    // General API calls - conservative retry
    this.retryConfigs.set('default', {
      maxAttempts: 3,
      baseDelay: 1000,
      maxDelay: 5000,
      exponentialBase: 2,
      jitter: true
    });
  }

  private setupOnlineOfflineHandlers() {
    window.addEventListener('online', () => {
      console.log('Connection restored, processing offline queue');
      this.isOnline = true;
      this.processOfflineQueue();
    });

    window.addEventListener('offline', () => {
      console.log('Connection lost, entering offline mode');
      this.isOnline = false;
    });
  }

  private setupGlobalErrorHandlers() {
    // Handle unhandled promise rejections
    window.addEventListener('unhandledrejection', (event) => {
      console.error('Unhandled promise rejection:', event.reason);
      this.notifyErrorListeners(new Error(`Unhandled promise rejection: ${event.reason}`));
    });

    // Handle global JavaScript errors
    window.addEventListener('error', (event) => {
      console.error('Global error:', event.error);
      this.notifyErrorListeners(event.error);
    });
  }

  private calculateDelay(attempt: number, config: RetryConfig): number {
    let delay = config.baseDelay * Math.pow(config.exponentialBase, attempt - 1);
    delay = Math.min(delay, config.maxDelay);

    if (config.jitter) {
      const jitterRange = delay * 0.1;
      delay += (Math.random() - 0.5) * 2 * jitterRange;
    }

    return Math.max(0, delay);
  }

  private async sleep(ms: number): Promise<void> {
    return new Promise(resolve => setTimeout(resolve, ms));
  }

  private isRetryableError(error: any): boolean {
    // Network errors
    if (error instanceof TypeError && error.message.includes('fetch')) {
      return true;
    }

    // HTTP status codes that should be retried
    if (error.status) {
      const retryableStatuses = [408, 429, 500, 502, 503, 504];
      return retryableStatuses.includes(error.status);
    }

    // Connection errors
    if (error.name === 'NetworkError' || error.name === 'TimeoutError') {
      return true;
    }

    return false;
  }

  private generateRequestId(): string {
    return `req_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
  }

  private saveOfflineQueue() {
    try {
      localStorage.setItem('lms_offline_queue', JSON.stringify(this.offlineQueue));
    } catch (error) {
      console.warn('Failed to save offline queue to localStorage:', error);
    }
  }

  private loadOfflineQueue() {
    try {
      const saved = localStorage.getItem('lms_offline_queue');
      if (saved) {
        this.offlineQueue = JSON.parse(saved);
      }
    } catch (error) {
      console.warn('Failed to load offline queue from localStorage:', error);
      this.offlineQueue = [];
    }
  }

  private addToOfflineQueue(url: string, method: string, body?: any, headers?: Record<string, string>) {
    const item: OfflineQueueItem = {
      id: this.generateRequestId(),
      url,
      method,
      body,
      headers,
      timestamp: Date.now(),
      retryCount: 0
    };

    this.offlineQueue.push(item);
    this.saveOfflineQueue();
    
    console.log(`Added request to offline queue: ${method} ${url}`);
  }

  private async processOfflineQueue() {
    if (!this.isOnline || this.offlineQueue.length === 0) {
      return;
    }

    console.log(`Processing ${this.offlineQueue.length} queued requests`);
    
    const itemsToProcess = [...this.offlineQueue];
    this.offlineQueue = [];

    for (const item of itemsToProcess) {
      try {
        await this.executeRequest(item.url, {
          method: item.method,
          body: item.body ? JSON.stringify(item.body) : undefined,
          headers: {
            'Content-Type': 'application/json',
            ...item.headers
          }
        });
        
        console.log(`Successfully processed queued request: ${item.method} ${item.url}`);
      } catch (error) {
        console.error(`Failed to process queued request: ${item.method} ${item.url}`, error);
        
        // Re-queue if retryable and under retry limit
        if (this.isRetryableError(error) && item.retryCount < 3) {
          item.retryCount++;
          this.offlineQueue.push(item);
        }
      }
    }

    this.saveOfflineQueue();
  }

  private async executeRequest(url: string, options: RequestInit): Promise<Response> {
    const response = await fetch(url, options);
    
    if (!response.ok) {
      const error = new Error(`HTTP ${response.status}: ${response.statusText}`);
      (error as any).status = response.status;
      (error as any).response = response;
      throw error;
    }

    return response;
  }

  private notifyErrorListeners(error: Error) {
    this.errorListeners.forEach(listener => {
      try {
        listener(error);
      } catch (e) {
        console.error('Error in error listener:', e);
      }
    });
  }

  /**
   * Register an error listener for global error handling
   */
  onError(listener: (error: Error) => void) {
    this.errorListeners.push(listener);
    
    return () => {
      const index = this.errorListeners.indexOf(listener);
      if (index > -1) {
        this.errorListeners.splice(index, 1);
      }
    };
  }

  /**
   * Execute a request with retry logic and offline support
   */
  async withRetry<T>(
    operation: () => Promise<T>,
    operationType: string = 'default'
  ): Promise<T> {
    const config = this.retryConfigs.get(operationType) || this.retryConfigs.get('default')!;
    let lastError: Error | null = null;

    for (let attempt = 1; attempt <= config.maxAttempts; attempt++) {
      try {
        return await operation();
      } catch (error: any) {
        lastError = error;

        // Don't retry non-retryable errors
        if (!this.isRetryableError(error)) {
          throw error;
        }

        // Don't retry on last attempt
        if (attempt === config.maxAttempts) {
          break;
        }

        const delay = this.calculateDelay(attempt, config);
        console.warn(
          `Attempt ${attempt} failed for ${operationType}: ${error.message}. Retrying in ${delay}ms`
        );

        await this.sleep(delay);
      }
    }

    throw new Error(`Operation failed after ${config.maxAttempts} attempts. Last error: ${lastError?.message || 'Unknown error'}`);
  }

  /**
   * Make an API request with resilience features
   */
  async apiRequest<T>(
    url: string,
    options: RequestInit = {},
    operationType: string = 'default'
  ): Promise<T> {
    // If offline and this is a critical operation, queue it
    if (!this.isOnline && (operationType === 'time-tracking' || operationType === 'assessment')) {
      this.addToOfflineQueue(url, options.method || 'GET', 
        options.body ? JSON.parse(options.body as string) : undefined,
        options.headers as Record<string, string>
      );
      
      throw new Error('Request queued for when connection is restored');
    }

    return this.withRetry(async () => {
      const response = await this.executeRequest(url, {
        ...options,
        headers: {
          'Content-Type': 'application/json',
          ...options.headers
        }
      });

      return response.json();
    }, operationType);
  }

  /**
   * Handle and format API errors for user display
   */
  handleApiError(error: any): string {
    // Handle offline errors
    if (!this.isOnline) {
      return 'You are currently offline. Your changes will be saved when connection is restored.';
    }

    // Handle structured API errors
    if (error.response) {
      try {
        const errorData: ErrorResponse = error.response;
        
        // Map error codes to user-friendly messages
        const errorMessages: Record<string, string> = {
          'AUTHENTICATION_ERROR': 'Please log in again to continue.',
          'AUTHORIZATION_ERROR': 'You do not have permission to perform this action.',
          'VALIDATION_ERROR': 'Please check your input and try again.',
          'RESOURCE_NOT_FOUND': 'The requested item could not be found.',
          'TIME_TRACKING_ERROR': 'There was an issue saving your progress. Please try again.',
          'ASSESSMENT_ERROR': 'There was an issue with your assessment. Please try again.',
          'RATE_LIMIT_EXCEEDED': 'Too many requests. Please wait a moment and try again.',
          'DATABASE_ERROR': 'A temporary issue occurred. Please try again.',
          'INTERNAL_SERVER_ERROR': 'A system error occurred. Please try again later.'
        };

        return errorMessages[errorData.error_code] || errorData.message || 'An unexpected error occurred.';
      } catch (e) {
        // Fallback if error response is not in expected format
        return 'An error occurred while processing your request.';
      }
    }

    // Handle network errors
    if (error.name === 'TypeError' && error.message.includes('fetch')) {
      return 'Network connection error. Please check your internet connection.';
    }

    // Handle timeout errors
    if (error.name === 'TimeoutError') {
      return 'The request timed out. Please try again.';
    }

    // Generic fallback
    return error.message || 'An unexpected error occurred.';
  }

  /**
   * Get current connection status
   */
  isConnected(): boolean {
    return this.isOnline;
  }

  /**
   * Get number of queued offline requests
   */
  getQueuedRequestsCount(): number {
    return this.offlineQueue.length;
  }

  /**
   * Clear the offline queue (use with caution)
   */
  clearOfflineQueue() {
    this.offlineQueue = [];
    this.saveOfflineQueue();
  }

  /**
   * Force process offline queue (for manual sync)
   */
  async forceSync(): Promise<void> {
    if (this.isOnline) {
      await this.processOfflineQueue();
    }
  }
}

// Global error service instance
const errorService = new ErrorService();

export default errorService;
export type { ErrorResponse, RetryConfig, OfflineQueueItem };