import React, { useState, useEffect } from 'react'
import { useAuth } from '../contexts/AuthContext'
import AnalyticsDashboard from '../components/analytics/AnalyticsDashboard'

const AnalyticsPage: React.FC = () => {
    const { user } = useAuth()
    const [selectedTeamId, setSelectedTeamId] = useState<string | undefined>()

    useEffect(() => {
        // Set default team if user has team memberships
        if (user?.team_memberships && user.team_memberships.length > 0) {
            // Find first team where user is admin or manager
            const adminTeam = user.team_memberships.find(
                (m: any) => m.role === 'team_admin' || m.role === 'manager' || m.role === 'platform_admin'
            )

            if (adminTeam) {
                setSelectedTeamId(adminTeam.team_id)
            } else {
                // Fallback to first team
                setSelectedTeamId(user.team_memberships[0].team_id)
            }
        }
    }, [user])

    if (!user) {
        return (
            <div className="flex items-center justify-center min-h-screen">
                <div className="text-center">
                    <div className="text-lg font-medium text-gray-900 mb-2">Authentication Required</div>
                    <div className="text-gray-600">Please log in to view analytics.</div>
                </div>
            </div>
        )
    }

    // Check if user has analytics permissions
    const hasAnalyticsPermission = user.team_memberships?.some(
        (m: any) => m.role === 'platform_admin' || m.role === 'team_admin' || m.role === 'manager'
    )

    if (!hasAnalyticsPermission) {
        return (
            <div className="flex items-center justify-center min-h-screen">
                <div className="text-center">
                    <div className="text-lg font-medium text-gray-900 mb-2">Access Denied</div>
                    <div className="text-gray-600">You don't have permission to view analytics.</div>
                </div>
            </div>
        )
    }

    return (
        <div className="min-h-screen bg-gray-50">
            <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
                {/* Header */}
                <div className="mb-8">
                    <h1 className="text-3xl font-bold text-gray-900">Learning Analytics</h1>
                    <p className="mt-2 text-gray-600">
                        Comprehensive insights into learning performance, completion rates, and engagement metrics.
                    </p>
                </div>

                {/* Team Selection */}
                {user.team_memberships && user.team_memberships.length > 1 && (
                    <div className="mb-6">
                        <label className="block text-sm font-medium text-gray-700 mb-2">
                            Select Team
                        </label>
                        <select
                            value={selectedTeamId || ''}
                            onChange={(e) => setSelectedTeamId(e.target.value || undefined)}
                            className="px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                        >
                            <option value="">All Teams</option>
                            {user.team_memberships
                                .filter((m: any) => m.role === 'platform_admin' || m.role === 'team_admin' || m.role === 'manager')
                                .map((membership: any) => (
                                    <option key={membership.team_id} value={membership.team_id}>
                                        {membership.team_id} ({membership.role})
                                    </option>
                                ))}
                        </select>
                    </div>
                )}

                {/* Analytics Dashboard */}
                <AnalyticsDashboard
                    teamId={selectedTeamId}
                    showFilters={true}
                />
            </div>
        </div>
    )
}

export default AnalyticsPage