import React, { useState, useEffect } from 'react'
import { useAuth } from '../../contexts/AuthContext'
import { adminService, ContentOverview } from '../../services/adminService'

const ContentOversight: React.FC = () => {
    const { user } = useAuth()
    const [content, setContent] = useState<ContentOverview[]>([])
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState<string | null>(null)
    const [selectedTeam, setSelectedTeam] = useState<string>('')
    const [statusFilter, setStatusFilter] = useState<string>('')

    const isPlatformAdmin = user?.team_memberships?.some(
        (m: any) => m.role === 'platform_admin'
    )

    const managedTeams = user?.team_memberships?.filter(
        (m: any) => m.role === 'platform_admin' || m.role === 'team_admin'
    ) || []

    useEffect(() => {
        fetchContent()
    }, [selectedTeam])

    const fetchContent = async () => {
        try {
            setLoading(true)
            const contentData = await adminService.getContentOverview(selectedTeam || undefined)
            setContent(contentData)
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to load content')
        } finally {
            setLoading(false)
        }
    }

    const filteredContent = content.filter(item => {
        if (statusFilter && item.status !== statusFilter) return false
        return true
    })

    const statusColors = {
        draft: 'bg-yellow-100 text-yellow-800',
        published: 'bg-green-100 text-green-800',
        archived: 'bg-gray-100 text-gray-800',
    }

    const statusLabels = {
        draft: 'Draft',
        published: 'Published',
        archived: 'Archived',
    }

    return (
        <div className="space-y-6">
            <div className="bg-white shadow rounded-lg">
                <div className="px-6 py-4 border-b border-gray-200">
                    <h2 className="text-lg font-medium text-gray-900">Content Oversight</h2>
                    <p className="mt-1 text-sm text-gray-600">
                        Monitor and manage learning modules across teams
                    </p>
                </div>

                <div className="p-6">
                    {/* Filters */}
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
                        {isPlatformAdmin && (
                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-2">
                                    Filter by Team
                                </label>
                                <select
                                    value={selectedTeam}
                                    onChange={(e) => setSelectedTeam(e.target.value)}
                                    className="block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                                >
                                    <option value="">All Teams</option>
                                    {managedTeams.map((membership: any) => (
                                        <option key={membership.team_id} value={membership.team_id}>
                                            {membership.team?.name || `Team ${membership.team_id}`}
                                        </option>
                                    ))}
                                </select>
                            </div>
                        )}

                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-2">
                                Filter by Status
                            </label>
                            <select
                                value={statusFilter}
                                onChange={(e) => setStatusFilter(e.target.value)}
                                className="block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                            >
                                <option value="">All Statuses</option>
                                <option value="draft">Draft</option>
                                <option value="published">Published</option>
                                <option value="archived">Archived</option>
                            </select>
                        </div>
                    </div>

                    {error && (
                        <div className="bg-red-50 border border-red-200 rounded-md p-4 mb-6">
                            <div className="text-sm text-red-700">{error}</div>
                        </div>
                    )}

                    {/* Content Table */}
                    {loading ? (
                        <div className="flex justify-center py-8">
                            <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-blue-600"></div>
                        </div>
                    ) : (
                        <div className="overflow-hidden shadow ring-1 ring-black ring-opacity-5 md:rounded-lg">
                            <table className="min-w-full divide-y divide-gray-300">
                                <thead className="bg-gray-50">
                                    <tr>
                                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                                            Module
                                        </th>
                                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                                            Team
                                        </th>
                                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                                            Status
                                        </th>
                                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                                            Version
                                        </th>
                                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                                            Content
                                        </th>
                                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                                            Last Updated
                                        </th>
                                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                                            Author
                                        </th>
                                    </tr>
                                </thead>
                                <tbody className="bg-white divide-y divide-gray-200">
                                    {filteredContent.map((item) => (
                                        <tr key={item.module_id}>
                                            <td className="px-6 py-4 whitespace-nowrap">
                                                <div className="text-sm font-medium text-gray-900">
                                                    {item.module_title}
                                                </div>
                                            </td>
                                            <td className="px-6 py-4 whitespace-nowrap">
                                                <div className="text-sm text-gray-900">{item.team_name}</div>
                                            </td>
                                            <td className="px-6 py-4 whitespace-nowrap">
                                                <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${statusColors[item.status as keyof typeof statusColors] || 'bg-gray-100 text-gray-800'
                                                    }`}>
                                                    {statusLabels[item.status as keyof typeof statusLabels] || item.status}
                                                </span>
                                            </td>
                                            <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                                                {item.published_version ? `v${item.published_version}` : 'Not published'}
                                            </td>
                                            <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                                                <div className="flex items-center space-x-4">
                                                    <span>{item.total_pages} pages</span>
                                                    {item.has_assessment && (
                                                        <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
                                                            📝 Assessment
                                                        </span>
                                                    )}
                                                </div>
                                            </td>
                                            <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                                                {new Date(item.last_updated).toLocaleDateString()}
                                            </td>
                                            <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                                                {item.created_by_name}
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>

                            {filteredContent.length === 0 && (
                                <div className="text-center py-8">
                                    <p className="text-gray-500">No content found matching the current filters.</p>
                                </div>
                            )}
                        </div>
                    )}
                </div>
            </div>
        </div>
    )
}

export default ContentOversight