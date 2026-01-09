/**
 * Module browser with progress indicators
 * Requirement 8.1: Display assigned modules with progress indicators
 */

import { Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import learnerService from '../../services/learnerService'
import { LearningModule, LearningProgress } from '../../types/learner'
import { ProgressBar } from './ProgressBar'

interface ModuleWithProgress extends LearningModule {
    progress: LearningProgress
}

export function ModuleBrowser() {
    const { data: modules, isLoading, error } = useQuery({
        queryKey: ['assigned-modules'],
        queryFn: () => learnerService.getAssignedModules(),
    })

    if (isLoading) {
        return (
            <div className="space-y-4">
                <div className="animate-pulse">
                    <div className="h-4 bg-gray-200 rounded w-1/4 mb-4"></div>
                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                        {[1, 2, 3].map((i) => (
                            <div key={i} className="bg-white rounded-lg shadow p-6">
                                <div className="h-4 bg-gray-200 rounded w-3/4 mb-2"></div>
                                <div className="h-3 bg-gray-200 rounded w-full mb-4"></div>
                                <div className="h-2 bg-gray-200 rounded w-full mb-2"></div>
                                <div className="h-3 bg-gray-200 rounded w-1/2"></div>
                            </div>
                        ))}
                    </div>
                </div>
            </div>
        )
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
                        <h3 className="text-sm font-medium text-red-800">
                            Error loading modules
                        </h3>
                        <div className="mt-2 text-sm text-red-700">
                            {error instanceof Error ? error.message : 'An unexpected error occurred'}
                        </div>
                        <div className="mt-3">
                            <button
                                onClick={() => window.location.reload()}
                                className="text-sm bg-red-100 text-red-800 px-3 py-1 rounded hover:bg-red-200 transition-colors"
                            >
                                Try Again
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        )
    }

    if (!modules || modules.length === 0) {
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
        <div className="space-y-6">
            <div className="flex justify-between items-center">
                <h2 className="text-2xl font-bold text-gray-900">My Learning Modules</h2>
                <div className="text-sm text-gray-500">
                    {modules.length} module{modules.length !== 1 ? 's' : ''} assigned
                </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {modules.map((module) => (
                    <ModuleCard key={module.id} module={module} />
                ))}
            </div>
        </div>
    )
}

interface ModuleCardProps {
    module: ModuleWithProgress
}

function ModuleCard({ module }: ModuleCardProps) {
    const progress = module.progress
    const completionPercentage = learnerService.calculateCompletionPercentage(progress)
    const status = learnerService.getProgressStatus(progress)
    const statusColor = learnerService.getProgressColor(status)

    const getStatusText = (status: string) => {
        switch (status) {
            case 'completed':
                return 'Completed'
            case 'in_progress':
                return 'In Progress'
            default:
                return 'Not Started'
        }
    }

    return (
        <Link
            to={`/learner/modules/${module.id}`}
            className="block bg-white rounded-lg shadow hover:shadow-md transition-shadow duration-200 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2"
            aria-label={`Open ${module.title} - ${getStatusText(status)}`}
        >
            <div className="p-6">
                <div className="flex items-start justify-between mb-3">
                    <h3 className="text-lg font-semibold text-gray-900 line-clamp-2">
                        {module.title}
                    </h3>
                    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${statusColor}`}>
                        {getStatusText(status)}
                    </span>
                </div>

                {module.description && (
                    <p className="text-sm text-gray-600 mb-4 line-clamp-2">
                        {module.description}
                    </p>
                )}

                <div className="space-y-3">
                    {/* Progress bar */}
                    <div>
                        <ProgressBar
                            percentage={completionPercentage}
                            status={status}
                            size="md"
                        />
                    </div>

                    {/* Stats */}
                    <div className="flex justify-between text-sm text-gray-500">
                        <span>
                            {progress.pages_completed} of {progress.total_pages} pages
                        </span>
                        <span>
                            {learnerService.formatDuration(progress.time_spent_seconds)}
                        </span>
                    </div>

                    {progress.last_accessed_at && (
                        <div className="text-xs text-gray-400">
                            Last accessed: {new Date(progress.last_accessed_at).toLocaleDateString()}
                        </div>
                    )}
                </div>
            </div>
        </Link>
    )
}