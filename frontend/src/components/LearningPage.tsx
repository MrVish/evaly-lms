import React, { useEffect, useState } from 'react'
import { usePageTimeTracking, useLearningSession } from '../hooks/useTimeTracking'

interface LearningPageProps {
    moduleVersionId: string
    pageVersionId: string
    content: string
    title: string
    onComplete?: () => void
}

const LearningPage: React.FC<LearningPageProps> = ({
    moduleVersionId,
    pageVersionId,
    content,
    title,
    onComplete
}) => {
    const [isCompleted, setIsCompleted] = useState(false)
    const { sessionId, startSession, completeSession } = useLearningSession(moduleVersionId)

    // Enable page time tracking
    usePageTimeTracking(pageVersionId, true)

    useEffect(() => {
        // Start learning session when component mounts
        if (!sessionId) {
            startSession()
        }
    }, [sessionId, startSession])

    const handleMarkComplete = async () => {
        setIsCompleted(true)

        // Complete the learning session
        await completeSession()

        if (onComplete) {
            onComplete()
        }
    }

    return (
        <div className="max-w-4xl mx-auto p-6">
            {/* Header */}
            <div className="mb-6">
                <h1 className="text-3xl font-bold text-gray-900 mb-2">{title}</h1>
                {sessionId && (
                    <div className="text-sm text-gray-500">
                        Session ID: {sessionId}
                    </div>
                )}
            </div>

            {/* Time tracking indicator */}
            <div className="bg-blue-50 border border-blue-200 rounded-md p-3 mb-6">
                <div className="flex items-center">
                    <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse mr-2"></div>
                    <span className="text-sm text-blue-800">
                        Time tracking is active - your learning progress is being recorded
                    </span>
                </div>
            </div>

            {/* Content */}
            <div className="bg-white rounded-lg shadow-sm border p-6 mb-6">
                <div
                    className="prose max-w-none"
                    dangerouslySetInnerHTML={{ __html: content }}
                />
            </div>

            {/* Actions */}
            <div className="flex justify-between items-center">
                <div className="text-sm text-gray-500">
                    Page: {pageVersionId}
                </div>

                <button
                    onClick={handleMarkComplete}
                    disabled={isCompleted}
                    className={`px-6 py-2 rounded-md font-medium ${isCompleted
                        ? 'bg-green-100 text-green-800 cursor-not-allowed'
                        : 'bg-blue-600 text-white hover:bg-blue-700'
                        }`}
                >
                    {isCompleted ? 'Completed ✓' : 'Mark as Complete'}
                </button>
            </div>

            {/* Debug info (remove in production) */}
            {false && ( // Disabled for now
                <div className="mt-8 p-4 bg-gray-100 rounded-md">
                    <h3 className="font-medium mb-2">Debug Info:</h3>
                    <div className="text-sm space-y-1">
                        <div>Module Version ID: {moduleVersionId}</div>
                        <div>Page Version ID: {pageVersionId}</div>
                        <div>Session ID: {sessionId || 'Not started'}</div>
                        <div>Page Completed: {isCompleted ? 'Yes' : 'No'}</div>
                    </div>
                </div>
            )}
        </div>
    )
}

export default LearningPage