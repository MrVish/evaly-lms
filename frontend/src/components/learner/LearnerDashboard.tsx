/**
 * Learner progress dashboard and history view
 * Requirements: 8.4, 8.5 - Learner progress dashboard and history view
 */

import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import learnerService from '../../services/learnerService'
import progressService from '../../services/progressService'
import { AssessmentAttempt } from '../../types/learner'
import { ProgressBar } from './ProgressBar'
import { NotificationCenter } from './NotificationCenter'
import { useAuth } from '../../contexts/AuthContext'

export function LearnerDashboard() {
    const [activeTab, setActiveTab] = useState<'overview' | 'history'>('overview')
    const { user } = useAuth()

    const { data: dashboardData, isLoading } = useQuery({
        queryKey: ['learner-dashboard'],
        queryFn: () => learnerService.getLearnerDashboard(),
    })

    const { data: assessmentHistory } = useQuery({
        queryKey: ['assessment-history'],
        queryFn: () => learnerService.getAssessmentHistory(),
        enabled: activeTab === 'history',
    })

    // Get enhanced progress data
    const { data: progressDashboard } = useQuery({
        queryKey: ['progress-dashboard', user?.id],
        queryFn: () => progressService.getLearnerProgressDashboard(user!.id),
        enabled: !!user?.id,
    })

    if (isLoading) {
        return (
            <div className="space-y-6">
                <div className="animate-pulse">
                    <div className="h-8 bg-gray-200 rounded w-1/3 mb-6"></div>
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
                        {[1, 2, 3].map((i) => (
                            <div key={i} className="bg-white rounded-lg shadow p-6">
                                <div className="h-4 bg-gray-200 rounded w-1/2 mb-2"></div>
                                <div className="h-8 bg-gray-200 rounded w-1/3"></div>
                            </div>
                        ))}
                    </div>
                </div>
            </div>
        )
    }

    if (!dashboardData) {
        return (
            <div className="text-center py-12">
                <h2 className="text-xl font-semibold text-gray-900 mb-2">
                    Dashboard not available
                </h2>
                <p className="text-gray-600">
                    Unable to load your learning dashboard.
                </p>
            </div>
        )
    }

    return (
        <div className="space-y-6">
            {/* Header with Notifications */}
            <div className="flex justify-between items-center">
                <div>
                    <h1 className="text-2xl font-bold text-gray-900">Learning Dashboard</h1>
                    <div className="text-sm text-gray-500">
                        Welcome back! Here's your learning progress.
                    </div>
                </div>
                <NotificationCenter />
            </div>

            {/* Enhanced overview stats */}
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 lg:gap-6">
                <div className="bg-white rounded-lg shadow p-4 lg:p-6">
                    <div className="flex items-center">
                        <div className="p-2 bg-blue-100 rounded-lg">
                            <svg className="w-5 h-5 lg:w-6 lg:h-6 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.746 0 3.332.477 4.5 1.253v13C19.832 18.477 18.246 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" />
                            </svg>
                        </div>
                        <div className="ml-3 lg:ml-4">
                            <div className="text-xs lg:text-sm font-medium text-gray-500">Modules Completed</div>
                            <div className="text-xl lg:text-2xl font-bold text-gray-900">
                                {dashboardData.overall_progress.modules_completed}
                                <span className="text-sm text-gray-500 font-normal">
                                    /{dashboardData.overall_progress.total_modules}
                                </span>
                            </div>
                        </div>
                    </div>
                </div>

                <div className="bg-white rounded-lg shadow p-4 lg:p-6">
                    <div className="flex items-center">
                        <div className="p-2 bg-green-100 rounded-lg">
                            <svg className="w-5 h-5 lg:w-6 lg:h-6 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                            </svg>
                        </div>
                        <div className="ml-3 lg:ml-4">
                            <div className="text-xs lg:text-sm font-medium text-gray-500">Average Score</div>
                            <div className="text-xl lg:text-2xl font-bold text-gray-900">
                                {Math.round(dashboardData.overall_progress.average_score)}%
                            </div>
                        </div>
                    </div>
                </div>

                <div className="bg-white rounded-lg shadow p-4 lg:p-6">
                    <div className="flex items-center">
                        <div className="p-2 bg-purple-100 rounded-lg">
                            <svg className="w-5 h-5 lg:w-6 lg:h-6 text-purple-600" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
                            </svg>
                        </div>
                        <div className="ml-3 lg:ml-4">
                            <div className="text-xs lg:text-sm font-medium text-gray-500">Time Spent</div>
                            <div className="text-xl lg:text-2xl font-bold text-gray-900">
                                {learnerService.formatDuration(dashboardData.overall_progress.total_time_spent)}
                            </div>
                        </div>
                    </div>
                </div>

                <div className="bg-white rounded-lg shadow p-4 lg:p-6">
                    <div className="flex items-center">
                        <div className="p-2 bg-orange-100 rounded-lg">
                            <svg className="w-5 h-5 lg:w-6 lg:h-6 text-orange-600" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6" />
                            </svg>
                        </div>
                        <div className="ml-3 lg:ml-4">
                            <div className="text-xs lg:text-sm font-medium text-gray-500">Completion Rate</div>
                            <div className="text-xl lg:text-2xl font-bold text-gray-900">
                                {Math.round((dashboardData.overall_progress.modules_completed / dashboardData.overall_progress.total_modules) * 100)}%
                            </div>
                        </div>
                    </div>
                </div>
            </div>

            {/* Tab navigation */}
            <div className="border-b border-gray-200">
                <nav className="-mb-px flex space-x-8">
                    <button
                        onClick={() => setActiveTab('overview')}
                        className={`py-2 px-1 border-b-2 font-medium text-sm ${activeTab === 'overview'
                            ? 'border-blue-500 text-blue-600'
                            : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                            }`}
                    >
                        My Modules
                    </button>
                    <button
                        onClick={() => setActiveTab('history')}
                        className={`py-2 px-1 border-b-2 font-medium text-sm ${activeTab === 'history'
                            ? 'border-blue-500 text-blue-600'
                            : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                            }`}
                    >
                        Assessment History
                    </button>
                </nav>
            </div>

            {/* Tab content */}
            {activeTab === 'overview' ? (
                <ModulesOverview modules={dashboardData.assigned_modules} />
            ) : (
                <AssessmentHistoryView history={assessmentHistory || []} />
            )}
        </div>
    )
}

interface ModulesOverviewProps {
    modules: Array<any>
}

function ModulesOverview({ modules }: ModulesOverviewProps) {
    if (modules.length === 0) {
        return (
            <div className="text-center py-12">
                <div className="mx-auto h-12 w-12 text-gray-400">
                    <svg fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.746 0 3.332.477 4.5 1.253v13C19.832 18.477 18.246 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" />
                    </svg>
                </div>
                <h3 className="mt-2 text-sm font-medium text-gray-900">No modules assigned</h3>
                <p className="mt-1 text-sm text-gray-500">
                    You don't have any learning modules assigned yet.
                </p>
            </div>
        )
    }

    return (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {modules.map((module) => (
                <Link
                    key={module.id}
                    to={`/learner/modules/${module.id}`}
                    className="block bg-white rounded-lg shadow hover:shadow-md transition-shadow duration-200"
                >
                    <div className="p-6">
                        <div className="flex items-start justify-between mb-3">
                            <h3 className="text-lg font-semibold text-gray-900 line-clamp-2">
                                {module.title}
                            </h3>
                            <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${learnerService.getProgressColor(module.progress.status)
                                }`}>
                                {module.progress.status === 'completed' ? 'Completed' :
                                    module.progress.status === 'in_progress' ? 'In Progress' : 'Not Started'}
                            </span>
                        </div>

                        {module.description && (
                            <p className="text-sm text-gray-600 mb-4 line-clamp-2">
                                {module.description}
                            </p>
                        )}

                        <div className="space-y-3">
                            <div>
                                <ProgressBar
                                    percentage={learnerService.calculateCompletionPercentage(module.progress)}
                                    status={learnerService.getProgressStatus(module.progress)}
                                    size="md"
                                />
                            </div>

                            <div className="flex justify-between text-sm text-gray-500">
                                <span>
                                    {module.progress.pages_completed} of {module.progress.total_pages} pages
                                </span>
                                <span>
                                    {learnerService.formatDuration(module.progress.time_spent_seconds)}
                                </span>
                            </div>
                        </div>
                    </div>
                </Link>
            ))}
        </div>
    )
}

interface AssessmentHistoryViewProps {
    history: AssessmentAttempt[]
}

function AssessmentHistoryView({ history }: AssessmentHistoryViewProps) {
    if (history.length === 0) {
        return (
            <div className="text-center py-12">
                <div className="mx-auto h-12 w-12 text-gray-400">
                    <svg fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v10a2 2 0 002 2h8a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
                    </svg>
                </div>
                <h3 className="mt-2 text-sm font-medium text-gray-900">No assessment history</h3>
                <p className="mt-1 text-sm text-gray-500">
                    You haven't taken any assessments yet.
                </p>
            </div>
        )
    }

    return (
        <div className="bg-white rounded-lg shadow overflow-hidden">
            <div className="px-6 py-4 border-b border-gray-200">
                <h3 className="text-lg font-medium text-gray-900">Assessment History</h3>
            </div>

            <div className="overflow-x-auto">
                <table className="min-w-full divide-y divide-gray-200">
                    <thead className="bg-gray-50">
                        <tr>
                            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                                Assessment
                            </th>
                            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                                Attempt
                            </th>
                            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                                Score
                            </th>
                            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                                Status
                            </th>
                            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                                Date
                            </th>
                            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                                Time
                            </th>
                        </tr>
                    </thead>
                    <tbody className="bg-white divide-y divide-gray-200">
                        {history.map((attempt) => (
                            <tr key={attempt.id} className="hover:bg-gray-50">
                                <td className="px-6 py-4 whitespace-nowrap">
                                    <div className="text-sm font-medium text-gray-900">
                                        Assessment {attempt.assessment_id.slice(-8)}
                                    </div>
                                </td>
                                <td className="px-6 py-4 whitespace-nowrap">
                                    <div className="text-sm text-gray-900">
                                        #{attempt.attempt_number}
                                    </div>
                                </td>
                                <td className="px-6 py-4 whitespace-nowrap">
                                    <div className={`text-sm font-medium ${attempt.score_percentage !== null && attempt.score_percentage !== undefined && attempt.score_percentage >= 70
                                        ? 'text-green-600'
                                        : 'text-red-600'
                                        }`}>
                                        {attempt.score_percentage !== null && attempt.score_percentage !== undefined
                                            ? `${Math.round(attempt.score_percentage)}%`
                                            : 'N/A'
                                        }
                                    </div>
                                </td>
                                <td className="px-6 py-4 whitespace-nowrap">
                                    <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${attempt.status === 'submitted'
                                        ? attempt.passed
                                            ? 'bg-green-100 text-green-800'
                                            : 'bg-red-100 text-red-800'
                                        : attempt.status === 'in_progress'
                                            ? 'bg-blue-100 text-blue-800'
                                            : 'bg-gray-100 text-gray-800'
                                        }`}>
                                        {attempt.status === 'submitted'
                                            ? (attempt.passed ? 'Passed' : 'Failed')
                                            : attempt.status === 'in_progress'
                                                ? 'In Progress'
                                                : 'Expired'
                                        }
                                    </span>
                                </td>
                                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                                    {new Date(attempt.started_at).toLocaleDateString()}
                                </td>
                                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                                    {learnerService.formatDuration(attempt.total_time_seconds)}
                                </td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>
        </div>
    )
}