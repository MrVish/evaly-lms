import React from 'react'
import { AdminDashboardStats } from '../../services/adminService'

interface AdminStatsCardsProps {
    stats: AdminDashboardStats
}

const AdminStatsCards: React.FC<AdminStatsCardsProps> = ({ stats }) => {
    const statCards = [
        {
            title: 'Total Users',
            value: stats.total_users,
            subtitle: `${stats.active_users} active`,
            icon: '👥',
            color: 'bg-blue-500',
        },
        {
            title: 'Teams',
            value: stats.total_teams,
            subtitle: 'Active teams',
            icon: '🏢',
            color: 'bg-green-500',
        },
        {
            title: 'Learning Modules',
            value: stats.total_modules,
            subtitle: `${stats.published_modules} published`,
            icon: '📚',
            color: 'bg-purple-500',
        },
        {
            title: 'Assessments',
            value: stats.total_assessments,
            subtitle: 'Total assessments',
            icon: '📝',
            color: 'bg-orange-500',
        },
        {
            title: 'Recent Activity',
            value: stats.recent_activity_count,
            subtitle: 'Last 7 days',
            icon: '📈',
            color: 'bg-indigo-500',
        },
    ]

    return (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-5 gap-6 mb-8">
            {statCards.map((card, index) => (
                <div key={index} className="bg-white rounded-lg shadow p-6">
                    <div className="flex items-center">
                        <div className={`${card.color} rounded-lg p-3 mr-4`}>
                            <span className="text-2xl">{card.icon}</span>
                        </div>
                        <div>
                            <p className="text-sm font-medium text-gray-600">{card.title}</p>
                            <p className="text-2xl font-bold text-gray-900">{card.value}</p>
                            <p className="text-xs text-gray-500">{card.subtitle}</p>
                        </div>
                    </div>
                </div>
            ))}
        </div>
    )
}

export default AdminStatsCards