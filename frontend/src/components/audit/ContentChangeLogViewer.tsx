import React, { useState, useEffect } from 'react'
import { auditService, ContentChangeLog } from '../../services/auditService'

interface ContentChangeLogViewerProps {
    moduleId?: string
    className?: string
}

export const ContentChangeLogViewer: React.FC<ContentChangeLogViewerProps> = ({
    moduleId,
    className = ''
}) => {
    const [logs, setLogs] = useState<ContentChangeLog[]>([])
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState<string | null>(null)
    const [filters, setFilters] = useState({
        module_id: moduleId,
        user_id: '',
        change_type: '',
        start_date: '',
        end_date: ''
    })
    const [currentPage, setCurrentPage] = useState(0)
    const [totalLogs, setTotalLogs] = useState(0)
    const [expandedLog, setExpandedLog] = useState<string | null>(null)

    const pageSize = 50

    useEffect(() => {
        loadContentChangeLogs()
    }, [filters, currentPage])

    const loadContentChangeLogs = async () => {
        setLoading(true)
        setError(null)

        try {
            const cleanFilters = Object.fromEntries(
                Object.entries(filters).filter(([_, value]) => value !== '')
            )

            const response = await auditService.getContentChangeLogs(
                cleanFilters,
                currentPage * pageSize,
                pageSize
            )
            setLogs(response.logs)
            setTotalLogs(response.total)
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to load content change logs')
        } finally {
            setLoading(false)
        }
    }

    const handleFilterChange = (key: string, value: string) => {
        setFilters(prev => ({
            ...prev,
            [key]: value
        }))
        setCurrentPage(0)
    }

    const getChangeTypeColor = (changeType: string) => {
        switch (changeType.toLowerCase()) {
            case 'create': return 'text-green-600 bg-green-50'
            case 'update': return 'text-blue-600 bg-blue-50'
            case 'publish': return 'text-purple-600 bg-purple-50'
            case 'archive': return 'text-orange-600 bg-orange-50'
            case 'delete': return 'text-red-600 bg-red-50'
            default: return 'text-gray-600 bg-gray-50'
        }
    }

    const formatFieldChanges = (fieldChanges: Record<string, any> | undefined) => {
        if (!fieldChanges) return null
        return JSON.stringify(fieldChanges, null, 2)
    }

    const totalPages = Math.ceil(totalLogs / pageSize)

    return (
        <div className={`bg-white rounded-lg shadow ${className}`}>
            <div className="p-6 border-b border-gray-200">
                <h2 className="text-xl font-semibold text-gray-900 mb-4">Content Change History</h2>

                {/* Filters */}
                <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                    <div>
                        <label className="block text-sm font-medium text-gray-700 mb-1">Module ID</label>
                        <input
                            type="text"
                            placeholder="Filter by module"
                            value={filters.module_id || ''}
                            onChange={(e) => handleFilterChange('module_id', e.target.value)}
                            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                        />
                    </div>
                    <div>
                        <label className="block text-sm font-medium text-gray-700 mb-1">Change Type</label>
                        <select
                            value={filters.change_type}
                            onChange={(e) => handleFilterChange('change_type', e.target.value)}
                            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                        >
                            <option value="">All Types</option>
                            <option value="create">Create</option>
                            <option value="update">Update</option>
                            <option value="publish">Publish</option>
                            <option value="archive">Archive</option>
                            <option value="delete">Delete</option>
                        </select>
                    </div>
                    <div>
                        <label className="block text-sm font-medium text-gray-700 mb-1">Start Date</label>
                        <input
                            type="datetime-local"
                            value={filters.start_date}
                            onChange={(e) => handleFilterChange('start_date', e.target.value)}
                            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                        />
                    </div>
                    <div>
                        <label className="block text-sm font-medium text-gray-700 mb-1">End Date</label>
                        <input
                            type="datetime-local"
                            value={filters.end_date}
                            onChange={(e) => handleFilterChange('end_date', e.target.value)}
                            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                        />
                    </div>
                </div>
            </div>

            {/* Results */}
            <div className="p-6">
                {error && (
                    <div className="mb-4 p-4 bg-red-50 border border-red-200 rounded-md">
                        <p className="text-red-600">{error}</p>
                    </div>
                )}

                {loading ? (
                    <div className="flex justify-center py-8">
                        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
                    </div>
                ) : (
                    <>
                        <div className="mb-4 text-sm text-gray-600">
                            Showing {logs.length} of {totalLogs} changes
                        </div>

                        <div className="space-y-2">
                            {logs.map((log) => (
                                <div
                                    key={log.id}
                                    className="border border-gray-200 rounded-lg overflow-hidden"
                                >
                                    <div
                                        className="p-4 cursor-pointer hover:bg-gray-50"
                                        onClick={() => setExpandedLog(expandedLog === log.id ? null : log.id)}
                                    >
                                        <div className="flex items-center justify-between">
                                            <div className="flex items-center space-x-4">
                                                <span className={`px-2 py-1 rounded-full text-xs font-medium ${getChangeTypeColor(log.change_type)}`}>
                                                    {log.change_type.toUpperCase()}
                                                </span>
                                                <span className="text-sm text-gray-800 font-medium">
                                                    {log.module_title || `Module ${log.module_id}`}
                                                </span>
                                                <span className="text-sm text-gray-600">
                                                    by {log.user_name || log.user_id}
                                                </span>
                                            </div>
                                            <div className="text-sm text-gray-500">
                                                {auditService.formatTimestamp(log.timestamp)}
                                            </div>
                                        </div>

                                        {log.version_created && (
                                            <div className="mt-2 text-sm text-gray-600">
                                                Version Created: {log.version_created}
                                            </div>
                                        )}
                                    </div>

                                    {expandedLog === log.id && (
                                        <div className="px-4 pb-4 border-t border-gray-100 bg-gray-50">
                                            <div className="mt-4">
                                                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                                                    <div>
                                                        <h4 className="font-medium text-gray-900 mb-2">Change Details</h4>
                                                        <div className="text-sm text-gray-600 space-y-1">
                                                            <div><strong>Module ID:</strong> {log.module_id}</div>
                                                            <div><strong>User ID:</strong> {log.user_id}</div>
                                                            <div><strong>Change Type:</strong> {log.change_type}</div>
                                                            {log.version_created && (
                                                                <div><strong>Version Created:</strong> {log.version_created}</div>
                                                            )}
                                                        </div>
                                                    </div>

                                                    {log.field_changes && (
                                                        <div>
                                                            <h4 className="font-medium text-gray-900 mb-2">Field Changes</h4>
                                                            <pre className="text-xs text-gray-600 bg-white p-2 rounded border overflow-x-auto max-h-40">
                                                                {formatFieldChanges(log.field_changes)}
                                                            </pre>
                                                        </div>
                                                    )}
                                                </div>
                                            </div>
                                        </div>
                                    )}
                                </div>
                            ))}
                        </div>

                        {/* Pagination */}
                        {totalPages > 1 && (
                            <div className="mt-6 flex justify-center space-x-2">
                                <button
                                    onClick={() => setCurrentPage(Math.max(0, currentPage - 1))}
                                    disabled={currentPage === 0}
                                    className="px-3 py-2 border border-gray-300 rounded-md disabled:opacity-50 disabled:cursor-not-allowed hover:bg-gray-50"
                                >
                                    Previous
                                </button>

                                <span className="px-3 py-2 text-sm text-gray-600">
                                    Page {currentPage + 1} of {totalPages}
                                </span>

                                <button
                                    onClick={() => setCurrentPage(Math.min(totalPages - 1, currentPage + 1))}
                                    disabled={currentPage === totalPages - 1}
                                    className="px-3 py-2 border border-gray-300 rounded-md disabled:opacity-50 disabled:cursor-not-allowed hover:bg-gray-50"
                                >
                                    Next
                                </button>
                            </div>
                        )}
                    </>
                )}
            </div>
        </div>
    )
}