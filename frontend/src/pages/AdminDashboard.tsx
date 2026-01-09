import React, { useState, useEffect } from 'react'
import { useAuth } from '../contexts/AuthContext'
import { adminService, AdminDashboardStats } from '../services/adminService'
import AdminStatsCards from '../components/admin/AdminStatsCards'
import TeamManagement from '../components/admin/TeamManagement'
import ContentOversight from '../components/admin/ContentOversight'
import SystemConfiguration from '../components/admin/SystemConfiguration'
import UserInvitation from '../components/admin/UserInvitation'
import { EnrollmentManagement } from '../components/admin/EnrollmentManagement'

const AdminDashboard: React.FC = () => {
    const { user } = useAuth()
    const [activeTab, setActiveTab] = useState('overview')
    const [stats, setStats] = useState<AdminDashboardStats | null>(null)
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState<string | null>(null)

    // Check if user has admin permissions
    const isAdmin = user?.team_memberships?.some(
        (m: any) => m.role === 'platform_admin' || m.role === 'team_admin'
    )

    const isPlatformAdmin = user?.team_memberships?.some(
        (m: any) => m.role === 'platform_admin'
    )

    useEffect(() => {
        if (!isAdmin) return

        const fetchStats = async () => {
            try {
                setLoading(true)
                const dashboardStats = await adminService.getDashboardStats()
                setStats(dashboardStats)
            } catch (err) {
                setError(err instanceof Error ? err.message : 'Failed to load dashboard stats')
            } finally {
                setLoading(false)
            }
        }

        fetchStats()
    }, [isAdmin])

    if (!isAdmin) {
        return (
            <div className="min-h-screen bg-gray-50 flex items-center justify-center">
                <div className="text-center">
                    <h1 className="text-2xl font-bold text-gray-900 mb-4">Access Denied</h1>
                    <p className="text-gray-600">You don't have permission to access the admin dashboard.</p>
                </div>
            </div>
        )
    }

    const tabs = [
        { id: 'overview', name: 'Overview', icon: '📊' },
        { id: 'enrollment', name: 'Enrollment', icon: '🎓' },
        { id: 'teams', name: 'Team Management', icon: '👥' },
        { id: 'content', name: 'Content Oversight', icon: '📚' },
        { id: 'users', name: 'User Invitations', icon: '✉️' },
        ...(isPlatformAdmin ? [{ id: 'system', name: 'System Config', icon: '⚙️' }] : []),
    ]

    return (
        <div className="min-h-screen bg-gray-50">
            <div className="bg-white shadow">
                <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                    <div className="py-6">
                        <h1 className="text-3xl font-bold text-gray-900">Admin Dashboard</h1>
                        <p className="mt-2 text-gray-600">
                            Manage teams, users, and system configuration
                        </p>
                    </div>
                </div>
            </div>

            <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
                {/* Tab Navigation */}
                <div className="border-b border-gray-200 mb-8">
                    <nav className="-mb-px flex space-x-8">
                        {tabs.map((tab) => (
                            <button
                                key={tab.id}
                                onClick={() => setActiveTab(tab.id)}
                                className={`py-2 px-1 border-b-2 font-medium text-sm whitespace-nowrap ${activeTab === tab.id
                                    ? 'border-blue-500 text-blue-600'
                                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                                    }`}
                            >
                                <span className="mr-2">{tab.icon}</span>
                                {tab.name}
                            </button>
                        ))}
                    </nav>
                </div>

                {/* Tab Content */}
                {loading && (
                    <div className="flex justify-center items-center py-12">
                        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
                    </div>
                )}

                {error && (
                    <div className="bg-red-50 border border-red-200 rounded-md p-4 mb-6">
                        <div className="flex">
                            <div className="ml-3">
                                <h3 className="text-sm font-medium text-red-800">Error</h3>
                                <div className="mt-2 text-sm text-red-700">{error}</div>
                            </div>
                        </div>
                    </div>
                )}

                {!loading && !error && (
                    <>
                        {activeTab === 'overview' && stats && (
                            <AdminStatsCards stats={stats} />
                        )}

                        {activeTab === 'enrollment' && (
                            <EnrollmentManagement />
                        )}

                        {activeTab === 'teams' && (
                            <TeamManagement />
                        )}

                        {activeTab === 'content' && (
                            <ContentOversight />
                        )}

                        {activeTab === 'users' && (
                            <UserInvitation />
                        )}

                        {activeTab === 'system' && isPlatformAdmin && (
                            <SystemConfiguration />
                        )}
                    </>
                )}
            </div>
        </div>
    )
}

export default AdminDashboard