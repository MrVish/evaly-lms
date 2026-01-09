import React, { useState, useEffect } from 'react'
import analyticsService, { AnalyticsFilters } from '../../services/analyticsService'

interface VisualizationChartsProps {
    filters: AnalyticsFilters
}

interface ChartData {
    chart_type: string
    data: any
}

const VisualizationCharts: React.FC<VisualizationChartsProps> = ({ filters }) => {
    const [completionTrends, setCompletionTrends] = useState<ChartData | null>(null)
    const [performanceDistribution, setPerformanceDistribution] = useState<ChartData | null>(null)
    const [timeAnalytics, setTimeAnalytics] = useState<ChartData | null>(null)
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState<string | null>(null)

    useEffect(() => {
        fetchVisualizationData()
    }, [filters])

    const fetchVisualizationData = async () => {
        try {
            setLoading(true)
            setError(null)

            const [completionData, performanceData, timeData] = await Promise.all([
                analyticsService.getVisualizationData(filters, 'completion_trends'),
                analyticsService.getVisualizationData(filters, 'performance_distribution'),
                analyticsService.getVisualizationData(filters, 'time_analytics')
            ])

            setCompletionTrends(completionData)
            setPerformanceDistribution(performanceData)
            setTimeAnalytics(timeData)
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to fetch visualization data')
        } finally {
            setLoading(false)
        }
    }

    const renderCompletionTrendsChart = () => {
        if (!completionTrends?.data) return null

        const data = completionTrends.data
        const maxLearners = Math.max(...data.map((item: any) => item.total_learners))

        return (
            <div className="bg-white p-6 rounded-lg shadow">
                <h4 className="font-semibold mb-4">Module Completion Trends</h4>
                <div className="space-y-4">
                    {data.map((item: any, index: number) => (
                        <div key={index} className="space-y-2">
                            <div className="flex justify-between items-center">
                                <span className="text-sm font-medium text-gray-700 truncate">
                                    {item.module}
                                </span>
                                <span className="text-sm text-gray-600">
                                    {Math.round(item.completion_rate * 100)}%
                                </span>
                            </div>
                            <div className="w-full bg-gray-200 rounded-full h-3">
                                <div
                                    className="bg-gradient-to-r from-green-400 to-green-600 h-3 rounded-full transition-all duration-300"
                                    style={{ width: `${item.completion_rate * 100}%` }}
                                />
                            </div>
                            <div className="flex justify-between text-xs text-gray-500">
                                <span>{item.completed_learners} completed</span>
                                <span>{item.total_learners} total</span>
                            </div>
                        </div>
                    ))}
                </div>
            </div>
        )
    }

    const renderPerformanceDistributionChart = () => {
        if (!performanceDistribution?.data) return null

        return (
            <div className="bg-white p-6 rounded-lg shadow">
                <h4 className="font-semibold mb-4">Performance Distribution</h4>
                <div className="space-y-6">
                    {performanceDistribution.data.map((assessment: any, index: number) => (
                        <div key={index} className="space-y-3">
                            <div className="flex justify-between items-center">
                                <h5 className="font-medium text-gray-800 truncate">
                                    {assessment.assessment}
                                </h5>
                                <div className="text-sm text-gray-600">
                                    Avg: {Math.round(assessment.average_score)}% |
                                    Pass: {Math.round(assessment.pass_rate * 100)}%
                                </div>
                            </div>

                            {/* Score Distribution Bars */}
                            <div className="space-y-2">
                                {Object.entries(assessment.score_distribution).map(([range, count]: [string, any]) => {
                                    const total = Object.values(assessment.score_distribution).reduce((sum: number, c: any) => sum + c, 0)
                                    const percentage = total > 0 ? (count / total) * 100 : 0

                                    return (
                                        <div key={range} className="flex items-center space-x-3">
                                            <div className="w-12 text-xs text-gray-600">{range}%</div>
                                            <div className="flex-1">
                                                <div className="bg-gray-200 rounded-full h-2">
                                                    <div
                                                        className="bg-blue-500 h-2 rounded-full transition-all duration-300"
                                                        style={{ width: `${percentage}%` }}
                                                    />
                                                </div>
                                            </div>
                                            <div className="w-8 text-xs text-gray-800 text-right">{count}</div>
                                        </div>
                                    )
                                })}
                            </div>
                        </div>
                    ))}
                </div>
            </div>
        )
    }

    const renderTimeAnalyticsChart = () => {
        if (!timeAnalytics?.data) return null

        const { modules, assessments } = timeAnalytics.data
        const allItems = [
            ...modules.map((m: any) => ({ ...m, type: 'Module' })),
            ...assessments.map((a: any) => ({ ...a, type: 'Assessment' }))
        ]

        const maxTime = Math.max(...allItems.map(item => item.average_time))

        return (
            <div className="bg-white p-6 rounded-lg shadow">
                <h4 className="font-semibold mb-4">Time Analytics</h4>

                {/* Average Time Chart */}
                <div className="mb-6">
                    <h5 className="text-sm font-medium text-gray-700 mb-3">Average Time Spent</h5>
                    <div className="space-y-3">
                        {allItems.map((item, index) => (
                            <div key={index} className="space-y-1">
                                <div className="flex justify-between items-center">
                                    <div className="flex items-center space-x-2">
                                        <span className={`px-2 py-1 text-xs rounded ${item.type === 'Module' ? 'bg-blue-100 text-blue-800' : 'bg-green-100 text-green-800'
                                            }`}>
                                            {item.type}
                                        </span>
                                        <span className="text-sm text-gray-700 truncate">{item.title}</span>
                                    </div>
                                    <span className="text-sm text-gray-600">
                                        {analyticsService.formatDuration(item.average_time)}
                                    </span>
                                </div>
                                <div className="w-full bg-gray-200 rounded-full h-2">
                                    <div
                                        className={`h-2 rounded-full transition-all duration-300 ${item.type === 'Module' ? 'bg-blue-500' : 'bg-green-500'
                                            }`}
                                        style={{ width: `${(item.average_time / maxTime) * 100}%` }}
                                    />
                                </div>
                            </div>
                        ))}
                    </div>
                </div>

                {/* Time Distribution Summary */}
                <div className="border-t pt-4">
                    <h5 className="text-sm font-medium text-gray-700 mb-3">Summary</h5>
                    <div className="grid grid-cols-2 gap-4 text-sm">
                        <div>
                            <div className="text-gray-600">Total Modules</div>
                            <div className="font-medium">{modules.length}</div>
                        </div>
                        <div>
                            <div className="text-gray-600">Total Assessments</div>
                            <div className="font-medium">{assessments.length}</div>
                        </div>
                        <div>
                            <div className="text-gray-600">Avg Module Time</div>
                            <div className="font-medium">
                                {modules.length > 0
                                    ? analyticsService.formatDuration(
                                        Math.round(modules.reduce((sum: number, m: any) => sum + m.average_time, 0) / modules.length)
                                    )
                                    : 'N/A'
                                }
                            </div>
                        </div>
                        <div>
                            <div className="text-gray-600">Avg Assessment Time</div>
                            <div className="font-medium">
                                {assessments.length > 0
                                    ? analyticsService.formatDuration(
                                        Math.round(assessments.reduce((sum: number, a: any) => sum + a.average_time, 0) / assessments.length)
                                    )
                                    : 'N/A'
                                }
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        )
    }

    if (loading) {
        return (
            <div className="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-3 gap-6">
                {[1, 2, 3].map((i) => (
                    <div key={i} className="bg-white p-6 rounded-lg shadow animate-pulse">
                        <div className="h-4 bg-gray-200 rounded mb-4"></div>
                        <div className="space-y-3">
                            <div className="h-3 bg-gray-200 rounded"></div>
                            <div className="h-3 bg-gray-200 rounded w-3/4"></div>
                            <div className="h-3 bg-gray-200 rounded w-1/2"></div>
                        </div>
                    </div>
                ))}
            </div>
        )
    }

    if (error) {
        return (
            <div className="bg-red-50 border border-red-200 rounded-md p-4">
                <div className="text-red-800">
                    <strong>Error loading charts:</strong> {error}
                </div>
                <button
                    onClick={fetchVisualizationData}
                    className="mt-2 px-4 py-2 bg-red-600 text-white rounded hover:bg-red-700"
                >
                    Retry
                </button>
            </div>
        )
    }

    return (
        <div className="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-3 gap-6">
            {renderCompletionTrendsChart()}
            {renderPerformanceDistributionChart()}
            {renderTimeAnalyticsChart()}
        </div>
    )
}

export default VisualizationCharts