/**
 * Component to display and manage uploaded files for a learning module
 */

import { useState, useEffect } from 'react'

interface FileAttachment {
    id: string
    filename: string
    original_filename: string
    file_size: number
    mime_type: string
    description?: string
    is_downloadable: boolean
    uploaded_at: string
    download_url: string
}

interface FileListProps {
    moduleId: string
    onFileDeleted?: (fileId: string) => void
    refreshTrigger?: number
}

export function FileList({ moduleId, onFileDeleted, refreshTrigger }: FileListProps) {
    const [files, setFiles] = useState<FileAttachment[]>([])
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState<string | null>(null)

    const fetchFiles = async () => {
        try {
            setLoading(true)
            const token = localStorage.getItem('authToken')
            console.log('Fetching files:', {
                moduleId,
                hasToken: !!token,
                tokenPreview: token ? token.substring(0, 20) + '...' : 'none'
            })

            const response = await fetch(`/api/v1/content/modules/${moduleId}/files`, {
                headers: {
                    'Authorization': `Bearer ${token}`
                }
            })

            console.log('Fetch files response:', {
                status: response.status,
                statusText: response.statusText
            })

            if (!response.ok) {
                throw new Error('Failed to fetch files')
            }

            const data = await response.json()
            setFiles(data)
            setError(null)
        } catch (err) {
            console.error('Fetch files error:', err)
            setError(err instanceof Error ? err.message : 'Failed to load files')
        } finally {
            setLoading(false)
        }
    }

    useEffect(() => {
        fetchFiles()
    }, [moduleId, refreshTrigger])

    const handleDownload = (file: FileAttachment) => {
        if (!file.is_downloadable) return

        // Create a temporary link to trigger download
        const link = document.createElement('a')
        link.href = file.download_url
        link.download = file.original_filename
        link.target = '_blank'
        document.body.appendChild(link)
        link.click()
        document.body.removeChild(link)
    }

    const handleDelete = async (fileId: string) => {
        if (!confirm('Are you sure you want to delete this file?')) return

        try {
            const response = await fetch(`/api/v1/content/files/${fileId}`, {
                method: 'DELETE',
                headers: {
                    'Authorization': `Bearer ${localStorage.getItem('authToken')}`
                }
            })

            if (!response.ok) {
                throw new Error('Failed to delete file')
            }

            setFiles(prev => prev.filter(f => f.id !== fileId))
            if (onFileDeleted) {
                onFileDeleted(fileId)
            }
        } catch (err) {
            alert(err instanceof Error ? err.message : 'Failed to delete file')
        }
    }

    const formatFileSize = (bytes: number): string => {
        if (bytes === 0) return '0 Bytes'
        const k = 1024
        const sizes = ['Bytes', 'KB', 'MB', 'GB']
        const i = Math.floor(Math.log(bytes) / Math.log(k))
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
    }

    const formatDate = (dateString: string): string => {
        return new Date(dateString).toLocaleDateString('en-US', {
            year: 'numeric',
            month: 'short',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        })
    }

    const getFileIcon = (mimeType: string | undefined | null) => {
        if (!mimeType) {
            return (
                <div className="w-10 h-10 bg-gray-100 rounded-lg flex items-center justify-center">
                    <svg className="w-6 h-6 text-gray-600" fill="currentColor" viewBox="0 0 20 20">
                        <path d="M4 2h8l4 4v12H4V2zm8 2v4h4l-4-4z" />
                    </svg>
                </div>
            )
        }

        if (mimeType.includes('pdf')) {
            return (
                <div className="w-10 h-10 bg-red-100 rounded-lg flex items-center justify-center">
                    <svg className="w-6 h-6 text-red-600" fill="currentColor" viewBox="0 0 20 20">
                        <path d="M4 18h12V6l-4-4H4v16zm8-14l2 2h-2V4z" />
                    </svg>
                </div>
            )
        }
        if (mimeType.includes('presentation') || mimeType.includes('powerpoint')) {
            return (
                <div className="w-10 h-10 bg-orange-100 rounded-lg flex items-center justify-center">
                    <svg className="w-6 h-6 text-orange-600" fill="currentColor" viewBox="0 0 20 20">
                        <path d="M4 2h12l4 4v12H4V2zm8 2v4h4l-4-4z" />
                    </svg>
                </div>
            )
        }
        if (mimeType.includes('word') || mimeType.includes('document')) {
            return (
                <div className="w-10 h-10 bg-blue-100 rounded-lg flex items-center justify-center">
                    <svg className="w-6 h-6 text-blue-600" fill="currentColor" viewBox="0 0 20 20">
                        <path d="M4 2h8l4 4v12H4V2zm8 2v4h4l-4-4z" />
                    </svg>
                </div>
            )
        }
        if (mimeType.includes('image')) {
            return (
                <div className="w-10 h-10 bg-green-100 rounded-lg flex items-center justify-center">
                    <svg className="w-6 h-6 text-green-600" fill="currentColor" viewBox="0 0 20 20">
                        <path d="M4 3h12c.55 0 1 .45 1 1v12c0 .55-.45 1-1 1H4c-.55 0-1-.45-1-1V4c0-.55.45-1 1-1zm8 2l-4 5-2-2-4 5h12l-2-8z" />
                    </svg>
                </div>
            )
        }
        if (mimeType.includes('video')) {
            return (
                <div className="w-10 h-10 bg-purple-100 rounded-lg flex items-center justify-center">
                    <svg className="w-6 h-6 text-purple-600" fill="currentColor" viewBox="0 0 20 20">
                        <path d="M2 6a2 2 0 012-2h6l2 2h6a2 2 0 012 2v6a2 2 0 01-2 2H4a2 2 0 01-2-2V6zM8 9l3 2-3 2V9z" />
                    </svg>
                </div>
            )
        }
        return (
            <div className="w-10 h-10 bg-gray-100 rounded-lg flex items-center justify-center">
                <svg className="w-6 h-6 text-gray-600" fill="currentColor" viewBox="0 0 20 20">
                    <path d="M4 2h8l4 4v12H4V2zm8 2v4h4l-4-4z" />
                </svg>
            </div>
        )
    }

    if (loading) {
        return (
            <div className="bg-white/60 backdrop-blur-sm rounded-xl p-6 border border-gray-200">
                <div className="animate-pulse space-y-4">
                    <div className="h-4 bg-gray-200 rounded w-1/4"></div>
                    <div className="space-y-3">
                        {[1, 2, 3].map(i => (
                            <div key={i} className="flex items-center space-x-3">
                                <div className="w-10 h-10 bg-gray-200 rounded-lg"></div>
                                <div className="flex-1 space-y-2">
                                    <div className="h-4 bg-gray-200 rounded w-3/4"></div>
                                    <div className="h-3 bg-gray-200 rounded w-1/2"></div>
                                </div>
                            </div>
                        ))}
                    </div>
                </div>
            </div>
        )
    }

    if (error) {
        return (
            <div className="bg-red-50/80 backdrop-blur-sm rounded-xl p-6 border border-red-200">
                <div className="flex items-center text-red-600">
                    <svg className="w-5 h-5 mr-2" fill="currentColor" viewBox="0 0 20 20">
                        <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
                    </svg>
                    {error}
                </div>
            </div>
        )
    }

    if (files.length === 0) {
        return (
            <div className="bg-white/40 backdrop-blur-sm rounded-xl p-8 border border-gray-200 text-center">
                <div className="w-16 h-16 bg-gray-100 rounded-2xl flex items-center justify-center mx-auto mb-4">
                    <svg className="w-8 h-8 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                    </svg>
                </div>
                <h3 className="text-lg font-medium text-gray-900 mb-2">No files uploaded</h3>
                <p className="text-gray-600">Upload some learning materials to get started.</p>
            </div>
        )
    }

    return (
        <div className="bg-white/60 backdrop-blur-sm rounded-xl border border-gray-200 overflow-hidden">
            <div className="px-6 py-4 border-b border-gray-200 bg-gradient-to-r from-gray-50/80 to-white/80">
                <h3 className="text-lg font-semibold text-gray-900">
                    Learning Materials ({files.length})
                </h3>
            </div>

            <div className="divide-y divide-gray-200">
                {files.map((file) => (
                    <div key={file.id} className="p-6 hover:bg-white/40 transition-colors duration-200">
                        <div className="flex items-center justify-between">
                            <div className="flex items-center space-x-4 flex-1 min-w-0">
                                {getFileIcon(file.mime_type)}

                                <div className="flex-1 min-w-0">
                                    <div className="flex items-center space-x-2 mb-1">
                                        <h4 className="text-sm font-medium text-gray-900 truncate">
                                            {file.original_filename}
                                        </h4>
                                        {!file.is_downloadable && (
                                            <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-gray-100 text-gray-600">
                                                View Only
                                            </span>
                                        )}
                                    </div>

                                    <div className="flex items-center space-x-4 text-sm text-gray-500">
                                        <span>{formatFileSize(file.file_size)}</span>
                                        <span>•</span>
                                        <span>{formatDate(file.uploaded_at)}</span>
                                    </div>

                                    {file.description && (
                                        <p className="text-sm text-gray-600 mt-2 line-clamp-2">
                                            {file.description}
                                        </p>
                                    )}
                                </div>
                            </div>

                            <div className="flex items-center space-x-2 ml-4">
                                {file.is_downloadable && (
                                    <button
                                        onClick={() => handleDownload(file)}
                                        className="inline-flex items-center px-3 py-2 text-sm font-medium text-blue-600 hover:text-blue-700 hover:bg-blue-50 rounded-lg transition-colors duration-200"
                                    >
                                        <svg className="w-4 h-4 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                                        </svg>
                                        Download
                                    </button>
                                )}

                                <button
                                    onClick={() => handleDelete(file.id)}
                                    className="inline-flex items-center px-3 py-2 text-sm font-medium text-red-600 hover:text-red-700 hover:bg-red-50 rounded-lg transition-colors duration-200"
                                >
                                    <svg className="w-4 h-4 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                                    </svg>
                                    Delete
                                </button>
                            </div>
                        </div>
                    </div>
                ))}
            </div>
        </div>
    )
}