import React, { useState, useEffect } from 'react'
import { auditService, UserActivitySummary, TeamActivitySummary } from '../../services/auditService'

interface ActivitySummaryProps {
    type: 'user' | 'team'
    id: string
    className?: string
}

export const ActivitySummary: React.FC<ActivitySummaryProps> = ({
    type,
    id,
    className = ''
}) => {
    const [summary, setSummary] = useState<UserActivitySummary | TeamActivitySummary | null>(null)
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState<string | null>(null)
    const [days, setDays] = useState(30)

    useEffect(() => {
        loadSummary()
    }, [type, id, days])

    const loadSummary = async () => {
        setLoading(true)
        setError(null)

        try {
            if (type === 'user') {
                const userSummary = await auditService.getUserActivitySummary(id, days)
                setSummary(userSummary)
            } else {
                const teamSummary = await auditService.getTeamActivitySummary(id, days)
                setSummary(teamSummary)
            }
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to load activity summary')
        } finally {
            setLoading(false)
        }
    }

    const isTeamSummary = (summary: UserActivitySummary | TeamActivitySummary): summary is TeamActivitySummary => {
        return 'active_users' in summary
    }

    if (loading) {
        return (
            <div className={`bg-white rounded-lg shadow p-6 ${className}`}>
                <div className="flex justify-center">
                    <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
                </div>
            </div>
        )
    }

    if (error) {
        return (
            <div className={`bg-white rounded-lg shadow p-6 ${className}`}>
                <div className="p-4 bg-red-50 border border-red-200 rounded-md">
                    <p className="text-red-600">{error}</p>
                </div>
            </div>
        )
    }

    if (!summary) {
        return null
    }

    return (
        <div className={`bg-white rounded-lg shadow ${className}`}>
            <div className="p-6 border-b border-gray-200">
                <div className="flex justify-between items-center">
                    <h2 className="text-xl font-semibold text-gray-900">
                        {type === 'user' ? 'User Activity Summary' : 'Team Activity Summary'}
                    </h2>
                    <div className="flex items-center space-x-2">
                        <label className="text-sm text-gray-600">Period:</label>
                        <select
                            value={days}
                            onChange={(e) => setDays(Number(e.target.value))}
                            className="px-3 py-1 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                        >
                            <option value={7}>Last 7 days</option>
                            <option value={30}>Last 30 days</option>
                            <option value={90}>Last 90 days</option>
                            <option value={365}>Last year</option>
                        </select>
                    </div>
                </div>
            </div>

            <div className="p-6">
                {/* Overview Stats */}
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
                    <div className="bg-blue-50 p-4 rounded-lg">
                        <div className="text-2xl font-bold text-blue-600">{summary.total_actions}</div>
                        <div className="text-sm text-blue-800">Total Actions</div>
                    </div>

                    {isTeamSummary(summary) && (
                        <div className="bg-green-50 p-4 rounded-lg">
                            <div className="text-2xl font-bold text-green-600">{summary.active_users}</div>
                            <div className="text-sm text-green-800">Active Users</div>
                        </div>
                    )}

                    <div className="bg-purple-50 p-4 rounded-lg">
                        <div className="text-2xl font-bold text-purple-600">{summary.period_days}</div>
                        <div className="text-sm text-purple-800">Days Period</div>
                    </div>
                </div>

                {/* Activity Timeline */}
                {('first_activity' in summary) && summary.first_activity && summary.last_activity && (
                    <div className="mb-8">
                        <h3 className="text-lg font-medium text-gray-900 mb-4">Activity Timeline</h3>
                        <div className="bg-gray-50 p-4 rounded-lg">
                            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                                <div>
                                    <div className="text-sm text-gray-600">First Activity</div>
                                    <div className="font-medium">{auditService.formatTimestamp(summary.first_activity)}</div>
                                </div>
                                <div>
                                    <div className="text-sm text-gray-600">Last Activity</div>
                                    <div className="font-medium">{auditService.formatTimestamp(summary.last_activity)}</div>
                                </div>
                            </div>
                        </div>
                    </div>
                )}

                {/* Action Breakdown */}
                <div className="mb-8">
                    <h3 className="text-lg font-medium text-gray-900 mb-4">Action Breakdown</h3>
                    <div className="space-y-2">
                        {Object.entries(summary.action_breakdown)
                            .sort(([, a], [, b]) => b - a)
                            .map(([action, count]) => (
                                <div key={action} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                                    <div className="flex items-center space-x-3">
                                        <span className={`px-2 py-1 rounded-full text-xs font-medium ${auditService.getActionSeverity(action) === 'high' ? 'text-red-600 bg-red-100' :
                                            auditService.getActionSeverity(action) === 'medium' ? 'text-yellow-600 bg-yellow-100' :
                                                'text-green-600 bg-green-100'
                                            }`}>
                                            {auditService.getActionDisplayName(action)}
                                        </span>
                                    </div>
                                    <div className="flex items-center space-x-2">
                                        <span className="text-sm font-medium">{count}</span>
                                        <div className="w-20 bg-gray-200 rounded-full h-2">
                                            <div
                                                className="bg-blue-600 h-2 rounded-full"
                                                style={{
                                                    width: `${(count / Math.max(...Object.values(summary.action_breakdown))) * 100}%`
                                                }}
                                            ></div>
                                        </div>
                                    </div>
                                </div>
                            ))}
                    </div>
                </div>

                {/* User Activity (for team summaries) */}
                {isTeamSummary(summary) && Object.keys(summary.user_activity).length > 0 && (
                    <div>
                        <h3 className="text-lg font-medium text-gray-900 mb-4">User Activity</h3>
                        <div className="space-y-2">
                            {Object.entries(summary.user_activity)
                                .sort(([, a], [, b]) => b - a)
                                .map(([userId, count]) => (
                                    <div key={userId} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                                        <div className="text-sm font-medium text-gray-900">
                                            User {userId}
                                        </div>
                                        <div className="flex items-center space-x-2">
                                            <span className="text-sm font-medium">{count}</span>
                                            <div className="w-20 bg-gray-200 rounded-full h-2">
                                                <div
                                                    className="bg-green-600 h-2 rounded-full"
                                                    style={{
                                                        width: `${(count / Math.max(...Object.values(summary.user_activity))) * 100}%`
                                                    }}
                                                ></div>
                                            </div>
                                        </div>
                                    </div>
                                ))}
                        </div>
                    </div>
                )}
            </div>
        </div>
    )
}