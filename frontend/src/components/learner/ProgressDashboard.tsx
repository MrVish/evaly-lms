/**
 * Enhanced progress dashboard with completion tracking
 * Requirements: 8.1, 8.2, 8.4, 8.5 - Progress tracking and visualization
 */

import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import progressService from '../../services/progressService'
import { ProgressBar, CircularProgress } from './ProgressBar'
import { NotificationCenter } from './NotificationCenter'
import { useAuth } from '../../contexts/AuthContext'

export function ProgressDashboard() {
    const { user } = useAuth()

    const { data: dashboardData, isLoading, error } = useQuery({
        queryKey: ['progress-dashboard', user?.id],
        queryFn: () => progressService.getLearnerProgressDashboard(user!.id),
        enabled: !!user?.id,
    })

    if (isLoading) {
        return <ProgressDashboardSkeleton />
    }

    if (error) {
        return (
            <div className="bg-red-50 border border-red-200 rounded-md p-4">
                <div className="flex">
                    <div className="flex-shrink-0">
                        <svg className="h-5 w-5 text-red-400" viewBox="0 0 20 20" fill="currentColor">
                            <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
                        </svg>
                    </div>
                    <div className="ml-3">
                        <h3 className="text-sm font-medium text-red-800">Error loading progress dashboard</h3>
                        <div className="mt-2 text-sm text-red-700">
                            {progressService.formatErrorMessage(error as Error)}
                        </div>
                    </div>
                </div>
            </div>
        )
    }

    if (!dashboardData) {
        return (
            <div className="text-center py-12">
                <h2 className="text-xl font-semibold text-gray-900 mb-2">No progress data available</h2>
                <p className="text-gray-600">Start learning to see your progress here.</p>
            </div>
        )
    }

    return (
        <div className="space-y-6">
            {/* Header with Notifications */}
            <div className="flex justify-between items-center">
                <div>
                    <h1 className="text-2xl font-bold text-gray-900">Learning Progress</h1>
                    <p className="text-gray-600">Track your learning journey and achievements</p>
                </div>
                <NotificationCenter />
            </div>

            {/* Overall Statistics */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
                <StatCard
                    title="Overall Progress"
                    value={`${Math.round(dashboardData.overall_stats.completion_rate)}%`}
                    subtitle={`${dashboardData.overall_stats.completed_modules} of ${dashboardData.overall_stats.total_modules} modules`}
                    icon="📊"
                    color="blue"
                />

                <StatCard
                    title="Time Invested"
                    value={progressService.formatDuration(dashboardData.overall_stats.total_time_spent)}
                    subtitle={dashboardData.overall_stats.average_completion_time
                        ? `Avg: ${progressService.formatDuration(dashboardData.overall_stats.average_completion_time)}`
                        : 'Keep learning!'
                    }
                    icon="⏱️"
                    color="green"
                />

                <StatCard
                    title="Active Modules"
                    value={dashboardData.overall_stats.in_progress_modules.toString()}
                    subtitle="Currently in progress"
                    icon="📚"
                    color="yellow"
                />

                <StatCard
                    title="Completed"
                    value={dashboardData.overall_stats.completed_modules.toString()}
                    subtitle="Modules finished"
                    icon="✅"
                    color="green"
                />
            </div>

            {/* Progress Overview */}
            <div className="bg-white rounded-lg shadow p-6">
                <div className="flex items-center justify-between mb-6">
                    <h2 className="text-lg font-semibold text-gray-900">Progress Overview</h2>
                    <div className="flex items-center space-x-4">
                        <CircularProgress
                            percentage={dashboardData.overall_stats.completion_rate}
                            status={dashboardData.overall_stats.completed_modules > 0 ? 'in_progress' : 'not_started'}
                            size={60}
                            strokeWidth={6}
                            showLabel={false}
                        />
                        <div className="text-right">
                            <div className="text-2xl font-bold text-gray-900">
                                {Math.round(dashboardData.overall_stats.completion_rate)}%
                            </div>
                            <div className="text-sm text-gray-500">Complete</div>
                        </div>
                    </div>
                </div>

                <div className="grid grid-cols-3 gap-4 text-center">
                    <div className="p-4 bg-gray-50 rounded-lg">
                        <div className="text-2xl font-bold text-gray-600">
                            {dashboardData.overall_stats.not_started_modules}
                        </div>
                        <div className="text-sm text-gray-500">Not Started</div>
                    </div>
                    <div className="p-4 bg-blue-50 rounded-lg">
                        <div className="text-2xl font-bold text-blue-600">
                            {dashboardData.overall_stats.in_progress_modules}
                        </div>
                        <div className="text-sm text-blue-600">In Progress</div>
                    </div>
                    <div className="p-4 bg-green-50 rounded-lg">
                        <div className="text-2xl font-bold text-green-600">
                            {dashboardData.overall_stats.completed_modules}
                        </div>
                        <div className="text-sm text-green-600">Completed</div>
                    </div>
                </div>
            </div>

            {/* Module Progress List */}
            <div className="bg-white rounded-lg shadow">
                <div className="px-6 py-4 border-b border-gray-200">
                    <h2 className="text-lg font-semibold text-gray-900">Module Progress</h2>
                </div>

                <div className="divide-y divide-gray-200">
                    {dashboardData.module_progress.length === 0 ? (
                        <div className="p-6 text-center text-gray-500">
                            <svg className="w-12 h-12 mx-auto text-gray-300 mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.746 0 3.332.477 4.5 1.253v13C19.832 18.477 18.246 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" />
                            </svg>
                            <p>No modules assigned yet</p>
                        </div>
                    ) : (
                        dashboardData.module_progress.map((moduleProgress) => (
                            <ModuleProgressItem
                                key={moduleProgress.module_id}
                                moduleProgress={moduleProgress}
                            />
                        ))
                    )}
                </div>
            </div>

            {/* Recent Notifications */}
            {dashboardData.recent_notifications.length > 0 && (
                <div className="bg-white rounded-lg shadow">
                    <div className="px-6 py-4 border-b border-gray-200">
                        <h2 className="text-lg font-semibold text-gray-900">Recent Achievements</h2>
                    </div>

                    <div className="p-6">
                        <div className="space-y-4">
                            {dashboardData.recent_notifications.slice(0, 3).map((notification) => (
                                <div key={notification.id} className="flex items-start space-x-3">
                                    <div className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${progressService.getNotificationColor(notification.notification_type)}`}>
                                        <span className="text-lg">
                                            {progressService.getNotificationIcon(notification.notification_type)}
                                        </span>
                                    </div>
                                    <div className="flex-1">
                                        <p className="text-sm font-medium text-gray-900">
                                            {notification.title}
                                        </p>
                                        <p className="text-sm text-gray-600">
                                            {notification.message}
                                        </p>
                                        <p className="text-xs text-gray-400 mt-1">
                                            {new Date(notification.created_at).toLocaleDateString()}
                                        </p>
                                    </div>
                                </div>
                            ))}
                        </div>
                    </div>
                </div>
            )}
        </div>
    )
}

interface StatCardProps {
    title: string
    value: string
    subtitle: string
    icon: string
    color: 'blue' | 'green' | 'yellow' | 'red'
}

function StatCard({ title, value, subtitle, icon, color }: StatCardProps) {
    const getColorClasses = () => {
        switch (color) {
            case 'blue': return 'bg-blue-100 text-blue-600'
            case 'green': return 'bg-green-100 text-green-600'
            case 'yellow': return 'bg-yellow-100 text-yellow-600'
            case 'red': return 'bg-red-100 text-red-600'
            default: return 'bg-gray-100 text-gray-600'
        }
    }

    return (
        <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center">
                <div className={`p-2 rounded-lg ${getColorClasses()}`}>
                    <span className="text-xl">{icon}</span>
                </div>
                <div className="ml-4">
                    <div className="text-sm font-medium text-gray-500">{title}</div>
                    <div className="text-2xl font-bold text-gray-900">{value}</div>
                    <div className="text-sm text-gray-600">{subtitle}</div>
                </div>
            </div>
        </div>
    )
}

interface ModuleProgressItemProps {
    moduleProgress: {
        module_id: string
        module_title: string
        completion_percentage: number
        status: string
        pages_completed: number
        total_pages: number
        time_spent_seconds: number
        last_accessed_at?: string
        completed_at?: string
    }
}

function ModuleProgressItem({ moduleProgress }: ModuleProgressItemProps) {
    return (
        <Link
            to={`/learner/modules/${moduleProgress.module_id}`}
            className="block p-6 hover:bg-gray-50 transition-colors"
        >
            <div className="flex items-center justify-between">
                <div className="flex-1">
                    <div className="flex items-center justify-between mb-2">
                        <h3 className="text-lg font-medium text-gray-900">
                            {moduleProgress.module_title}
                        </h3>
                        <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${progressService.getNotificationColor(moduleProgress.status)}`}>
                            {progressService.getStatusIcon(moduleProgress.status)} {moduleProgress.status.replace('_', ' ')}
                        </span>
                    </div>

                    <div className="mb-3">
                        <ProgressBar
                            percentage={moduleProgress.completion_percentage}
                            status={moduleProgress.status as any}
                            size="md"
                        />
                    </div>

                    <div className="flex items-center justify-between text-sm text-gray-500">
                        <span>
                            {moduleProgress.pages_completed} of {moduleProgress.total_pages} pages completed
                        </span>
                        <span>
                            {progressService.formatDuration(moduleProgress.time_spent_seconds)} spent
                        </span>
                    </div>

                    {moduleProgress.last_accessed_at && (
                        <div className="text-xs text-gray-400 mt-2">
                            Last accessed: {new Date(moduleProgress.last_accessed_at).toLocaleDateString()}
                        </div>
                    )}
                </div>

                <div className="ml-6">
                    <CircularProgress
                        percentage={moduleProgress.completion_percentage}
                        status={moduleProgress.status as any}
                        size={60}
                        strokeWidth={6}
                    />
                </div>
            </div>
        </Link>
    )
}

function ProgressDashboardSkeleton() {
    return (
        <div className="space-y-6">
            <div className="animate-pulse">
                <div className="h-8 bg-gray-200 rounded w-1/3 mb-2"></div>
                <div className="h-4 bg-gray-200 rounded w-1/2"></div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
                {[1, 2, 3, 4].map((i) => (
                    <div key={i} className="bg-white rounded-lg shadow p-6 animate-pulse">
                        <div className="flex items-center">
                            <div className="w-12 h-12 bg-gray-200 rounded-lg"></div>
                            <div className="ml-4 flex-1">
                                <div className="h-4 bg-gray-200 rounded w-3/4 mb-2"></div>
                                <div className="h-6 bg-gray-200 rounded w-1/2 mb-1"></div>
                                <div className="h-3 bg-gray-200 rounded w-2/3"></div>
                            </div>
                        </div>
                    </div>
                ))}
            </div>

            <div className="bg-white rounded-lg shadow p-6 animate-pulse">
                <div className="h-6 bg-gray-200 rounded w-1/4 mb-6"></div>
                <div className="space-y-4">
                    {[1, 2, 3].map((i) => (
                        <div key={i} className="flex items-center space-x-4">
                            <div className="w-16 h-16 bg-gray-200 rounded-full"></div>
                            <div className="flex-1">
                                <div className="h-4 bg-gray-200 rounded w-3/4 mb-2"></div>
                                <div className="h-2 bg-gray-200 rounded w-full mb-2"></div>
                                <div className="h-3 bg-gray-200 rounded w-1/2"></div>
                            </div>
                        </div>
                    ))}
                </div>
            </div>
        </div>
    )
}