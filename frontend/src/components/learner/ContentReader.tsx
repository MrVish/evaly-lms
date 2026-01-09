/**
 * Content reader with navigation and progress tracking
 * Requirements: 8.2, 8.3 - Content reader with navigation and progress tracking
 */

import { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import learnerService from '../../services/learnerService'
import trainingSessionService from '../../services/trainingSessionService'
import { usePageTimeTracking, useLearningSession } from '../../hooks/useTimeTracking'

export function ContentReader() {
    const { moduleId } = useParams<{ moduleId: string }>()
    const navigate = useNavigate()
    const [currentPageIndex, setCurrentPageIndex] = useState(0)
    const [sessionStarted, setSessionStarted] = useState(false)

    const { data: moduleContent, isLoading: contentLoading } = useQuery({
        queryKey: ['module-content', moduleId],
        queryFn: () => learnerService.getModuleContent(moduleId!),
        enabled: !!moduleId,
    })

    const { data: progress } = useQuery({
        queryKey: ['module-progress', moduleId],
        queryFn: () => trainingSessionService.getModuleProgress(moduleId!),
        enabled: !!moduleId,
    })

    // Initialize learning session
    useEffect(() => {
        if (moduleId && !sessionStarted) {
            console.log('🚀 Initializing training session for module:', moduleId)

            const initializeSession = async () => {
                try {
                    // Try to get existing session first
                    let session = await trainingSessionService.getCurrentSession(moduleId)

                    if (!session) {
                        // Start new session
                        session = await trainingSessionService.startSession(moduleId)
                    }

                    console.log('✅ Training session initialized:', session)
                    setSessionStarted(true)
                } catch (error) {
                    console.error('❌ Failed to initialize training session:', error)
                    // Don't set sessionStarted to true if initialization fails
                }
            }

            initializeSession()
        }
    }, [moduleId, sessionStarted])

    // Track page time when page changes
    useEffect(() => {
        if (sessionStarted && moduleContent?.pages[currentPageIndex] && trainingSessionService.getCurrentSessionInfo()) {
            const currentPage = moduleContent.pages[currentPageIndex]
            console.log('📄 Starting page tracking for:', currentPage.title)

            trainingSessionService.startPageTracking(currentPage.id)

            return () => {
                console.log('📄 Stopping page tracking for:', currentPage.title)
                trainingSessionService.stopPageTracking(currentPage.id)
            }
        }
    }, [currentPageIndex, moduleContent, sessionStarted])

    // Cleanup session on unmount
    useEffect(() => {
        return () => {
            if (sessionStarted && trainingSessionService.getCurrentSessionInfo()) {
                console.log('🏁 Cleaning up training session')
                // Don't end session on unmount, just stop page tracking
                const currentPage = moduleContent?.pages[currentPageIndex]
                if (currentPage) {
                    trainingSessionService.stopPageTracking(currentPage.id)
                }
            }
        }
    }, [sessionStarted, moduleContent, currentPageIndex])

    // Keyboard navigation
    useEffect(() => {
        const handleKeyDown = (event: KeyboardEvent) => {
            if (!moduleContent) return

            if (event.key === 'ArrowLeft' && currentPageIndex > 0) {
                event.preventDefault()
                setCurrentPageIndex(currentPageIndex - 1)
            } else if (event.key === 'ArrowRight' && currentPageIndex < moduleContent.pages.length - 1) {
                event.preventDefault()
                setCurrentPageIndex(currentPageIndex + 1)
            }
        }

        window.addEventListener('keydown', handleKeyDown)
        return () => window.removeEventListener('keydown', handleKeyDown)
    }, [currentPageIndex, moduleContent])

    const handlePageNavigation = (direction: 'prev' | 'next') => {
        if (!moduleContent) return

        // Stop tracking current page before navigation
        const currentPage = moduleContent.pages[currentPageIndex]
        if (currentPage && sessionStarted) {
            trainingSessionService.stopPageTracking(currentPage.id)
        }

        const newIndex = direction === 'next'
            ? Math.min(currentPageIndex + 1, moduleContent.pages.length - 1)
            : Math.max(currentPageIndex - 1, 0)

        setCurrentPageIndex(newIndex)
    }

    const handlePageSelect = (index: number) => {
        if (!moduleContent) return

        // Stop tracking current page before navigation
        const currentPage = moduleContent.pages[currentPageIndex]
        if (currentPage && sessionStarted) {
            trainingSessionService.stopPageTracking(currentPage.id)
        }

        setCurrentPageIndex(index)
    }

    if (contentLoading) {
        return (
            <div className="max-w-4xl mx-auto">
                <div className="animate-pulse">
                    <div className="h-8 bg-gray-200 rounded w-1/2 mb-6"></div>
                    <div className="bg-white rounded-lg shadow p-8">
                        <div className="space-y-4">
                            <div className="h-4 bg-gray-200 rounded w-full"></div>
                            <div className="h-4 bg-gray-200 rounded w-5/6"></div>
                            <div className="h-4 bg-gray-200 rounded w-4/6"></div>
                        </div>
                    </div>
                </div>
            </div>
        )
    }

    if (!moduleContent || !moduleContent.pages.length) {
        return (
            <div className="max-w-4xl mx-auto text-center py-12">
                <h2 className="text-xl font-semibold text-gray-900 mb-2">
                    Module content not available
                </h2>
                <p className="text-gray-600">
                    This module doesn't have any published content yet.
                </p>
            </div>
        )
    }

    const isLastPage = currentPageIndex === moduleContent.pages.length - 1
    const completionPercentage = progress
        ? learnerService.calculateCompletionPercentage(progress)
        : 0

    return (
        <div className="max-w-4xl mx-auto space-y-6">
            {/* Header with progress */}
            <div className="bg-white rounded-lg shadow p-6">
                <div className="flex justify-between items-start mb-4">
                    <div>
                        <h1 className="text-2xl font-bold text-gray-900">
                            {moduleContent.module.title}
                        </h1>
                        {moduleContent.module.description && (
                            <p className="text-gray-600 mt-1">
                                {moduleContent.module.description}
                            </p>
                        )}
                    </div>
                    <button
                        onClick={() => navigate('/learner')}
                        className="text-gray-500 hover:text-gray-700"
                    >
                        <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                        </svg>
                    </button>
                </div>

                {/* Progress indicator */}
                <div className="space-y-2">
                    <div className="flex justify-between text-sm text-gray-600">
                        <span>Overall Progress</span>
                        <span>{completionPercentage}%</span>
                    </div>
                    <div className="w-full bg-gray-200 rounded-full h-2">
                        <div
                            className="bg-blue-600 h-2 rounded-full transition-all duration-300"
                            style={{ width: `${completionPercentage}%` }}
                        ></div>
                    </div>
                </div>
            </div>

            {/* Page navigation sidebar */}
            <div className="flex gap-6">
                <div className="w-64 bg-white rounded-lg shadow p-4">
                    <h3 className="font-semibold text-gray-900 mb-3">Pages</h3>
                    <nav className="space-y-1">
                        {moduleContent.pages.map((page, index) => (
                            <button
                                key={page.id}
                                onClick={() => handlePageSelect(index)}
                                className={`w-full text-left px-3 py-2 rounded text-sm transition-colors focus:outline-none focus:ring-2 focus:ring-blue-500 ${index === currentPageIndex
                                    ? 'bg-blue-100 text-blue-700 font-medium'
                                    : 'text-gray-600 hover:bg-gray-100'
                                    }`}
                                aria-current={index === currentPageIndex ? 'page' : undefined}
                            >
                                <div className="flex items-center justify-between">
                                    <span className="truncate">{page.title}</span>
                                    {progress && index < progress.pages_completed && (
                                        <svg className="w-4 h-4 text-green-500 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20" aria-label="Completed">
                                            <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                                        </svg>
                                    )}
                                </div>
                            </button>
                        ))}
                    </nav>
                </div>

                {/* Main content area */}
                <div className="flex-1 space-y-6">
                    {/* Current page content */}
                    <div className="bg-white rounded-lg shadow">
                        <div className="p-6 border-b border-gray-200">
                            <h2 className="text-xl font-semibold text-gray-900">
                                {moduleContent.pages[currentPageIndex]?.title}
                            </h2>
                            <div className="text-sm text-gray-500 mt-1">
                                Page {currentPageIndex + 1} of {moduleContent.pages.length}
                            </div>
                        </div>

                        <div className="p-6">
                            <PageContent content={moduleContent.pages[currentPageIndex]?.content_json} />
                        </div>
                    </div>

                    {/* Navigation controls */}
                    <div className="flex justify-between items-center">
                        <button
                            onClick={() => handlePageNavigation('prev')}
                            disabled={currentPageIndex === 0}
                            className="flex items-center px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
                        >
                            <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
                            </svg>
                            Previous
                        </button>

                        {isLastPage ? (
                            <AssessmentButton moduleId={moduleId!} />
                        ) : (
                            <button
                                onClick={() => handlePageNavigation('next')}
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
    )
}

interface PageContentProps {
    content?: Record<string, any>
}

function PageContent({ content }: PageContentProps) {
    if (!content) {
        return (
            <div className="text-gray-500 italic">
                No content available for this page.
            </div>
        )
    }

    // Simple content renderer - in a real app, you'd use a proper rich text renderer
    // like TipTap or similar that matches your content_json format
    return (
        <div className="prose max-w-none">
            <div dangerouslySetInnerHTML={{ __html: renderContent(content) }} />
        </div>
    )
}

function renderContent(content: Record<string, any>): string {
    // Basic content rendering - this would be more sophisticated in a real implementation
    if (content.type === 'doc' && content.content) {
        return content.content.map((node: any) => renderNode(node)).join('')
    }
    return '<p>Content format not supported</p>'
}

function renderNode(node: Record<string, any>): string {
    switch (node.type) {
        case 'paragraph':
            const text = node.content?.map((textNode: any) => textNode.text || '').join('') || ''
            return `<p>${text}</p>`
        case 'heading':
            const level = node.attrs?.level || 1
            const headingText = node.content?.map((textNode: any) => textNode.text || '').join('') || ''
            return `<h${level}>${headingText}</h${level}>`
        case 'bulletList':
            const listItems = node.content?.map((item: any) => renderNode(item)).join('') || ''
            return `<ul>${listItems}</ul>`
        case 'listItem':
            const itemContent = node.content?.map((child: any) => renderNode(child)).join('') || ''
            return `<li>${itemContent}</li>`
        default:
            return ''
    }
}

interface AssessmentButtonProps {
    moduleId: string
}

function AssessmentButton({ moduleId }: AssessmentButtonProps) {
    const navigate = useNavigate()
    const { data: assessment } = useQuery({
        queryKey: ['module-assessment', moduleId],
        queryFn: () => learnerService.getModuleAssessment(moduleId),
    })

    if (!assessment) {
        return (
            <button
                onClick={() => navigate('/learner')}
                className="flex items-center px-4 py-2 text-sm font-medium text-white bg-green-600 border border-transparent rounded-md hover:bg-green-700"
            >
                Complete Module
                <svg className="w-4 h-4 ml-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                </svg>
            </button>
        )
    }

    return (
        <button
            onClick={() => navigate(`/learner/modules/${moduleId}/assessment`)}
            className="flex items-center px-4 py-2 text-sm font-medium text-white bg-blue-600 border border-transparent rounded-md hover:bg-blue-700"
        >
            Take Assessment
            <svg className="w-4 h-4 ml-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
            </svg>
        </button>
    )
}