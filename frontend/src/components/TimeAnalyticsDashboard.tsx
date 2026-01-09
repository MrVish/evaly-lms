import React, { useState, useEffect } from 'react'
import analyticsService, { SessionAnalytics, QuestionAnalytics, UserTimeSummary } from '../services/analyticsService'

interface TimeAnalyticsDashboardProps {
    userId?: string
    moduleVersionId?: string
    assessmentId?: string
    showUserSummary?: boolean
}

const TimeAnalyticsDashboard: React.FC<TimeAnalyticsDashboardProps> = ({
    userId,
    moduleVersionId,
    assessmentId,
    showUserSummary = false
}) => {
    const [sessionAnalytics, setSessionAnalytics] = useState<SessionAnalytics | null>(null)
    const [questionAnalytics, setQuestionAnalytics] = useState<QuestionAnalytics | null>(null)
    const [userSummary, setUserSummary] = useState<UserTimeSummary | null>(null)
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState<string | null>(null)

    useEffect(() => {
        const fetchAnalytics = async () => {
            try {
                setLoading(true)
                setError(null)

                const filters = {
                    userId,
                    moduleVersionId,
                    assessmentId
                }

                // Fetch session analytics
                const sessionData = await analyticsService.getSessionAnalytics(filters)
                setSessionAnalytics(sessionData)

                // Fetch question analytics if assessment is specified
                if (assessmentId) {
                    const questionData = await analyticsService.getQuestionAnalytics(filters)
                    setQuestionAnalytics(questionData)
                }

                // Fetch user summary if requested
                if (showUserSummary) {
                    const summaryData = userId
                        ? await analyticsService.getUserTimeSummary(userId)
                        : await analyticsService.getMyTimeSummary()
                    setUserSummary(summaryData)
                }
            } catch (err) {
                setError(err instanceof Error ? err.message : 'Failed to fetch analytics')
            } finally {
                setLoading(false)
            }
        }

        fetchAnalytics()
    }, [userId, moduleVersionId, assessmentId, showUserSummary])

    if (loading) {
        return (
            <div className="flex items-center justify-center p-8">
                <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
                <span className="ml-2">Loading analytics...</span>
            </div>
        )
    }

    if (error) {
        return (
            <div className="bg-red-50 border border-red-200 rounded-md p-4">
                <div className="text-red-800">
                    <strong>Error:</strong> {error}
                </div>
            </div>
        )
    }

    const engagementMetrics = sessionAnalytics
        ? analyticsService.calculateEngagementMetrics(sessionAnalytics)
        : null

    const pageInsights = sessionAnalytics
        ? analyticsService.getPageInsights(sessionAnalytics)
        : null

    const questionInsights = questionAnalytics
        ? analyticsService.getQuestionInsights(questionAnalytics)
        : null

    return (
        <div className="space-y-6">
            {/* User Summary */}
            {userSummary && (
                <div className="bg-white rounded-lg shadow p-6">
                    <h3 className="text-lg font-semibold mb-4">User Time Summary</h3>
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                        <div className="bg-blue-50 p-4 rounded-lg">
                            <div className="text-2xl font-bold text-blue-600">
                                {analyticsService.formatDuration(userSummary.overall_time_seconds)}
                            </div>
                            <div className="text-sm text-gray-600">Total Learning Time</div>
                        </div>
                        <div className="bg-green-50 p-4 rounded-lg">
                            <div className="text-2xl font-bold text-green-600">
                                {userSummary.learning_summary.completed_sessions}
                            </div>
                            <div className="text-sm text-gray-600">Completed Sessions</div>
                        </div>
                        <div className="bg-purple-50 p-4 rounded-lg">
                            <div className="text-2xl font-bold text-purple-600">
                                {userSummary.assessment_summary.completed_attempts}
                            </div>
                            <div className="text-sm text-gray-600">Completed Assessments</div>
                        </div>
                    </div>
                </div>
            )}

            {/* Session Analytics */}
            {sessionAnalytics && (
                <div className="bg-white rounded-lg shadow p-6">
                    <h3 className="text-lg font-semibold mb-4">Learning Session Analytics</h3>

                    {/* Key Metrics */}
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
                        <div className="text-center">
                            <div className="text-2xl font-bold text-blue-600">
                                {sessionAnalytics.summary.total_sessions}
                            </div>
                            <div className="text-sm text-gray-600">Total Sessions</div>
                        </div>
                        <div className="text-center">
                            <div className="text-2xl font-bold text-green-600">
                                {Math.round(sessionAnalytics.summary.completion_rate * 100)}%
                            </div>
                            <div className="text-sm text-gray-600">Completion Rate</div>
                        </div>
                        <div className="text-center">
                            <div className="text-2xl font-bold text-purple-600">
                                {engagementMetrics?.averageSessionDuration}
                            </div>
                            <div className="text-sm text-gray-600">Avg Session Time</div>
                        </div>
                        <div className="text-center">
                            <div className="text-2xl font-bold text-orange-600">
                                {engagementMetrics?.engagementScore}
                            </div>
                            <div className="text-sm text-gray-600">Engagement Score</div>
                        </div>
                    </div>

                    {/* Page Insights */}
                    {pageInsights && pageInsights.totalPages && pageInsights.totalPages > 0 && (
                        <div>
                            <h4 className="font-medium mb-3">Page Performance</h4>
                            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                                {pageInsights.mostEngaging && (
                                    <div className="bg-green-50 p-3 rounded">
                                        <div className="text-sm font-medium text-green-800">Most Engaging Page</div>
                                        <div className="text-green-600">
                                            Avg: {analyticsService.formatDuration(pageInsights.mostEngaging.average_time_seconds)}
                                        </div>
                                    </div>
                                )}
                                {pageInsights.leastEngaging && (
                                    <div className="bg-yellow-50 p-3 rounded">
                                        <div className="text-sm font-medium text-yellow-800">Needs Attention</div>
                                        <div className="text-yellow-600">
                                            Avg: {analyticsService.formatDuration(pageInsights.leastEngaging.average_time_seconds)}
                                        </div>
                                    </div>
                                )}
                            </div>
                        </div>
                    )}
                </div>
            )}

            {/* Question Analytics */}
            {questionAnalytics && (
                <div className="bg-white rounded-lg shadow p-6">
                    <h3 className="text-lg font-semibold mb-4">Question Performance Analytics</h3>

                    {questionInsights && questionInsights.totalQuestions && questionInsights.totalQuestions > 0 && (
                        <div className="space-y-4">
                            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                                <div className="text-center">
                                    <div className="text-2xl font-bold text-blue-600">
                                        {questionInsights.totalQuestions}
                                    </div>
                                    <div className="text-sm text-gray-600">Total Questions</div>
                                </div>
                                <div className="text-center">
                                    <div className="text-2xl font-bold text-purple-600">
                                        {analyticsService.formatDuration(questionInsights.averageTimePerQuestion)}
                                    </div>
                                    <div className="text-sm text-gray-600">Avg Time per Question</div>
                                </div>
                                <div className="text-center">
                                    <div className="text-2xl font-bold text-orange-600">
                                        {questionAnalytics.question_analytics.reduce((sum, q) => sum + q.attempt_count, 0)}
                                    </div>
                                    <div className="text-sm text-gray-600">Total Attempts</div>
                                </div>
                            </div>

                            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                                {questionInsights.mostDifficult && (
                                    <div className="bg-red-50 p-3 rounded">
                                        <div className="text-sm font-medium text-red-800">Most Difficult Question</div>
                                        <div className="text-red-600">
                                            Avg: {analyticsService.formatDuration(questionInsights.mostDifficult.average_time_seconds)}
                                        </div>
                                    </div>
                                )}
                                {questionInsights.easiest && (
                                    <div className="bg-green-50 p-3 rounded">
                                        <div className="text-sm font-medium text-green-800">Easiest Question</div>
                                        <div className="text-green-600">
                                            Avg: {analyticsService.formatDuration(questionInsights.easiest.average_time_seconds)}
                                        </div>
                                    </div>
                                )}
                            </div>
                        </div>
                    )}
                </div>
            )}
        </div>
    )
}

export default TimeAnalyticsDashboard