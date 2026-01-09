import React from 'react'
import { TeamAnalytics } from '../../services/analyticsService'
import analyticsService from '../../services/analyticsService'

interface AnalyticsSummaryProps {
    teamAnalytics?: TeamAnalytics
    loading?: boolean
}

const AnalyticsSummary: React.FC<AnalyticsSummaryProps> = ({ teamAnalytics, loading }) => {
    if (loading) {
        return (
            <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                {[...Array(4)].map((_, i) => (
                    <div key={i} className="bg-white p-6 rounded-lg shadow animate-pulse">
                        <div className="h-8 bg-gray-200 rounded mb-2"></div>
                        <div className="h-4 bg-gray-200 rounded"></div>
                    </div>
                ))}
            </div>
        )
    }

    if (!teamAnalytics) {
        return (
            <div className="bg-gray-50 p-6 rounded-lg text-center text-gray-500">
                No analytics data available
            </div>
        )
    }

    const summaryCards = [
        {
            title: 'Total Learners',
            value: teamAnalytics.learner_count.toString(),
            icon: '👥',
            color: 'blue',
            description: 'Active learners in team'
        },
        {
            title: 'Completion Rate',
            value: `${Math.round(teamAnalytics.overall_completion_rate * 100)}%`,
            icon: '✅',
            color: 'green',
            description: 'Overall module completion',
            trend: teamAnalytics.overall_completion_rate > 0.8 ? 'up' : teamAnalytics.overall_completion_rate > 0.5 ? 'stable' : 'down'
        },
        {
            title: 'Pass Rate',
            value: `${Math.round(teamAnalytics.overall_pass_rate * 100)}%`,
            icon: '🎯',
            color: 'purple',
            description: 'Assessment pass rate',
            trend: teamAnalytics.overall_pass_rate > 0.8 ? 'up' : teamAnalytics.overall_pass_rate > 0.6 ? 'stable' : 'down'
        },
        {
            title: 'Learning Time',
            value: analyticsService.formatDuration(teamAnalytics.total_learning_time_seconds),
            icon: '⏱️',
            color: 'orange',
            description: 'Total time invested'
        }
    ]

    const getColorClasses = (color: string) => {
        const colors = {
            blue: 'bg-blue-50 text-blue-600 border-blue-200',
            green: 'bg-green-50 text-green-600 border-green-200',
            purple: 'bg-purple-50 text-purple-600 border-purple-200',
            orange: 'bg-orange-50 text-orange-600 border-orange-200'
        }
        return colors[color as keyof typeof colors] || colors.blue
    }

    const getTrendIcon = (trend?: string) => {
        switch (trend) {
            case 'up': return <span className="text-green-500">↗️</span>
            case 'down': return <span className="text-red-500">↘️</span>
            case 'stable': return <span className="text-yellow-500">➡️</span>
            default: return null
        }
    }

    return (
        <div className="space-y-6">
            {/* Team Header */}
            <div className="bg-white p-6 rounded-lg shadow">
                <div className="flex items-center justify-between">
                    <div>
                        <h2 className="text-2xl font-bold text-gray-900">{teamAnalytics.team_name}</h2>
                        <p className="text-gray-600 mt-1">Analytics Dashboard</p>
                    </div>
                    <div className="text-right">
                        <div className="text-sm text-gray-500">
                            {teamAnalytics.date_range.start_date && teamAnalytics.date_range.end_date ? (
                                <>
                                    {new Date(teamAnalytics.date_range.start_date).toLocaleDateString()} - {' '}
                                    {new Date(teamAnalytics.date_range.end_date).toLocaleDateString()}
                                </>
                            ) : (
                                'All time data'
                            )}
                        </div>
                    </div>
                </div>
            </div>

            {/* Summary Cards */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                {summaryCards.map((card, index) => (
                    <div
                        key={index}
                        className={`p-6 rounded-lg border-2 ${getColorClasses(card.color)} transition-all duration-200 hover:shadow-md`}
                    >
                        <div className="flex items-center justify-between mb-2">
                            <div className="text-2xl">{card.icon}</div>
                            {card.trend && getTrendIcon(card.trend)}
                        </div>
                        <div className="text-3xl font-bold mb-1">{card.value}</div>
                        <div className="text-sm font-medium mb-1">{card.title}</div>
                        <div className="text-xs opacity-75">{card.description}</div>
                    </div>
                ))}
            </div>

            {/* Quick Insights */}
            <div className="bg-white p-6 rounded-lg shadow">
                <h3 className="text-lg font-semibold mb-4">Quick Insights</h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div className="space-y-2">
                        <h4 className="font-medium text-gray-700">Content Performance</h4>
                        <div className="text-sm text-gray-600">
                            <div>📚 {teamAnalytics.module_analytics.length} learning modules</div>
                            <div>📝 {teamAnalytics.assessment_analytics.length} assessments</div>
                            <div>
                                ⭐ Best performing module: {
                                    teamAnalytics.module_analytics.length > 0
                                        ? teamAnalytics.module_analytics
                                            .sort((a, b) => b.completion_metrics.completion_rate - a.completion_metrics.completion_rate)[0]
                                            ?.module_title || 'N/A'
                                        : 'N/A'
                                }
                            </div>
                        </div>
                    </div>
                    <div className="space-y-2">
                        <h4 className="font-medium text-gray-700">Engagement Metrics</h4>
                        <div className="text-sm text-gray-600">
                            <div>
                                ⏱️ Avg session time: {
                                    teamAnalytics.module_analytics.length > 0
                                        ? analyticsService.formatDuration(
                                            Math.round(
                                                teamAnalytics.module_analytics.reduce(
                                                    (sum, m) => sum + m.time_metrics.average_time_seconds, 0
                                                ) / teamAnalytics.module_analytics.length
                                            )
                                        )
                                        : 'N/A'
                                }
                            </div>
                            <div>
                                🎯 Avg assessment score: {
                                    teamAnalytics.assessment_analytics.length > 0
                                        ? Math.round(
                                            teamAnalytics.assessment_analytics.reduce(
                                                (sum, a) => sum + a.performance_metrics.average_score, 0
                                            ) / teamAnalytics.assessment_analytics.length
                                        ) + '%'
                                        : 'N/A'
                                }
                            </div>
                            <div>
                                📈 Engagement level: {
                                    teamAnalytics.overall_completion_rate > 0.8 ? 'High' :
                                        teamAnalytics.overall_completion_rate > 0.5 ? 'Medium' : 'Low'
                                }
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    )
}

export default AnalyticsSummary