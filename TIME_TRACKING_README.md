# Time Tracking System Implementation

This document describes the comprehensive time tracking system implemented for the Learning Management System (LMS). The system fulfills all requirements specified in task 7 of the implementation plan.

## Requirements Fulfilled

### 4.1 - Page-Level Time Tracking
- ✅ Tracks active time spent on training pages
- ✅ Automatic session management for learning modules
- ✅ Page-level granularity with enter/exit timestamps

### 4.2 - Question-Level Time Tracking
- ✅ Tracks time spent per individual question during assessments
- ✅ Question-specific timing with detailed analytics
- ✅ Integration with assessment attempt system

### 4.3 - Activity Detection
- ✅ Only counts time when browser tab is visible
- ✅ User activity detection (mouse, keyboard, scroll events)
- ✅ Automatic pause/resume based on user engagement

### 4.4 - Client-Side Buffering and Sync
- ✅ Local storage of time events when offline
- ✅ Automatic synchronization when connection is restored
- ✅ Idempotency support to prevent duplicate events

### 4.5 - Time Aggregation and Analytics
- ✅ Comprehensive analytics calculations
- ✅ Module, page, and question-level aggregations
- ✅ Performance metrics and insights

## Architecture Overview

### Backend Components

#### 1. Time Tracking Service (`backend/app/services/time_tracking_service.py`)
- **Purpose**: Core business logic for time tracking operations
- **Key Methods**:
  - `start_learning_session()`: Initialize learning session
  - `record_page_time_events()`: Store page-level time data
  - `record_question_time_events()`: Store question-level time data
  - `get_session_analytics()`: Retrieve aggregated analytics
  - `get_question_analytics()`: Question performance metrics

#### 2. API Endpoints (`backend/app/api/api_v1/endpoints/time_tracking.py`)
- **Routes**:
  - `POST /time-tracking/sessions`: Start learning session
  - `POST /time-tracking/sessions/{id}/page-events`: Record page time
  - `POST /time-tracking/attempts/{id}/question-events`: Record question time
  - `GET /time-tracking/analytics/sessions`: Session analytics
  - `GET /time-tracking/analytics/questions`: Question analytics
  - `POST /time-tracking/heartbeat`: Activity heartbeat

#### 3. Database Models (`backend/app/models/tracking.py`)
- **LearningSession**: Learning session management
- **PageTimeEvent**: Page-level time tracking
- **QuestionTimeEvent**: Question-level time tracking
- **AssessmentAttempt**: Assessment timing integration

### Frontend Components

#### 1. Time Tracker Utility (`frontend/src/utils/timeTracking.ts`)
- **Purpose**: Client-side time tracking with buffering
- **Features**:
  - Activity detection and visibility monitoring
  - Local event buffering with automatic sync
  - Heartbeat mechanism for server communication
  - Idempotency support for reliable data delivery

#### 2. React Hooks (`frontend/src/hooks/useTimeTracking.ts`)
- **usePageTimeTracking**: Page-level tracking integration
- **useQuestionTimeTracking**: Question-level tracking integration
- **useLearningSession**: Session management
- **useTimeTrackingSystem**: System initialization

#### 3. Analytics Service (`frontend/src/services/timeAnalyticsService.ts`)
- **Purpose**: Frontend analytics data management
- **Features**:
  - Analytics data fetching and caching
  - Time formatting utilities
  - Engagement metrics calculation
  - Performance insights generation

#### 4. UI Components
- **LearningPage**: Learning content with time tracking
- **AssessmentQuestion**: Question component with timing
- **TimeAnalyticsDashboard**: Analytics visualization
- **TimeTrackingExample**: Complete system demonstration

## Key Features

### 1. Automatic Session Management
```typescript
const { sessionId, startSession, completeSession } = useLearningSession(moduleVersionId);
```
- Automatic session creation when accessing learning content
- Session completion tracking
- Resume capability for interrupted sessions

### 2. Activity-Based Time Tracking
```typescript
// Only tracks time when user is actively engaged
private isUserActive(): boolean {
  return !document.hidden && 
         this.isActive && 
         (Date.now() - this.lastActivity) < this.config.inactivityThreshold;
}
```
- Browser visibility detection
- User activity monitoring (mouse, keyboard, scroll)
- Configurable inactivity thresholds

### 3. Offline-First Design
```typescript
// Client-side buffering with automatic sync
private async syncBufferedEvents(): Promise<void> {
  // Sync page events and question events
  // Retry on failure, maintain buffer integrity
}
```
- Local event storage during network issues
- Automatic synchronization when connection restored
- Idempotency keys prevent duplicate data

### 4. Comprehensive Analytics
```typescript
// Multi-level analytics aggregation
const analytics = await timeAnalyticsService.getSessionAnalytics({
  moduleVersionId,
  startDate,
  endDate
});
```
- Session-level metrics (completion rates, engagement)
- Page-level insights (most/least engaging content)
- Question-level analysis (difficulty, time patterns)

## Usage Examples

### 1. Learning Page Integration
```tsx
import { usePageTimeTracking, useLearningSession } from '../hooks/useTimeTracking';

const LearningPage = ({ moduleVersionId, pageVersionId }) => {
  const { startSession } = useLearningSession(moduleVersionId);
  usePageTimeTracking(pageVersionId, true);
  
  useEffect(() => {
    startSession();
  }, []);
  
  return <div>Learning content...</div>;
};
```

### 2. Assessment Question Integration
```tsx
import { useQuestionTimeTracking } from '../hooks/useTimeTracking';

const AssessmentQuestion = ({ questionId, attemptId }) => {
  useQuestionTimeTracking(questionId, true);
  
  return <div>Question content...</div>;
};
```

### 3. Analytics Dashboard
```tsx
import TimeAnalyticsDashboard from './TimeAnalyticsDashboard';

const AnalyticsPage = () => {
  return (
    <TimeAnalyticsDashboard
      moduleVersionId="module-123"
      showUserSummary={true}
    />
  );
};
```

## Configuration

### Time Tracking Configuration
```typescript
const config = {
  heartbeatInterval: 5000,    // 5 seconds
  syncInterval: 30000,       // 30 seconds
  maxBufferSize: 50,         // events
  inactivityThreshold: 30000 // 30 seconds
};
```

### Database Schema
- **learning_sessions**: Session tracking
- **page_time_events**: Page-level events
- **question_time_events**: Question-level events
- **assessment_attempts**: Assessment timing

## API Endpoints

### Session Management
- `POST /api/v1/time-tracking/sessions`
- `POST /api/v1/time-tracking/sessions/{id}/complete`

### Event Recording
- `POST /api/v1/time-tracking/sessions/{id}/page-events`
- `POST /api/v1/time-tracking/attempts/{id}/question-events`

### Analytics
- `GET /api/v1/time-tracking/analytics/sessions`
- `GET /api/v1/time-tracking/analytics/questions`
- `GET /api/v1/time-tracking/users/me/summary`

### Health Monitoring
- `POST /api/v1/time-tracking/heartbeat`

## Security Considerations

1. **Authentication**: All endpoints require valid JWT tokens
2. **Authorization**: Users can only access their own time data
3. **Data Validation**: Input validation on all time tracking data
4. **Rate Limiting**: Heartbeat and sync endpoints have rate limits
5. **Idempotency**: Duplicate event prevention using client event IDs

## Performance Optimizations

1. **Batched Sync**: Events are batched for efficient network usage
2. **Local Buffering**: Reduces server load and improves responsiveness
3. **Configurable Intervals**: Adjustable sync and heartbeat frequencies
4. **Database Indexing**: Optimized queries for analytics aggregation
5. **Lazy Loading**: Analytics components load data on demand

## Testing Strategy

### Backend Testing
- Unit tests for TimeTrackingService methods
- Integration tests for API endpoints
- Database transaction testing
- Analytics calculation verification

### Frontend Testing
- TimeTracker utility unit tests
- React hook testing with React Testing Library
- Component integration tests
- End-to-end time tracking workflows

## Deployment Notes

1. **Database Migration**: Run migrations to create time tracking tables
2. **Environment Variables**: Configure sync intervals and thresholds
3. **Monitoring**: Set up alerts for time tracking service health
4. **Analytics Jobs**: Schedule background analytics aggregation
5. **Data Retention**: Configure time tracking data retention policies

## Future Enhancements

1. **Real-time Analytics**: WebSocket-based live analytics updates
2. **Advanced Insights**: Machine learning-based engagement predictions
3. **Mobile Support**: Native mobile app time tracking integration
4. **Offline Mode**: Enhanced offline capabilities with service workers
5. **Custom Metrics**: Configurable custom time tracking metrics

## Troubleshooting

### Common Issues
1. **Time Not Tracking**: Check browser visibility and activity detection
2. **Sync Failures**: Verify network connectivity and authentication
3. **Missing Analytics**: Ensure background aggregation jobs are running
4. **Performance Issues**: Review sync intervals and buffer sizes

### Debug Tools
- Browser console logging for time tracking events
- Analytics dashboard for data verification
- API endpoint testing for backend validation
- Database queries for raw data inspection

This comprehensive time tracking system provides accurate, reliable, and insightful time measurement capabilities that enhance the learning experience and provide valuable analytics for content optimization.