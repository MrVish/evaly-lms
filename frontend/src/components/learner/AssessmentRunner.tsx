/**
 * Assessment runner with timer and question navigation
 * Requirement 8.3: Build assessment runner with timer and question navigation
 */

import { useState, useEffect, useCallback } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import learnerService from '../../services/learnerService'
import { useQuestionTimeTracking, useAssessmentTimeTracking } from '../../hooks/useTimeTracking'
import { AttemptResult } from '../../types/learner'

export function AssessmentRunner() {
    const { moduleId, attemptId } = useParams<{ moduleId: string; attemptId?: string }>()
    const navigate = useNavigate()
    const queryClient = useQueryClient()

    const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0)
    const [timeRemaining, setTimeRemaining] = useState<number | null>(null)
    const [isSubmitting, setIsSubmitting] = useState(false)

    // Get or start assessment session
    const { data: session, isLoading } = useQuery({
        queryKey: ['assessment-session', attemptId],
        queryFn: async () => {
            if (attemptId) {
                return learnerService.getAssessmentSession(attemptId)
            } else if (moduleId) {
                // Check eligibility and start new attempt
                const assessment = await learnerService.getModuleAssessment(moduleId)
                if (!assessment) throw new Error('No assessment found for this module')

                const eligibility = await learnerService.checkAssessmentEligibility(assessment.id)
                if (!eligibility.eligible) {
                    throw new Error(eligibility.reason || 'Not eligible to take assessment')
                }

                return learnerService.startAssessmentAttempt(assessment.id)
            }
            throw new Error('Invalid assessment parameters')
        },
        enabled: !!attemptId || !!moduleId,
    })

    // Initialize time tracking for current question
    const currentQuestion = session?.questions[currentQuestionIndex]
    useQuestionTimeTracking(currentQuestion?.id || '', !!currentQuestion)
    useAssessmentTimeTracking(session?.attempt_id || '')

    // Timer countdown
    useEffect(() => {
        if (session?.time_limit_seconds) {
            const startTime = new Date(session.started_at).getTime()
            const timeLimit = session.time_limit_seconds * 1000

            const updateTimer = () => {
                const now = Date.now()
                const elapsed = now - startTime
                const remaining = Math.max(0, timeLimit - elapsed)

                setTimeRemaining(Math.floor(remaining / 1000))

                if (remaining <= 0) {
                    handleAutoSubmit()
                }
            }

            updateTimer()
            const interval = setInterval(updateTimer, 1000)

            return () => clearInterval(interval)
        }
    }, [session])

    // Keyboard navigation
    useEffect(() => {
        const handleKeyDown = (event: KeyboardEvent) => {
            if (!session) return

            // Number keys 1-9 for quick question navigation
            if (event.key >= '1' && event.key <= '9') {
                const questionIndex = parseInt(event.key) - 1
                if (questionIndex < session.questions.length) {
                    event.preventDefault()
                    setCurrentQuestionIndex(questionIndex)
                }
            }
            // Arrow keys for navigation
            else if (event.key === 'ArrowLeft' && currentQuestionIndex > 0) {
                event.preventDefault()
                setCurrentQuestionIndex(currentQuestionIndex - 1)
            } else if (event.key === 'ArrowRight' && currentQuestionIndex < session.questions.length - 1) {
                event.preventDefault()
                setCurrentQuestionIndex(currentQuestionIndex + 1)
            }
        }

        window.addEventListener('keydown', handleKeyDown)
        return () => window.removeEventListener('keydown', handleKeyDown)
    }, [currentQuestionIndex, session])

    // Answer submission mutation
    const submitAnswerMutation = useMutation({
        mutationFn: ({ questionId, selectedOptions }: { questionId: string; selectedOptions: string[] }) =>
            learnerService.submitAnswer(session!.attempt_id, questionId, selectedOptions),
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ['assessment-session', session?.attempt_id] })
        },
    })

    // Assessment submission mutation
    const submitAssessmentMutation = useMutation({
        mutationFn: () => learnerService.submitAssessment(session!.attempt_id),
        onSuccess: (result: AttemptResult) => {
            navigate(`/learner/modules/${moduleId}/assessment/result`, {
                state: { result }
            })
        },
    })

    const handleAnswerSelect = useCallback((optionId: string) => {
        if (!currentQuestion || !session) return

        const updatedQuestions = [...session.questions]
        const question = updatedQuestions[currentQuestionIndex]

        // For single choice questions, replace selection
        if (question.type === 'mcq_single') {
            question.selected_options = [optionId]
        } else {
            // For multiple choice, toggle selection
            const isSelected = question.selected_options.includes(optionId)
            if (isSelected) {
                question.selected_options = question.selected_options.filter(id => id !== optionId)
            } else {
                question.selected_options.push(optionId)
            }
        }

        question.answered = question.selected_options.length > 0

        // Submit answer to backend
        if (question.answered) {
            submitAnswerMutation.mutate({
                questionId: question.id,
                selectedOptions: question.selected_options,
            })
        }
    }, [currentQuestion, session, currentQuestionIndex, submitAnswerMutation])

    const handleQuestionNavigation = (direction: 'prev' | 'next') => {
        if (!session) return

        const newIndex = direction === 'next'
            ? Math.min(currentQuestionIndex + 1, session.questions.length - 1)
            : Math.max(currentQuestionIndex - 1, 0)

        setCurrentQuestionIndex(newIndex)
    }

    const handleQuestionSelect = (index: number) => {
        setCurrentQuestionIndex(index)
    }

    const handleSubmitAssessment = () => {
        if (!session) return

        const unansweredCount = session.questions.filter(q => !q.answered).length

        if (unansweredCount > 0) {
            const confirmed = window.confirm(
                `You have ${unansweredCount} unanswered question(s). Are you sure you want to submit?`
            )
            if (!confirmed) return
        }

        setIsSubmitting(true)
        submitAssessmentMutation.mutate()
    }

    const handleAutoSubmit = () => {
        if (session && !isSubmitting) {
            setIsSubmitting(true)
            submitAssessmentMutation.mutate()
        }
    }

    const formatTime = (seconds: number): string => {
        const minutes = Math.floor(seconds / 60)
        const remainingSeconds = seconds % 60
        return `${minutes}:${remainingSeconds.toString().padStart(2, '0')}`
    }

    if (isLoading) {
        return (
            <div className="max-w-4xl mx-auto">
                <div className="animate-pulse">
                    <div className="bg-white rounded-lg shadow p-8">
                        <div className="h-8 bg-gray-200 rounded w-1/2 mb-6"></div>
                        <div className="space-y-4">
                            <div className="h-4 bg-gray-200 rounded w-full"></div>
                            <div className="h-4 bg-gray-200 rounded w-3/4"></div>
                            <div className="space-y-2 mt-6">
                                {[1, 2, 3, 4].map((i) => (
                                    <div key={i} className="h-10 bg-gray-200 rounded"></div>
                                ))}
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        )
    }

    if (!session) {
        return (
            <div className="max-w-4xl mx-auto text-center py-12">
                <h2 className="text-xl font-semibold text-gray-900 mb-2">
                    Assessment not available
                </h2>
                <p className="text-gray-600 mb-4">
                    Unable to load the assessment session.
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

    const answeredCount = session.questions.filter(q => q.answered).length
    const progressPercentage = (answeredCount / session.questions.length) * 100

    return (
        <div className="max-w-4xl mx-auto space-y-6">
            {/* Assessment header */}
            <div className="bg-white rounded-lg shadow p-6">
                <div className="flex justify-between items-start mb-4">
                    <div>
                        <h1 className="text-2xl font-bold text-gray-900">
                            {session.assessment_title}
                        </h1>
                        <p className="text-gray-600">
                            Attempt {session.attempt_number} of {session.max_attempts}
                        </p>
                    </div>

                    {timeRemaining !== null && (
                        <div className={`text-right ${timeRemaining < 300 ? 'text-red-600' : 'text-gray-600'}`}>
                            <div className="text-sm font-medium">Time Remaining</div>
                            <div className="text-2xl font-bold">{formatTime(timeRemaining)}</div>
                        </div>
                    )}
                </div>

                {/* Progress indicator */}
                <div className="space-y-2">
                    <div className="flex justify-between text-sm text-gray-600">
                        <span>Progress</span>
                        <span>{answeredCount} of {session.questions.length} answered</span>
                    </div>
                    <div className="w-full bg-gray-200 rounded-full h-2">
                        <div
                            className="bg-blue-600 h-2 rounded-full transition-all duration-300"
                            style={{ width: `${progressPercentage}%` }}
                        ></div>
                    </div>
                </div>
            </div>

            <div className="flex gap-6">
                {/* Question navigation */}
                <div className="w-64 bg-white rounded-lg shadow p-4">
                    <h3 className="font-semibold text-gray-900 mb-3">Questions</h3>
                    <div className="grid grid-cols-5 gap-2">
                        {session.questions.map((question, index) => (
                            <button
                                key={question.id}
                                onClick={() => handleQuestionSelect(index)}
                                className={`w-10 h-10 rounded text-sm font-medium transition-colors focus:outline-none focus:ring-2 focus:ring-blue-500 ${index === currentQuestionIndex
                                    ? 'bg-blue-600 text-white'
                                    : question.answered
                                        ? 'bg-green-100 text-green-700 hover:bg-green-200'
                                        : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                                    }`}
                                aria-label={`Question ${index + 1}${question.answered ? ' (answered)' : ' (unanswered)'}`}
                                aria-current={index === currentQuestionIndex ? 'step' : undefined}
                            >
                                {index + 1}
                            </button>
                        ))}
                    </div>

                    {/* Keyboard shortcuts help */}
                    <div className="mt-4 pt-4 border-t border-gray-200">
                        <h4 className="text-xs font-medium text-gray-500 mb-2">Keyboard Shortcuts</h4>
                        <div className="text-xs text-gray-400 space-y-1">
                            <div>1-9: Jump to question</div>
                            <div>← →: Navigate questions</div>
                        </div>
                    </div>
                </div>

                {/* Question content */}
                <div className="flex-1 space-y-6">
                    <div className="bg-white rounded-lg shadow p-6">
                        <div className="mb-4">
                            <div className="text-sm text-gray-500 mb-2">
                                Question {currentQuestionIndex + 1} of {session.questions.length}
                            </div>
                            <h2 className="text-lg font-medium text-gray-900">
                                {currentQuestion?.prompt}
                            </h2>
                        </div>

                        <div className="space-y-3">
                            {currentQuestion?.options.map((option) => (
                                <label
                                    key={option.id}
                                    className={`flex items-center p-4 border rounded-lg cursor-pointer transition-colors ${currentQuestion.selected_options.includes(option.id)
                                        ? 'border-blue-500 bg-blue-50'
                                        : 'border-gray-200 hover:bg-gray-50'
                                        }`}
                                >
                                    <input
                                        type={currentQuestion.type === 'mcq_single' ? 'radio' : 'checkbox'}
                                        name={`question-${currentQuestion.id}`}
                                        checked={currentQuestion.selected_options.includes(option.id)}
                                        onChange={() => handleAnswerSelect(option.id)}
                                        className="mr-3"
                                    />
                                    <span className="text-gray-900">{option.option_text}</span>
                                </label>
                            ))}
                        </div>
                    </div>

                    {/* Navigation controls */}
                    <div className="flex justify-between items-center">
                        <button
                            onClick={() => handleQuestionNavigation('prev')}
                            disabled={currentQuestionIndex === 0}
                            className="flex items-center px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
                        >
                            <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
                            </svg>
                            Previous
                        </button>

                        <div className="flex gap-3">
                            {currentQuestionIndex === session.questions.length - 1 ? (
                                <button
                                    onClick={handleSubmitAssessment}
                                    disabled={isSubmitting}
                                    className="flex items-center px-6 py-2 text-sm font-medium text-white bg-green-600 border border-transparent rounded-md hover:bg-green-700 disabled:opacity-50"
                                >
                                    {isSubmitting ? 'Submitting...' : 'Submit Assessment'}
                                </button>
                            ) : (
                                <button
                                    onClick={() => handleQuestionNavigation('next')}
                                    className="flex items-center px-4 py-2 text-sm font-medium text-white bg-blue-600 border border-transparent rounded-md hover:bg-blue-700"
                                >
                                    Next
                                    <svg className="w-4 h-4 ml-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                                    </svg>
                                </button>
                            )}
                        </div>
                    </div>
                </div>
            </div>
        </div>
    )
}