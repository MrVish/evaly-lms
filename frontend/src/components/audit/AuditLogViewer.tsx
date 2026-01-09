import React, { useState, useEffect } from 'react'
import { auditService, AuditLog, AuditLogFilter } from '../../services/auditService'

interface AuditLogViewerProps {
    teamId?: string
    userId?: string
    className?: string
}

export const AuditLogViewer: React.FC<AuditLogViewerProps> = ({
    teamId,
    userId,
    className = ''
}) => {
    const [logs, setLogs] = useState<AuditLog[]>([])
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState<string | null>(null)
    const [filters, setFilters] = useState<AuditLogFilter>({
        team_id: teamId,
        user_id: userId
    })
    const [searchTerm, setSearchTerm] = useState('')
    const [currentPage, setCurrentPage] = useState(0)
    const [totalLogs, setTotalLogs] = useState(0)
    const [expandedLog, setExpandedLog] = useState<string | null>(null)

    const pageSize = 50

    useEffect(() => {
        loadAuditLogs()
    }, [filters, currentPage])

    const loadAuditLogs = async () => {
        setLoading(true)
        setError(null)

        try {
            const response = await auditService.getAuditLogs(
                filters,
                currentPage * pageSize,
                pageSize
            )
            setLogs(response.logs)
            setTotalLogs(response.total)
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to load audit logs')
        } finally {
            setLoading(false)
        }
    }

    const handleSearch = async () => {
        if (!searchTerm.trim()) {
            loadAuditLogs()
            return
        }

        setLoading(true)
        setError(null)

        try {
            const response = await auditService.searchAuditLogs({
                search_term: searchTerm,
                team_id: filters.team_id,
                skip: currentPage * pageSize,
                limit: pageSize
            })
            setLogs(response.logs)
            setTotalLogs(response.total)
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to search audit logs')
        } finally {
            setLoading(false)
        }
    }

    const handleFilterChange = (key: keyof AuditLogFilter, value: string) => {
        setFilters(prev => ({
            ...prev,
            [key]: value || undefined
        }))
        setCurrentPage(0)
    }

    const getSeverityColor = (action: string) => {
        const severity = auditService.getActionSeverity(action)
        switch (severity) {
            case 'high': return 'text-red-600 bg-red-50'
            case 'medium': return 'text-yellow-600 bg-yellow-50'
            default: return 'text-green-600 bg-green-50'
        }
    }

    const formatDetails = (details: Record<string, any> | undefined) => {
        if (!details) return null
        return JSON.stringify(details, null, 2)
    }

    const totalPages = Math.ceil(totalLogs / pageSize)

    return (
        <div className={`bg-white rounded-lg shadow ${className}`}>
            <div className="p-6 border-b border-gray-200">
                <h2 className="text-xl font-semibold text-gray-900 mb-4">Audit Logs</h2>

                {/* Search and Filters */}
                <div className="space-y-4">
                    <div className="flex gap-4">
                        <div className="flex-1">
                            <input
                                type="text"
                                placeholder="Search logs..."
                                value={searchTerm}
                                onChange={(e) => setSearchTerm(e.target.value)}
                                onKeyPress={(e) => e.key === 'Enter' && handleSearch()}
                                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                            />
                        </div>
                        <button
                            onClick={handleSearch}
                            className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500"
                        >
                            Search
                        </button>
                    </div>

                    <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-1">Action</label>
                            <input
                                type="text"
                                placeholder="Filter by action"
                                value={filters.action || ''}
                                onChange={(e) => handleFilterChange('action', e.target.value)}
                                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                            />
                        </div>
                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-1">Resource Type</label>
                            <input
                                type="text"
                                placeholder="Filter by resource type"
                                value={filters.resource_type || ''}
                                onChange={(e) => handleFilterChange('resource_type', e.target.value)}
                                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                            />
                        </div>
                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-1">Start Date</label>
                            <input
                                type="datetime-local"
                                value={filters.start_date || ''}
                                onChange={(e) => handleFilterChange('start_date', e.target.value)}
                                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                            />
                        </div>
                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-1">End Date</label>
                            <input
                                type="datetime-local"
                                value={filters.end_date || ''}
                                onChange={(e) => handleFilterChange('end_date', e.target.value)}
                                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                            />
                        </div>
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
                            Showing {logs.length} of {totalLogs} logs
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
                                                <span className={`px-2 py-1 rounded-full text-xs font-medium ${getSeverityColor(log.action)}`}>
                                                    {auditService.getActionDisplayName(log.action)}
                                                </span>
                                                <span className="text-sm text-gray-600">
                                                    {auditService.getResourceTypeDisplayName(log.resource_type)}
                                                </span>
                                                {log.user_name && (
                                                    <span className="text-sm text-gray-800 font-medium">
                                                        {log.user_name}
                                                    </span>
                                                )}
                                            </div>
                                            <div className="text-sm text-gray-500">
                                                {auditService.formatTimestamp(log.timestamp)}
                                            </div>
                                        </div>

                                        {log.resource_id && (
                                            <div className="mt-2 text-sm text-gray-600">
                                                Resource ID: {log.resource_id}
                                            </div>
                                        )}
                                    </div>

                                    {expandedLog === log.id && (
                                        <div className="px-4 pb-4 border-t border-gray-100 bg-gray-50">
                                            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mt-4">
                                                <div>
                                                    <h4 className="font-medium text-gray-900 mb-2">Details</h4>
                                                    <div className="text-sm text-gray-600 space-y-1">
                                                        <div><strong>User ID:</strong> {log.user_id || 'N/A'}</div>
                                                        <div><strong>Team:</strong> {log.team_name || 'N/A'}</div>
                                                        <div><strong>IP Address:</strong> {log.ip_address || 'N/A'}</div>
                                                        <div><strong>User Agent:</strong> {log.user_agent ? log.user_agent.substring(0, 50) + '...' : 'N/A'}</div>
                                                    </div>
                                                </div>

                                                {log.details && (
                                                    <div>
                                                        <h4 className="font-medium text-gray-900 mb-2">Additional Details</h4>
                                                        <pre className="text-xs text-gray-600 bg-white p-2 rounded border overflow-x-auto">
                                                            {formatDetails(log.details)}
                                                        </pre>
                                                    </div>
                                                )}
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