import React, { useState } from 'react'
import LearningPage from './LearningPage'
import AssessmentQuestion from './AssessmentQuestion'
import TimeAnalyticsDashboard from './TimeAnalyticsDashboard'

/**
 * Example component demonstrating the complete time tracking system
 * This shows how all the time tracking components work together
 */
const TimeTrackingExample: React.FC = () => {
    const [currentView, setCurrentView] = useState<'learning' | 'assessment' | 'analytics'>('learning')
    const [selectedAnswer, setSelectedAnswer] = useState<string>('')

    // Mock data for demonstration
    const mockModuleVersionId = 'module-v1-123'
    const mockPageVersionId = 'page-v1-456'
    const mockAttemptId = 'attempt-789'
    const mockQuestionId = 'question-101'

    const mockLearningContent = `
    <h2>Introduction to Time Tracking</h2>
    <p>This learning management system includes comprehensive time tracking capabilities that monitor your engagement with content.</p>
    
    <h3>Key Features:</h3>
    <ul>
      <li><strong>Page-level tracking:</strong> Measures active time spent reading content</li>
      <li><strong>Question-level tracking:</strong> Records time spent on each assessment question</li>
      <li><strong>Activity detection:</strong> Only counts time when you're actively engaged</li>
      <li><strong>Offline support:</strong> Buffers time data when connection is lost</li>
    </ul>
    
    <p>The system uses heartbeat mechanisms and visibility detection to ensure accurate time measurement.</p>
  `

    const mockQuestion = {
        id: mockQuestionId,
        prompt: "Which of the following is a key feature of the time tracking system?",
        options: [
            { id: 'opt1', text: 'Only tracks time when online', isCorrect: false },
            { id: 'opt2', text: 'Measures active engagement time', isCorrect: true },
            { id: 'opt3', text: 'Records all browser activity', isCorrect: false },
            { id: 'opt4', text: 'Requires manual time entry', isCorrect: false }
        ]
    }

    const handleAnswerSelect = (_questionId: string, optionId: string) => {
        setSelectedAnswer(optionId)
    }

    return (
        <div className="min-h-screen bg-gray-50">
            {/* Navigation */}
            <div className="bg-white shadow-sm border-b">
                <div className="max-w-6xl mx-auto px-4 py-3">
                    <div className="flex space-x-4">
                        <button
                            onClick={() => setCurrentView('learning')}
                            className={`px-4 py-2 rounded-md font-medium ${currentView === 'learning'
                                ? 'bg-blue-600 text-white'
                                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                                }`}
                        >
                            Learning Content
                        </button>
                        <button
                            onClick={() => setCurrentView('assessment')}
                            className={`px-4 py-2 rounded-md font-medium ${currentView === 'assessment'
                                ? 'bg-blue-600 text-white'
                                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                                }`}
                        >
                            Assessment
                        </button>
                        <button
                            onClick={() => setCurrentView('analytics')}
                            className={`px-4 py-2 rounded-md font-medium ${currentView === 'analytics'
                                ? 'bg-blue-600 text-white'
                                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                                }`}
                        >
                            Analytics
                        </button>
                    </div>
                </div>
            </div>

            {/* Content */}
            <div className="max-w-6xl mx-auto p-6">
                {currentView === 'learning' && (
                    <div>
                        <div className="mb-6 p-4 bg-blue-50 border border-blue-200 rounded-md">
                            <h2 className="text-lg font-semibold text-blue-900 mb-2">
                                Learning Content with Time Tracking
                            </h2>
                            <p className="text-blue-800">
                                This page demonstrates page-level time tracking. The system automatically
                                starts tracking when you view the content and stops when you navigate away
                                or become inactive.
                            </p>
                        </div>

                        <LearningPage
                            moduleVersionId={mockModuleVersionId}
                            pageVersionId={mockPageVersionId}
                            content={mockLearningContent}
                            title="Time Tracking System Overview"
                            onComplete={() => {
                                alert('Learning page completed! Time tracking data has been recorded.')
                            }}
                        />
                    </div>
                )}

                {currentView === 'assessment' && (
                    <div>
                        <div className="mb-6 p-4 bg-green-50 border border-green-200 rounded-md">
                            <h2 className="text-lg font-semibold text-green-900 mb-2">
                                Assessment with Question-Level Tracking
                            </h2>
                            <p className="text-green-800">
                                This demonstrates question-level time tracking during assessments.
                                Time spent on each question is recorded separately for detailed analytics.
                            </p>
                        </div>

                        <AssessmentQuestion
                            attemptId={mockAttemptId}
                            questionId={mockQuestion.id}
                            prompt={mockQuestion.prompt}
                            options={mockQuestion.options}
                            selectedAnswer={selectedAnswer}
                            onAnswerSelect={handleAnswerSelect}
                            showResult={!!selectedAnswer}
                            isSubmitted={false}
                        />

                        {selectedAnswer && (
                            <div className="mt-6 p-4 bg-gray-50 rounded-md">
                                <p className="text-sm text-gray-600">
                                    Question time tracking is now complete. The time spent on this question
                                    has been recorded and will be included in the analytics.
                                </p>
                            </div>
                        )}
                    </div>
                )}

                {currentView === 'analytics' && (
                    <div>
                        <div className="mb-6 p-4 bg-purple-50 border border-purple-200 rounded-md">
                            <h2 className="text-lg font-semibold text-purple-900 mb-2">
                                Time Analytics Dashboard
                            </h2>
                            <p className="text-purple-800">
                                This shows how time tracking data is aggregated and presented.
                                In a real application, this would display actual user data.
                            </p>
                        </div>

                        <TimeAnalyticsDashboard
                            moduleVersionId={mockModuleVersionId}
                            showUserSummary={true}
                        />
                    </div>
                )}
            </div>

            {/* Footer with implementation notes */}
            <div className="bg-gray-800 text-white p-6 mt-12">
                <div className="max-w-6xl mx-auto">
                    <h3 className="text-lg font-semibold mb-4">Implementation Summary</h3>
                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 text-sm">
                        <div>
                            <h4 className="font-medium mb-2">Backend Services</h4>
                            <ul className="space-y-1 text-gray-300">
                                <li>• TimeTrackingService</li>
                                <li>• Time tracking API endpoints</li>
                                <li>• Database models</li>
                                <li>• Analytics aggregation</li>
                            </ul>
                        </div>
                        <div>
                            <h4 className="font-medium mb-2">Frontend Utilities</h4>
                            <ul className="space-y-1 text-gray-300">
                                <li>• TimeTracker class</li>
                                <li>• Client-side buffering</li>
                                <li>• Heartbeat mechanism</li>
                                <li>• Activity detection</li>
                            </ul>
                        </div>
                        <div>
                            <h4 className="font-medium mb-2">React Integration</h4>
                            <ul className="space-y-1 text-gray-300">
                                <li>• useTimeTracking hooks</li>
                                <li>• Learning session management</li>
                                <li>• Component integration</li>
                                <li>• State synchronization</li>
                            </ul>
                        </div>
                        <div>
                            <h4 className="font-medium mb-2">Requirements Met</h4>
                            <ul className="space-y-1 text-gray-300">
                                <li>• 4.1: Page time tracking</li>
                                <li>• 4.2: Question time tracking</li>
                                <li>• 4.3: Activity detection</li>
                                <li>• 4.4: Offline buffering</li>
                                <li>• 4.5: Analytics aggregation</li>
                            </ul>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    )
}

export default TimeTrackingExample