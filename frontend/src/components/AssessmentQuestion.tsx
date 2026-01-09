import React, { useState, useEffect } from 'react'
import { useQuestionTimeTracking, useAssessmentTimeTracking } from '../hooks/useTimeTracking'

interface QuestionOption {
    id: string
    text: string
    isCorrect: boolean
}

interface AssessmentQuestionProps {
    attemptId: string
    questionId: string
    prompt: string
    options: QuestionOption[]
    selectedAnswer?: string
    onAnswerSelect: (questionId: string, optionId: string) => void
    showResult?: boolean
    isSubmitted?: boolean
}

const AssessmentQuestion: React.FC<AssessmentQuestionProps> = ({
    attemptId,
    questionId,
    prompt,
    options,
    selectedAnswer,
    onAnswerSelect,
    showResult = false,
    isSubmitted = false
}) => {
    const [timeSpent, setTimeSpent] = useState(0)

    // Enable question time tracking
    useQuestionTimeTracking(questionId, !isSubmitted)
    useAssessmentTimeTracking(attemptId)

    // Timer for display purposes
    useEffect(() => {
        if (isSubmitted) return

        const interval = setInterval(() => {
            setTimeSpent(prev => prev + 1)
        }, 1000)

        return () => clearInterval(interval)
    }, [isSubmitted])

    const formatTime = (seconds: number): string => {
        const mins = Math.floor(seconds / 60)
        const secs = seconds % 60
        return `${mins}:${secs.toString().padStart(2, '0')}`
    }

    const handleOptionSelect = (optionId: string) => {
        if (!isSubmitted) {
            onAnswerSelect(questionId, optionId)
        }
    }

    const getOptionClassName = (option: QuestionOption): string => {
        let baseClass = "p-4 border rounded-lg cursor-pointer transition-colors "

        if (isSubmitted) {
            baseClass += "cursor-not-allowed "
        }

        if (showResult) {
            if (option.isCorrect) {
                baseClass += "bg-green-100 border-green-300 text-green-800 "
            } else if (selectedAnswer === option.id && !option.isCorrect) {
                baseClass += "bg-red-100 border-red-300 text-red-800 "
            } else {
                baseClass += "bg-gray-50 border-gray-200 text-gray-600 "
            }
        } else {
            if (selectedAnswer === option.id) {
                baseClass += "bg-blue-100 border-blue-300 text-blue-800 "
            } else {
                baseClass += "bg-white border-gray-200 hover:bg-gray-50 "
            }
        }

        return baseClass
    }

    return (
        <div className="bg-white rounded-lg shadow-sm border p-6">
            {/* Question header */}
            <div className="flex justify-between items-start mb-4">
                <div className="flex-1">
                    <h3 className="text-lg font-medium text-gray-900 mb-2">
                        {prompt}
                    </h3>
                </div>
                <div className="ml-4 text-right">
                    <div className="text-sm text-gray-500">Time on question</div>
                    <div className="text-lg font-mono text-blue-600">
                        {formatTime(timeSpent)}
                    </div>
                </div>
            </div>

            {/* Time tracking indicator */}
            {!isSubmitted && (
                <div className="bg-yellow-50 border border-yellow-200 rounded-md p-2 mb-4">
                    <div className="flex items-center">
                        <div className="w-2 h-2 bg-orange-500 rounded-full animate-pulse mr-2"></div>
                        <span className="text-xs text-yellow-800">
                            Question time tracking active
                        </span>
                    </div>
                </div>
            )}

            {/* Options */}
            <div className="space-y-3">
                {options.map((option) => (
                    <div
                        key={option.id}
                        className={getOptionClassName(option)}
                        onClick={() => handleOptionSelect(option.id)}
                    >
                        <div className="flex items-center">
                            <div className="flex-shrink-0 mr-3">
                                <div className={`w-4 h-4 rounded-full border-2 ${selectedAnswer === option.id
                                    ? 'border-blue-500 bg-blue-500'
                                    : 'border-gray-300'
                                    }`}>
                                    {selectedAnswer === option.id && (
                                        <div className="w-2 h-2 bg-white rounded-full mx-auto mt-0.5"></div>
                                    )}
                                </div>
                            </div>
                            <div className="flex-1">
                                {option.text}
                            </div>
                            {showResult && option.isCorrect && (
                                <div className="flex-shrink-0 ml-2">
                                    <span className="text-green-600 font-medium">✓</span>
                                </div>
                            )}
                            {showResult && selectedAnswer === option.id && !option.isCorrect && (
                                <div className="flex-shrink-0 ml-2">
                                    <span className="text-red-600 font-medium">✗</span>
                                </div>
                            )}
                        </div>
                    </div>
                ))}
            </div>

            {/* Result feedback */}
            {showResult && (
                <div className="mt-4 p-3 rounded-md">
                    {selectedAnswer && options.find(o => o.id === selectedAnswer)?.isCorrect ? (
                        <div className="text-green-800 bg-green-50 p-3 rounded">
                            <strong>Correct!</strong> Well done.
                        </div>
                    ) : (
                        <div className="text-red-800 bg-red-50 p-3 rounded">
                            <strong>Incorrect.</strong> The correct answer is highlighted above.
                        </div>
                    )}
                </div>
            )}

            {/* Debug info (remove in production) */}
            {false && ( // Disabled for now
                <div className="mt-4 p-3 bg-gray-100 rounded-md text-sm">
                    <div>Question ID: {questionId}</div>
                    <div>Attempt ID: {attemptId}</div>
                    <div>Selected: {selectedAnswer || 'None'}</div>
                    <div>Time spent: {timeSpent}s</div>
                </div>
            )}
        </div>
    )
}

export default AssessmentQuestion