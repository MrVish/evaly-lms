/**
 * Content Preview Component - Preview modules before publishing
 * Requirements: 1.3
 */

import React, { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import authoringService from '../../services/authoringService'
import { ModulePreview } from '../../types/authoring'

interface ContentPreviewProps {
    moduleId?: string
}

const ContentPreview: React.FC<ContentPreviewProps> = ({ moduleId }) => {
    const navigate = useNavigate()
    const params = useParams()
    const currentModuleId = moduleId || params.moduleId

    const [preview, setPreview] = useState<ModulePreview | null>(null)
    const [currentPageIndex, setCurrentPageIndex] = useState(0)
    const [isLoading, setIsLoading] = useState(true)
    const [error, setError] = useState<string | null>(null)

    useEffect(() => {
        if (currentModuleId) {
            loadPreview()
        }
    }, [currentModuleId])

    const loadPreview = async () => {
        if (!currentModuleId) return

        try {
            setIsLoading(true)
            const previewData = await authoringService.previewModule(currentModuleId)
            setPreview(previewData)
            setCurrentPageIndex(0)
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to load preview')
        } finally {
            setIsLoading(false)
        }
    }

    const renderContent = (contentJson: Record<string, any>): React.ReactNode => {
        if (!contentJson?.content) {
            return <p className="text-gray-500 italic">No content</p>
        }

        return contentJson.content.map((node: any, index: number) => {
            switch (node.type) {
                case 'paragraph':
                    if (!node.content || node.content.length === 0) {
                        return <br key={index} />
                    }
                    return (
                        <p key={index} className="mb-4 text-gray-800 leading-relaxed">
                            {node.content.map((text: any, textIndex: number) => {
                                let content = text.text || ''

                                // Apply text formatting
                                if (text.marks) {
                                    text.marks.forEach((mark: any) => {
                                        switch (mark.type) {
                                            case 'bold':
                                                content = <strong key={textIndex}>{content}</strong>
                                                break
                                            case 'italic':
                                                content = <em key={textIndex}>{content}</em>
                                                break
                                            case 'code':
                                                content = <code key={textIndex} className="bg-gray-100 px-1 rounded">{content}</code>
                                                break
                                        }
                                    })
                                }

                                return content
                            })}
                        </p>
                    )

                case 'heading':
                    const level = node.attrs?.level || 1
                    const HeadingTag = `h${Math.min(level + 1, 6)}` as keyof JSX.IntrinsicElements
                    const headingClasses = {
                        1: 'text-3xl font-bold mb-6 text-gray-900',
                        2: 'text-2xl font-semibold mb-4 text-gray-900',
                        3: 'text-xl font-semibold mb-3 text-gray-900',
                        4: 'text-lg font-medium mb-2 text-gray-900',
                        5: 'text-base font-medium mb-2 text-gray-900',
                        6: 'text-sm font-medium mb-2 text-gray-900'
                    }

                    return (
                        <HeadingTag key={index} className={headingClasses[level as keyof typeof headingClasses] || headingClasses[6]}>
                            {node.content?.map((text: any) => text.text).join('') || ''}
                        </HeadingTag>
                    )

                case 'bulletList':
                    return (
                        <ul key={index} className="list-disc list-inside mb-4 space-y-1">
                            {node.content?.map((listItem: any, itemIndex: number) => (
                                <li key={itemIndex} className="text-gray-800">
                                    {listItem.content?.map((paragraph: any) =>
                                        paragraph.content?.map((text: any) => text.text).join('') || ''
                                    ).join(' ') || ''}
                                </li>
                            ))}
                        </ul>
                    )

                case 'orderedList':
                    return (
                        <ol key={index} className="list-decimal list-inside mb-4 space-y-1">
                            {node.content?.map((listItem: any, itemIndex: number) => (
                                <li key={itemIndex} className="text-gray-800">
                                    {listItem.content?.map((paragraph: any) =>
                                        paragraph.content?.map((text: any) => text.text).join('') || ''
                                    ).join(' ') || ''}
                                </li>
                            ))}
                        </ol>
                    )

                case 'codeBlock':
                    return (
                        <pre key={index} className="bg-gray-100 border border-gray-300 rounded p-4 mb-4 overflow-x-auto">
                            <code className="text-sm">
                                {node.content?.map((text: any) => text.text).join('') || ''}
                            </code>
                        </pre>
                    )

                case 'blockquote':
                    return (
                        <blockquote key={index} className="border-l-4 border-blue-500 pl-4 mb-4 italic text-gray-700">
                            {node.content?.map((paragraph: any, pIndex: number) => (
                                <p key={pIndex}>
                                    {paragraph.content?.map((text: any) => text.text).join('') || ''}
                                </p>
                            ))}
                        </blockquote>
                    )

                default:
                    return null
            }
        })
    }

    const goToPage = (index: number) => {
        if (preview && index >= 0 && index < preview.pages.length) {
            setCurrentPageIndex(index)
        }
    }

    const nextPage = () => {
        if (preview && currentPageIndex < preview.pages.length - 1) {
            setCurrentPageIndex(currentPageIndex + 1)
        }
    }

    const previousPage = () => {
        if (currentPageIndex > 0) {
            setCurrentPageIndex(currentPageIndex - 1)
        }
    }

    const goBackToEditor = () => {
        if (currentModuleId) {
            navigate(`/authoring/modules/${currentModuleId}`)
        } else {
            navigate('/authoring/modules')
        }
    }

    if (isLoading) {
        return (
            <div className="flex items-center justify-center h-64">
                <div className="text-gray-500">Loading preview...</div>
            </div>
        )
    }

    if (error) {
        return (
            <div className="flex flex-col items-center justify-center h-64">
                <div className="text-red-500 mb-4">{error}</div>
                <button
                    onClick={goBackToEditor}
                    className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
                >
                    Back to Editor
                </button>
            </div>
        )
    }

    if (!preview) {
        return (
            <div className="flex flex-col items-center justify-center h-64">
                <div className="text-gray-500 mb-4">Preview not available</div>
                <button
                    onClick={goBackToEditor}
                    className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
                >
                    Back to Editor
                </button>
            </div>
        )
    }

    const currentPage = preview.pages[currentPageIndex]

    return (
        <div className="h-full flex flex-col bg-gray-50">
            {/* Header */}
            <div className="bg-white border-b border-gray-200 px-6 py-4">
                <div className="flex items-center justify-between">
                    <div>
                        <h1 className="text-2xl font-bold text-gray-900">{preview.module.title}</h1>
                        <div className="flex items-center space-x-2 mt-1">
                            <span className="px-2 py-1 bg-blue-100 text-blue-700 text-xs rounded">
                                Preview Mode
                            </span>
                            <span className="text-sm text-gray-600">
                                Page {currentPageIndex + 1} of {preview.pages.length}
                            </span>
                        </div>
                    </div>

                    <div className="flex items-center space-x-3">
                        <button
                            onClick={goBackToEditor}
                            className="px-4 py-2 border border-gray-300 text-gray-700 rounded hover:bg-gray-50"
                        >
                            Back to Editor
                        </button>
                    </div>
                </div>
            </div>

            {/* Main Content */}
            <div className="flex-1 flex">
                {/* Page Navigation Sidebar */}
                <div className="w-64 bg-white border-r border-gray-200 flex flex-col">
                    <div className="p-4 border-b border-gray-200">
                        <h3 className="font-medium text-gray-900">Pages</h3>
                    </div>

                    <div className="flex-1 overflow-y-auto">
                        {preview.pages.map((page, index) => (
                            <div
                                key={page.id}
                                className={`p-3 border-b border-gray-200 cursor-pointer hover:bg-gray-50 ${currentPageIndex === index ? 'bg-blue-50 border-l-4 border-l-blue-500' : ''
                                    }`}
                                onClick={() => goToPage(index)}
                            >
                                <div className="font-medium text-sm text-gray-900">{page.title}</div>
                                <div className="text-xs text-gray-500">Page {index + 1}</div>
                            </div>
                        ))}
                    </div>
                </div>

                {/* Content Area */}
                <div className="flex-1 flex flex-col">
                    {currentPage ? (
                        <>
                            {/* Page Header */}
                            <div className="bg-white border-b border-gray-200 px-8 py-6">
                                <h2 className="text-3xl font-bold text-gray-900">{currentPage.title}</h2>
                            </div>

                            {/* Page Content */}
                            <div className="flex-1 overflow-y-auto">
                                <div className="max-w-4xl mx-auto px-8 py-8">
                                    <div className="prose prose-lg max-w-none">
                                        {renderContent(currentPage.content_json)}
                                    </div>
                                </div>
                            </div>

                            {/* Navigation Footer */}
                            <div className="bg-white border-t border-gray-200 px-8 py-4">
                                <div className="flex items-center justify-between">
                                    <button
                                        onClick={previousPage}
                                        disabled={currentPageIndex === 0}
                                        className="px-4 py-2 border border-gray-300 text-gray-700 rounded hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
                                    >
                                        ← Previous
                                    </button>

                                    <div className="flex items-center space-x-2">
                                        {preview.pages.map((_, index) => (
                                            <button
                                                key={index}
                                                onClick={() => goToPage(index)}
                                                className={`w-3 h-3 rounded-full ${currentPageIndex === index ? 'bg-blue-600' : 'bg-gray-300'
                                                    }`}
                                            />
                                        ))}
                                    </div>

                                    <button
                                        onClick={nextPage}
                                        disabled={currentPageIndex === preview.pages.length - 1}
                                        className="px-4 py-2 border border-gray-300 text-gray-700 rounded hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
                                    >
                                        Next →
                                    </button>
                                </div>
                            </div>
                        </>
                    ) : (
                        <div className="flex-1 flex items-center justify-center text-gray-500">
                            No pages to preview
                        </div>
                    )}
                </div>
            </div>
        </div>
    )
}

export default ContentPreview