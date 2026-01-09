/**
 * Modern file upload component with drag & drop support for PDFs, PPTs, and other files
 */

import { useState, useCallback } from 'react'
import { useDropzone } from 'react-dropzone'

interface FileUploadProps {
    moduleId: string
    onUploadSuccess?: (files: UploadedFile[]) => void
    onUploadError?: (error: string) => void
    maxFiles?: number
    maxSize?: number // in bytes
    acceptedTypes?: string[]
}

interface UploadedFile {
    id: string
    filename: string
    original_filename: string
    file_size: number
    mime_type: string
    description?: string
    download_url: string
    uploaded_at: string
}

interface UploadProgress {
    file: File
    progress: number
    status: 'uploading' | 'success' | 'error'
    error?: string
    result?: UploadedFile
}

const defaultAcceptedTypes = [
    'application/pdf',
    'application/vnd.ms-powerpoint',
    'application/vnd.openxmlformats-officedocument.presentationml.presentation',
    'application/msword',
    'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    'image/jpeg',
    'image/png',
    'image/gif',
    'video/mp4',
    'audio/mpeg'
]

export function FileUpload({
    moduleId,
    onUploadSuccess,
    onUploadError,
    maxFiles = 10,
    maxSize = 50 * 1024 * 1024, // 50MB
    acceptedTypes = defaultAcceptedTypes
}: FileUploadProps) {
    const [uploadProgress, setUploadProgress] = useState<UploadProgress[]>([])
    const [isUploading, setIsUploading] = useState(false)

    const uploadFile = async (file: File, description?: string): Promise<UploadedFile> => {
        const formData = new FormData()
        formData.append('file', file)
        if (description) {
            formData.append('description', description)
        }
        formData.append('is_downloadable', 'true')

        const token = localStorage.getItem('authToken')
        console.log('Upload attempt:', {
            moduleId,
            fileName: file.name,
            fileSize: file.size,
            hasToken: !!token,
            tokenPreview: token ? token.substring(0, 20) + '...' : 'none'
        })

        const response = await fetch(`/api/v1/content/modules/${moduleId}/upload`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`
            },
            body: formData
        })

        console.log('Upload response:', {
            status: response.status,
            statusText: response.statusText,
            headers: Object.fromEntries(response.headers.entries())
        })

        if (!response.ok) {
            const error = await response.json().catch(() => ({ detail: 'Upload failed' }))
            console.error('Upload error:', error)
            throw new Error(error.detail || 'Upload failed')
        }

        return response.json()
    }

    const handleFileUpload = useCallback(async (files: File[]) => {
        if (files.length === 0) return

        setIsUploading(true)
        const initialProgress: UploadProgress[] = files.map(file => ({
            file,
            progress: 0,
            status: 'uploading' as const
        }))

        setUploadProgress(initialProgress)

        const results: UploadedFile[] = []
        const errors: string[] = []

        for (let i = 0; i < files.length; i++) {
            const file = files[i]

            try {
                // Update progress to show uploading
                setUploadProgress(prev => prev.map((item, index) =>
                    index === i ? { ...item, progress: 50 } : item
                ))

                const result = await uploadFile(file)

                // Update progress to show success
                setUploadProgress(prev => prev.map((item, index) =>
                    index === i ? {
                        ...item,
                        progress: 100,
                        status: 'success' as const,
                        result
                    } : item
                ))

                results.push(result)
            } catch (error) {
                const errorMessage = error instanceof Error ? error.message : 'Upload failed'
                errors.push(`${file.name}: ${errorMessage}`)

                // Update progress to show error
                setUploadProgress(prev => prev.map((item, index) =>
                    index === i ? {
                        ...item,
                        progress: 0,
                        status: 'error' as const,
                        error: errorMessage
                    } : item
                ))
            }
        }

        setIsUploading(false)

        if (results.length > 0 && onUploadSuccess) {
            onUploadSuccess(results)
        }

        if (errors.length > 0 && onUploadError) {
            onUploadError(errors.join('; '))
        }

        // Clear progress after 3 seconds
        setTimeout(() => {
            setUploadProgress([])
        }, 3000)

    }, [moduleId, onUploadSuccess, onUploadError])

    const { getRootProps, getInputProps, isDragActive, isDragReject } = useDropzone({
        onDrop: handleFileUpload,
        accept: acceptedTypes.reduce((acc, type) => ({ ...acc, [type]: [] }), {}),
        maxFiles,
        maxSize,
        disabled: isUploading
    })

    const formatFileSize = (bytes: number): string => {
        if (bytes === 0) return '0 Bytes'
        const k = 1024
        const sizes = ['Bytes', 'KB', 'MB', 'GB']
        const i = Math.floor(Math.log(bytes) / Math.log(k))
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
    }

    const getFileIcon = (mimeType: string | undefined | null) => {
        if (!mimeType) {
            return (
                <svg className="w-8 h-8 text-gray-500" fill="currentColor" viewBox="0 0 20 20">
                    <path d="M4 2h8l4 4v12H4V2zm8 2v4h4l-4-4z" />
                </svg>
            )
        }

        if (mimeType.includes('pdf')) {
            return (
                <svg className="w-8 h-8 text-red-500" fill="currentColor" viewBox="0 0 20 20">
                    <path d="M4 18h12V6l-4-4H4v16zm8-14l2 2h-2V4z" />
                </svg>
            )
        }
        if (mimeType.includes('presentation') || mimeType.includes('powerpoint')) {
            return (
                <svg className="w-8 h-8 text-orange-500" fill="currentColor" viewBox="0 0 20 20">
                    <path d="M4 2h12l4 4v12H4V2zm8 2v4h4l-4-4z" />
                </svg>
            )
        }
        if (mimeType.includes('word') || mimeType.includes('document')) {
            return (
                <svg className="w-8 h-8 text-blue-500" fill="currentColor" viewBox="0 0 20 20">
                    <path d="M4 2h8l4 4v12H4V2zm8 2v4h4l-4-4z" />
                </svg>
            )
        }
        if (mimeType.includes('image')) {
            return (
                <svg className="w-8 h-8 text-green-500" fill="currentColor" viewBox="0 0 20 20">
                    <path d="M4 3h12c.55 0 1 .45 1 1v12c0 .55-.45 1-1 1H4c-.55 0-1-.45-1-1V4c0-.55.45-1 1-1zm8 2l-4 5-2-2-4 5h12l-2-8z" />
                </svg>
            )
        }
        return (
            <svg className="w-8 h-8 text-gray-500" fill="currentColor" viewBox="0 0 20 20">
                <path d="M4 2h8l4 4v12H4V2zm8 2v4h4l-4-4z" />
            </svg>
        )
    }

    return (
        <div className="space-y-6">
            {/* Upload Area */}
            <div
                {...getRootProps()}
                className={`relative border-2 border-dashed rounded-2xl p-8 text-center cursor-pointer transition-all duration-200 ${isDragActive && !isDragReject
                    ? 'border-blue-400 bg-blue-50/50 backdrop-blur-sm'
                    : isDragReject
                        ? 'border-red-400 bg-red-50/50 backdrop-blur-sm'
                        : 'border-gray-300 hover:border-gray-400 bg-white/40 backdrop-blur-sm hover:bg-white/60'
                    } ${isUploading ? 'pointer-events-none opacity-50' : ''}`}
            >
                <input {...getInputProps()} />

                <div className="space-y-4">
                    <div className="mx-auto w-16 h-16 bg-gradient-to-r from-blue-500 to-purple-600 rounded-2xl flex items-center justify-center">
                        <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
                        </svg>
                    </div>

                    <div>
                        <h3 className="text-lg font-semibold text-gray-900 mb-2">
                            {isDragActive ? 'Drop files here' : 'Upload Learning Materials'}
                        </h3>
                        <p className="text-gray-600 mb-4">
                            Drag & drop files here, or click to browse
                        </p>
                        <div className="text-sm text-gray-500 space-y-1">
                            <p>Supported: PDF, PPT, PPTX, DOC, DOCX, Images, Videos</p>
                            <p>Max file size: {formatFileSize(maxSize)} • Max files: {maxFiles}</p>
                        </div>
                    </div>
                </div>
            </div>

            {/* Upload Progress */}
            {uploadProgress.length > 0 && (
                <div className="space-y-3">
                    <h4 className="font-medium text-gray-900">Upload Progress</h4>
                    {uploadProgress.map((item, index) => (
                        <div key={index} className="bg-white/60 backdrop-blur-sm rounded-xl p-4 border border-gray-200">
                            <div className="flex items-center space-x-3">
                                {getFileIcon(item.file.type)}
                                <div className="flex-1 min-w-0">
                                    <div className="flex items-center justify-between mb-2">
                                        <p className="text-sm font-medium text-gray-900 truncate">
                                            {item.file.name}
                                        </p>
                                        <span className="text-xs text-gray-500">
                                            {formatFileSize(item.file.size)}
                                        </span>
                                    </div>

                                    {item.status === 'uploading' && (
                                        <div className="w-full bg-gray-200 rounded-full h-2">
                                            <div
                                                className="bg-gradient-to-r from-blue-500 to-purple-600 h-2 rounded-full transition-all duration-300"
                                                style={{ width: `${item.progress}%` }}
                                            />
                                        </div>
                                    )}

                                    {item.status === 'success' && (
                                        <div className="flex items-center text-green-600 text-sm">
                                            <svg className="w-4 h-4 mr-1" fill="currentColor" viewBox="0 0 20 20">
                                                <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                                            </svg>
                                            Upload successful
                                        </div>
                                    )}

                                    {item.status === 'error' && (
                                        <div className="text-red-600 text-sm">
                                            <div className="flex items-center">
                                                <svg className="w-4 h-4 mr-1" fill="currentColor" viewBox="0 0 20 20">
                                                    <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
                                                </svg>
                                                Upload failed
                                            </div>
                                            {item.error && (
                                                <p className="text-xs mt-1">{item.error}</p>
                                            )}
                                        </div>
                                    )}
                                </div>
                            </div>
                        </div>
                    ))}
                </div>
            )}
        </div>
    )
}