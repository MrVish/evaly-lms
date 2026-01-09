/**
 * Module Editor Component - Rich text editing for learning modules with file management
 * Requirements: 1.1, 1.2, 1.3
 */

import React, { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import authoringService from '../../services/authoringService'
import { LearningModule, ModulePage } from '../../types/learner'
import { FileUpload } from '../content/FileUpload'
import { FileList } from '../content/FileList'

interface ModuleEditorProps {
    moduleId?: string
}

interface UploadedFile {
    id: string
    filename: string
    originalFilename: string
    fileSize: number
    mimeType: string
    description?: string
    downloadUrl: string
    uploadedAt: string
}

const ModuleEditor: React.FC<ModuleEditorProps> = ({ moduleId }) => {
    const navigate = useNavigate()
    const params = useParams()
    const currentModuleId = moduleId || params.moduleId

    const [module, setModule] = useState<LearningModule | null>(null)
    const [pages, setPages] = useState<ModulePage[]>([])
    const [selectedPageId, setSelectedPageId] = useState<string | null>(null)
    const [isLoading, setIsLoading] = useState(true)
    const [isSaving, setIsSaving] = useState(false)
    const [error, setError] = useState<string | null>(null)
    const [unsavedChanges, setUnsavedChanges] = useState(false)
    const [activeTab, setActiveTab] = useState<'pages' | 'files'>('pages')
    const [fileRefreshTrigger, setFileRefreshTrigger] = useState(0)

    // Form states
    const [moduleTitle, setModuleTitle] = useState('')
    const [moduleDescription, setModuleDescription] = useState('')
    const [pageTitle, setPageTitle] = useState('')
    const [pageContent, setPageContent] = useState('')

    // File upload handlers
    const handleFileUploadSuccess = (files: UploadedFile[]) => {
        setFileRefreshTrigger(prev => prev + 1)
        // Show success message or notification
        console.log('Files uploaded successfully:', files)
    }

    const handleFileUploadError = (error: string) => {
        setError(error)
    }

    const handleFileDeleted = (fileId: string) => {
        setFileRefreshTrigger(prev => prev + 1)
        console.log('File deleted:', fileId)
    }

    useEffect(() => {
        if (currentModuleId) {
            loadModule()
        }
    }, [currentModuleId])

    const loadModule = async () => {
        if (!currentModuleId) return

        try {
            setIsLoading(true)
            const [moduleData, pagesData] = await Promise.all([
                authoringService.getModule(currentModuleId),
                authoringService.getModulePages(currentModuleId)
            ])

            setModule(moduleData)
            setPages(pagesData.sort((a, b) => a.order_index - b.order_index))
            setModuleTitle(moduleData.title)
            setModuleDescription(moduleData.description || '')

            if (pagesData.length > 0 && !selectedPageId) {
                selectPage(pagesData[0])
            }
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to load module')
        } finally {
            setIsLoading(false)
        }
    }

    const selectPage = (page: ModulePage) => {
        setSelectedPageId(page.id)
        setPageTitle(page.title)
        // Convert content_json to plain text for simple editing
        setPageContent(extractTextFromContent(page.content_json))
        setUnsavedChanges(false)
    }

    const extractTextFromContent = (contentJson: Record<string, any>): string => {
        // Simple text extraction from TipTap/ProseMirror JSON
        if (contentJson?.content) {
            return contentJson.content
                .map((node: any) => {
                    if (node.type === 'paragraph' && node.content) {
                        return node.content.map((text: any) => text.text || '').join('')
                    }
                    return ''
                })
                .join('\n')
        }
        return ''
    }

    const convertTextToContent = (text: string): Record<string, any> => {
        // Convert plain text to TipTap/ProseMirror JSON format
        const paragraphs = text.split('\n').filter(line => line.trim())
        return {
            type: 'doc',
            content: paragraphs.map(paragraph => ({
                type: 'paragraph',
                content: paragraph ? [{ type: 'text', text: paragraph }] : []
            }))
        }
    }

    const saveModule = async () => {
        if (!module) return

        try {
            setIsSaving(true)
            await authoringService.updateModule(module.id, {
                title: moduleTitle,
                description: moduleDescription
            })

            setModule(prev => prev ? { ...prev, title: moduleTitle, description: moduleDescription } : null)
            setUnsavedChanges(false)
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to save module')
        } finally {
            setIsSaving(false)
        }
    }

    const savePage = async () => {
        if (!selectedPageId) return

        try {
            setIsSaving(true)
            const contentJson = convertTextToContent(pageContent)
            const selectedPage = pages.find(p => p.id === selectedPageId)

            if (selectedPage) {
                const updatedPage = await authoringService.updatePage(selectedPageId, {
                    title: pageTitle,
                    content_json: contentJson,
                    order_index: selectedPage.order_index
                })

                setPages(prev => prev.map(p => p.id === selectedPageId ? updatedPage : p))
                setUnsavedChanges(false)
            }
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to save page')
        } finally {
            setIsSaving(false)
        }
    }

    const addPage = async () => {
        if (!currentModuleId) return

        try {
            setIsSaving(true)
            const newPage = await authoringService.createPage(currentModuleId, {
                title: 'New Page',
                content_json: convertTextToContent(''),
                order_index: pages.length
            })

            setPages(prev => [...prev, newPage])
            selectPage(newPage)
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to create page')
        } finally {
            setIsSaving(false)
        }
    }

    const deletePage = async (pageId: string) => {
        if (!confirm('Are you sure you want to delete this page?')) return

        try {
            setIsSaving(true)
            await authoringService.deletePage(pageId)

            const updatedPages = pages.filter(p => p.id !== pageId)
            setPages(updatedPages)

            if (selectedPageId === pageId) {
                if (updatedPages.length > 0) {
                    selectPage(updatedPages[0])
                } else {
                    setSelectedPageId(null)
                    setPageTitle('')
                    setPageContent('')
                }
            }
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to delete page')
        } finally {
            setIsSaving(false)
        }
    }

    const previewModule = () => {
        if (currentModuleId) {
            navigate(`/authoring/modules/${currentModuleId}/preview`)
        }
    }

    const publishModule = async () => {
        if (!currentModuleId || !confirm('Are you sure you want to publish this module?')) return

        try {
            setIsSaving(true)
            await authoringService.publishModule(currentModuleId)
            await loadModule() // Reload to get updated status
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to publish module')
        } finally {
            setIsSaving(false)
        }
    }

    if (isLoading) {
        return (
            <div className="flex items-center justify-center h-64">
                <div className="text-gray-500">Loading module...</div>
            </div>
        )
    }

    if (!module) {
        return (
            <div className="flex items-center justify-center h-64">
                <div className="text-red-500">Module not found</div>
            </div>
        )
    }

    return (
        <div className="h-full flex flex-col bg-gradient-to-br from-slate-50 via-blue-50/40 to-indigo-50/40 relative overflow-hidden">
            {/* Background decoration */}
            <div className="absolute inset-0 overflow-hidden pointer-events-none">
                <div className="absolute top-1/4 left-1/3 w-64 h-64 bg-gradient-to-br from-blue-400/10 to-purple-400/10 rounded-full blur-3xl animate-pulse"></div>
                <div className="absolute bottom-1/4 right-1/3 w-64 h-64 bg-gradient-to-br from-purple-400/10 to-pink-400/10 rounded-full blur-3xl animate-pulse" style={{ animationDelay: '2s' }}></div>
            </div>

            {error && (
                <div className="bg-red-50/80 backdrop-blur-md border border-red-200/50 text-red-700 px-4 py-3 rounded-xl mb-4 mx-6 mt-4 relative overflow-hidden">
                    <div className="absolute inset-0 bg-gradient-to-br from-red-100/20 to-transparent rounded-xl"></div>
                    <div className="relative z-10 flex items-center justify-between">
                        <span>{error}</span>
                        <button
                            onClick={() => setError(null)}
                            className="text-red-500 hover:text-red-700 ml-4"
                        >
                            ×
                        </button>
                    </div>
                </div>
            )}

            {/* Header */}
            <div className="bg-white/10 backdrop-blur-2xl border-b border-white/20 px-6 py-4 relative overflow-hidden">
                <div className="absolute inset-0 bg-gradient-to-r from-white/5 to-white/10"></div>
                <div className="flex items-center justify-between relative z-10">
                    <div className="flex-1">
                        <input
                            type="text"
                            value={moduleTitle}
                            onChange={(e) => {
                                setModuleTitle(e.target.value)
                                setUnsavedChanges(true)
                            }}
                            className="text-2xl font-bold border-none outline-none bg-transparent w-full text-gray-900 placeholder-gray-600"
                            placeholder="Module Title"
                        />
                        <textarea
                            value={moduleDescription}
                            onChange={(e) => {
                                setModuleDescription(e.target.value)
                                setUnsavedChanges(true)
                            }}
                            className="mt-2 text-gray-700 border-none outline-none bg-transparent w-full resize-none placeholder-gray-500"
                            placeholder="Module description..."
                            rows={2}
                        />
                    </div>

                    <div className="flex items-center space-x-3">
                        <span className={`px-3 py-1 rounded-full text-xs font-medium backdrop-blur-sm border border-white/30 ${authoringService.getStatusColor(module.status)
                            }`}>
                            {module.status}
                        </span>

                        <button
                            onClick={saveModule}
                            disabled={isSaving}
                            className="px-4 py-2 bg-gradient-to-r from-blue-500 to-blue-600 text-white rounded-xl hover:from-blue-600 hover:to-blue-700 disabled:opacity-50 transition-all duration-200 backdrop-blur-sm border border-white/20 relative overflow-hidden group"
                        >
                            <div className="absolute inset-0 bg-gradient-to-br from-white/10 to-transparent rounded-xl opacity-0 group-hover:opacity-100 transition-opacity duration-200"></div>
                            <span className="relative z-10">{isSaving ? 'Saving...' : 'Save Module'}</span>
                        </button>

                        <button
                            onClick={previewModule}
                            className="px-4 py-2 bg-white/40 backdrop-blur-md text-gray-800 rounded-xl hover:bg-white/60 transition-all duration-200 border border-white/30 relative overflow-hidden group"
                        >
                            <div className="absolute inset-0 bg-gradient-to-br from-white/10 to-transparent rounded-xl opacity-0 group-hover:opacity-100 transition-opacity duration-200"></div>
                            <span className="relative z-10">Preview</span>
                        </button>

                        {module.status === 'draft' && (
                            <button
                                onClick={publishModule}
                                disabled={isSaving}
                                className="px-4 py-2 bg-gradient-to-r from-green-500 to-green-600 text-white rounded-xl hover:from-green-600 hover:to-green-700 disabled:opacity-50 transition-all duration-200 backdrop-blur-sm border border-white/20 relative overflow-hidden group"
                            >
                                <div className="absolute inset-0 bg-gradient-to-br from-white/10 to-transparent rounded-xl opacity-0 group-hover:opacity-100 transition-opacity duration-200"></div>
                                <span className="relative z-10">Publish</span>
                            </button>
                        )}
                    </div>
                </div>
            </div>

            {/* Main Content */}
            <div className="flex-1 flex relative z-10">
                {/* Sidebar with Tabs */}
                <div className="w-64 bg-white/10 backdrop-blur-2xl border-r border-white/20 flex flex-col relative overflow-hidden">
                    <div className="absolute inset-0 bg-gradient-to-b from-white/5 to-white/10"></div>

                    {/* Tab Navigation */}
                    <div className="border-b border-white/20 relative z-10">
                        <nav className="flex">
                            <button
                                onClick={() => setActiveTab('pages')}
                                className={`flex-1 px-4 py-3 text-sm font-medium border-b-2 transition-all duration-200 relative overflow-hidden ${activeTab === 'pages'
                                    ? 'border-blue-500 text-blue-700 bg-blue-50/50 backdrop-blur-sm'
                                    : 'border-transparent text-gray-700 hover:text-gray-900 hover:bg-white/30'
                                    }`}
                            >
                                {activeTab === 'pages' && <div className="absolute inset-0 bg-gradient-to-br from-blue-100/30 to-transparent"></div>}
                                <span className="relative z-10">Pages ({pages.length})</span>
                            </button>
                            <button
                                onClick={() => setActiveTab('files')}
                                className={`flex-1 px-4 py-3 text-sm font-medium border-b-2 transition-all duration-200 relative overflow-hidden ${activeTab === 'files'
                                    ? 'border-blue-500 text-blue-700 bg-blue-50/50 backdrop-blur-sm'
                                    : 'border-transparent text-gray-700 hover:text-gray-900 hover:bg-white/30'
                                    }`}
                            >
                                {activeTab === 'files' && <div className="absolute inset-0 bg-gradient-to-br from-blue-100/30 to-transparent"></div>}
                                <span className="relative z-10">Files</span>
                            </button>
                        </nav>
                    </div>

                    {/* Tab Content */}
                    <div className="flex-1 relative z-10">
                        {activeTab === 'pages' ? (
                            <>
                                <div className="p-4 border-b border-white/20">
                                    <button
                                        onClick={addPage}
                                        disabled={isSaving}
                                        className="w-full px-4 py-2 bg-gradient-to-r from-blue-500 to-blue-600 text-white rounded-xl hover:from-blue-600 hover:to-blue-700 disabled:opacity-50 transition-all duration-200 backdrop-blur-sm border border-white/20 relative overflow-hidden group"
                                    >
                                        <div className="absolute inset-0 bg-gradient-to-br from-white/10 to-transparent rounded-xl opacity-0 group-hover:opacity-100 transition-opacity duration-200"></div>
                                        <span className="relative z-10">Add Page</span>
                                    </button>
                                </div>

                                <div className="flex-1 overflow-y-auto">
                                    {pages.map((page, index) => (
                                        <div
                                            key={page.id}
                                            className={`p-3 border-b border-white/10 cursor-pointer hover:bg-white/20 transition-all duration-200 relative overflow-hidden ${selectedPageId === page.id ? 'bg-blue-50/50 border-l-4 border-l-blue-500 backdrop-blur-sm' : ''
                                                }`}
                                            onClick={() => selectPage(page)}
                                        >
                                            {selectedPageId === page.id && <div className="absolute inset-0 bg-gradient-to-br from-blue-100/20 to-transparent"></div>}
                                            <div className="flex items-center justify-between relative z-10">
                                                <div className="flex-1">
                                                    <div className="font-medium text-sm text-gray-900">{page.title}</div>
                                                    <div className="text-xs text-gray-600">Page {index + 1}</div>
                                                </div>
                                                <button
                                                    onClick={(e) => {
                                                        e.stopPropagation()
                                                        deletePage(page.id)
                                                    }}
                                                    className="text-red-500 hover:text-red-700 text-xs px-2 py-1 rounded hover:bg-red-50/50 transition-colors duration-200"
                                                >
                                                    Delete
                                                </button>
                                            </div>
                                        </div>
                                    ))}
                                </div>
                            </>
                        ) : (
                            <div className="flex-1 overflow-y-auto p-4">
                                <div className="text-sm text-gray-700 mb-4 bg-white/20 backdrop-blur-sm rounded-xl p-3 border border-white/30">
                                    Upload and manage learning materials for this module
                                </div>
                            </div>
                        )}
                    </div>
                </div>

                {/* Main Editor Area */}
                <div className="flex-1 flex flex-col bg-white/5 backdrop-blur-sm relative overflow-hidden">
                    <div className="absolute inset-0 bg-gradient-to-br from-white/5 to-white/10"></div>

                    <div className="flex-1 relative z-10">
                        {activeTab === 'pages' ? (
                            selectedPageId ? (
                                <>
                                    <div className="p-4 border-b border-white/20 bg-white/10 backdrop-blur-md relative overflow-hidden">
                                        <div className="absolute inset-0 bg-gradient-to-r from-white/5 to-white/10"></div>
                                        <input
                                            type="text"
                                            value={pageTitle}
                                            onChange={(e) => {
                                                setPageTitle(e.target.value)
                                                setUnsavedChanges(true)
                                            }}
                                            className="text-xl font-semibold border-none outline-none bg-transparent w-full text-gray-900 placeholder-gray-600 relative z-10"
                                            placeholder="Page Title"
                                        />
                                    </div>

                                    <div className="flex-1 p-4">
                                        <textarea
                                            value={pageContent}
                                            onChange={(e) => {
                                                setPageContent(e.target.value)
                                                setUnsavedChanges(true)
                                            }}
                                            className="w-full h-full bg-white/40 backdrop-blur-md border border-white/30 rounded-xl p-4 resize-none outline-none focus:border-blue-400 focus:bg-white/60 transition-all duration-200 text-gray-900 placeholder-gray-600"
                                            placeholder="Start writing your content here..."
                                        />
                                    </div>

                                    <div className="p-4 border-t border-white/20 bg-white/10 backdrop-blur-md relative overflow-hidden">
                                        <div className="absolute inset-0 bg-gradient-to-r from-white/5 to-white/10"></div>
                                        <div className="flex items-center justify-between relative z-10">
                                            {unsavedChanges && (
                                                <div className="text-sm text-yellow-700 bg-yellow-100/50 backdrop-blur-sm px-3 py-1 rounded-full border border-yellow-200/50">
                                                    Unsaved changes
                                                </div>
                                            )}
                                            <button
                                                onClick={savePage}
                                                disabled={isSaving}
                                                className="px-4 py-2 bg-gradient-to-r from-blue-500 to-blue-600 text-white rounded-xl hover:from-blue-600 hover:to-blue-700 disabled:opacity-50 transition-all duration-200 backdrop-blur-sm border border-white/20 relative overflow-hidden group ml-auto"
                                            >
                                                <div className="absolute inset-0 bg-gradient-to-br from-white/10 to-transparent rounded-xl opacity-0 group-hover:opacity-100 transition-opacity duration-200"></div>
                                                <span className="relative z-10">{isSaving ? 'Saving...' : 'Save Page'}</span>
                                            </button>
                                        </div>
                                    </div>
                                </>
                            ) : (
                                <div className="flex-1 flex items-center justify-center">
                                    <div className="text-center bg-white/20 backdrop-blur-md rounded-2xl p-8 border border-white/30 relative overflow-hidden">
                                        <div className="absolute inset-0 bg-gradient-to-br from-white/10 to-transparent rounded-2xl"></div>
                                        <div className="relative z-10">
                                            <div className="w-16 h-16 bg-gradient-to-r from-gray-400 to-gray-500 rounded-2xl flex items-center justify-center mx-auto mb-4">
                                                <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                                                </svg>
                                            </div>
                                            <h3 className="text-lg font-medium text-gray-900 mb-2">
                                                {pages.length === 0 ? 'No pages yet' : 'Select a page'}
                                            </h3>
                                            <p className="text-gray-700">
                                                {pages.length === 0 ? 'Add a page to get started' : 'Choose a page from the sidebar to edit'}
                                            </p>
                                        </div>
                                    </div>
                                </div>
                            )
                        ) : (
                            <div className="flex-1 p-6 space-y-6 overflow-y-auto">
                                {currentModuleId && (
                                    <>
                                        <FileUpload
                                            moduleId={currentModuleId}
                                            onUploadSuccess={handleFileUploadSuccess}
                                            onUploadError={handleFileUploadError}
                                            maxFiles={20}
                                            maxSize={50 * 1024 * 1024} // 50MB
                                        />
                                        <FileList
                                            moduleId={currentModuleId}
                                            onFileDeleted={handleFileDeleted}
                                            refreshTrigger={fileRefreshTrigger}
                                        />
                                    </>
                                )}
                            </div>
                        )}
                    </div>
                </div>
            </div>
        </div>
    )
}

export default ModuleEditor