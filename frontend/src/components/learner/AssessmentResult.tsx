/**
 * Assessment result display component
 * Requirement 8.3: Display assessment results and allow return to module
 */

import { useLocation, useNavigate, useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import learnerService from '../../services/learnerService'
import { AttemptResult } from '../../types/learner'

export function AssessmentResult() {
    const { moduleId } = useParams<{ moduleId: string }>()
    const navigate = useNavigate()
    const location = useLocation()

    // Get result from navigation state or fetch from API
    const result = location.state?.result as AttemptResult

    const { data: assessment } = useQuery({
        queryKey: ['module-assessment', moduleId],
        queryFn: () => learnerService.getModuleAssessment(moduleId!),
        enabled: !!moduleId,
    })

    if (!result) {
        return (
            <div className="max-w-2xl mx-auto text-center py-12">
                <h2 className="text-xl font-semibold text-gray-900 mb-2">
                    Result not available
                </h2>
                <p className="text-gray-600 mb-4">
                    Unable to load assessment result.
                </p>
                <button
                    onClick={() => navigate(`/learner/modules/${moduleId}`)}
                    className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
                >
                    Return to Module
                </button>
            </div>
        )
    }

    const passed = result.passed
    const scoreColor = passed ? 'text-green-600' : 'text-red-600'
    const bgColor = passed ? 'bg-green-50 border-green-200' : 'bg-red-50 border-red-200'

    return (
        <div className="max-w-2xl mx-auto space-y-6">
            {/* Result header */}
            <div className={`rounded-lg border p-6 ${bgColor}`}>
                <div className="text-center">
                    <div className={`mx-auto w-16 h-16 rounded-full flex items-center justify-center mb-4 ${passed ? 'bg-green-100' : 'bg-red-100'
                        }`}>
                        {passed ? (
                            <svg className="w-8 h-8 text-green-600" fill="currentColor" viewBox="0 0 20 20">
                                <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                            </svg>
                        ) : (
                            <svg className="w-8 h-8 text-red-600" fill="currentColor" viewBox="0 0 20 20">
                                <path fillRule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clipRule="evenodd" />
                            </svg>
                        )}
                    </div>

                    <h1 className="text-2xl font-bold text-gray-900 mb-2">
                        Assessment {passed ? 'Passed' : 'Failed'}
                    </h1>

                    <div className={`text-4xl font-bold mb-2 ${scoreColor}`}>
                        {Math.round(result.score_percentage)}%
                    </div>

                    <p className="text-gray-600">
                        {passed
                            ? 'Congratulations! You have successfully completed this assessment.'
                            : `You need ${assessment?.pass_percentage || 70}% to pass. You can try again.`
                        }
                    </p>
                </div>
            </div>

            {/* Detailed results */}
            <div className="bg-white rounded-lg shadow p-6">
                <h2 className="text-lg font-semibold text-gray-900 mb-4">
                    Assessment Details
                </h2>

                <div className="grid grid-cols-2 gap-6">
                    <div className="space-y-4">
                        <div>
                            <div className="text-sm font-medium text-gray-500">Score</div>
                            <div className={`text-2xl font-bold ${scoreColor}`}>
                                {Math.round(result.score_percentage)}%
                            </div>
                        </div>

                        <div>
                            <div className="text-sm font-medium text-gray-500">Correct Answers</div>
                            <div className="text-lg font-semibold text-gray-900">
                                {result.correct_answers} of {result.total_questions}
                            </div>
                        </div>
                    </div>

                    <div className="space-y-4">
                        <div>
                            <div className="text-sm font-medium text-gray-500">Time Taken</div>
                            <div className="text-lg font-semibold text-gray-900">
                                {learnerService.formatDuration(result.total_time_seconds)}
                            </div>
                        </div>

                        <div>
                            <div className="text-sm font-medium text-gray-500">Completed At</div>
                            <div className="text-lg font-semibold text-gray-900">
                                {new Date(result.submitted_at).toLocaleString()}
                            </div>
                        </div>
                    </div>
                </div>

                {/* Pass/Fail indicator */}
                <div className="mt-6 pt-6 border-t border-gray-200">
                    <div className="flex items-center justify-between">
                        <div>
                            <div className="text-sm font-medium text-gray-500">
                                Passing Score Required
                            </div>
                            <div className="text-lg font-semibold text-gray-900">
                                {assessment?.pass_percentage || 70}%
                            </div>
                        </div>

                        <div className={`px-4 py-2 rounded-full text-sm font-medium ${passed
                                ? 'bg-green-100 text-green-800'
                                : 'bg-red-100 text-red-800'
                            }`}>
                            {passed ? 'PASSED' : 'FAILED'}
                        </div>
                    </div>
                </div>
            </div>

            {/* Action buttons */}
            <div className="flex justify-center space-x-4">
                <button
                    onClick={() => navigate(`/learner/modules/${moduleId}`)}
                    className="px-6 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50"
                >
                    Return to Module
                </button>

                {!passed && assessment && (
                    <button
                        onClick={() => navigate(`/learner/modules/${moduleId}/assessment`)}
                        className="px-6 py-2 text-sm font-medium text-white bg-blue-600 border border-transparent rounded-md hover:bg-blue-700"
                    >
                        Try Again
                    </button>
                )}

                <button
                    onClick={() => navigate('/learner')}
                    className="px-6 py-2 text-sm font-medium text-white bg-green-600 border border-transparent rounded-md hover:bg-green-700"
                >
                    Back to Dashboard
                </button>
            </div>
        </div>
    )
}