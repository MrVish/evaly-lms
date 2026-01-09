import React from 'react'
import { PerformanceMetrics, TimeMetrics, CompletionMetrics } from '../../services/analyticsService'

interface AnalyticsChartsProps {
    performanceMetrics?: PerformanceMetrics
    timeMetrics?: TimeMetrics
    completionMetrics?: CompletionMetrics
}

const AnalyticsCharts: React.FC<AnalyticsChartsProps> = ({
    performanceMetrics,
    timeMetrics,
    completionMetrics
}) => {
    const renderScoreDistributionChart = () => {
        if (!performanceMetrics?.score_distribution) return null

        const distribution = performanceMetrics.score_distribution
        const total = Object.values(distribution).reduce((sum, count) => sum + count, 0)

        return (
            <div className="bg-white p-4 rounded-lg shadow">
                <h4 className="font-medium mb-4">Score Distribution</h4>
                <div className="space-y-2">
                    {Object.entries(distribution).map(([range, count]) => {
                        const percentage = total > 0 ? (count / total) * 100 : 0
                        return (
                            <div key={range} className="flex items-center">
                                <div className="w-16 text-sm text-gray-600">{range}%</div>
                                <div className="flex-1 mx-2">
                                    <div className="bg-gray-200 rounded-full h-4">
                                        <div
                                            className="bg-blue-500 h-4 rounded-full transition-all duration-300"
                                            style={{ width: `${percentage}%` }}
                                        />
                                    </div>
                                </div>
                                <div className="w-12 text-sm text-gray-800 text-right">
                                    {count}
                                </div>
                            </div>
                        )
                    })}
                </div>
            </div>
        )
    }

    const renderCompletionChart = () => {
        if (!completionMetrics) return null

        const data = [
            { label: 'Completed', value: completionMetrics.completed_learners, color: 'bg-green-500' },
            { label: 'In Progress', value: completionMetrics.in_progress_learners, color: 'bg-yellow-500' },
            { label: 'Not Started', value: completionMetrics.not_started_learners, color: 'bg-gray-400' }
        ]

        const total = completionMetrics.total_learners

        return (
            <div className="bg-white p-4 rounded-lg shadow">
                <h4 className="font-medium mb-4">Completion Status</h4>

                {/* Pie Chart Representation */}
                <div className="flex justify-center mb-4">
                    <div className="relative w-32 h-32">
                        <svg className="w-32 h-32 transform -rotate-90" viewBox="0 0 36 36">
                            <path
                                className="text-gray-200"
                                stroke="currentColor"
                                strokeWidth="3"
                                fill="none"
                                d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831"
                            />
                            {/* Completion arc */}
                            <path
                                className="text-green-500"
                                stroke="currentColor"
                                strokeWidth="3"
                                strokeDasharray={`${completionMetrics.completion_rate * 100}, 100`}
                                strokeLinecap="round"
                                fill="none"
                                d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831"
                            />
                        </svg>
                        <div className="absolute inset-0 flex items-center justify-center">
                            <div className="text-center">
                                <div className="text-lg font-bold text-green-600">
                                    {Math.round(completionMetrics.completion_rate * 100)}%
                                </div>
                                <div className="text-xs text-gray-500">Complete</div>
                            </div>
                        </div>
                    </div>
                </div>

                {/* Legend */}
                <div className="space-y-2">
                    {data.map((item) => (
                        <div key={item.label} className="flex items-center justify-between">
                            <div className="flex items-center">
                                <div className={`w-3 h-3 rounded-full ${item.color} mr-2`} />
                                <span className="text-sm text-gray-600">{item.label}</span>
                            </div>
                            <span className="text-sm font-medium">{item.value}</span>
                        </div>
                    ))}
                </div>
            </div>
        )
    }

    const renderTimeMetricsChart = () => {
        if (!timeMetrics) return null

        const timeData = [
            { label: 'Min', value: timeMetrics.min_time_seconds, color: 'bg-blue-300' },
            { label: 'Avg', value: timeMetrics.average_time_seconds, color: 'bg-blue-500' },
            { label: 'Med', value: timeMetrics.median_time_seconds, color: 'bg-blue-600' },
            { label: 'Max', value: timeMetrics.max_time_seconds, color: 'bg-blue-800' }
        ]

        const maxValue = Math.max(...timeData.map(d => d.value))

        return (
            <div className="bg-white p-4 rounded-lg shadow">
                <h4 className="font-medium mb-4">Time Distribution</h4>
                <div className="flex items-end justify-between h-32 mb-4">
                    {timeData.map((item) => (
                        <div key={item.label} className="flex flex-col items-center flex-1 mx-1">
                            <div
                                className={`${item.color} rounded-t transition-all duration-300`}
                                style={{
                                    height: `${maxValue > 0 ? (item.value / maxValue) * 100 : 0}%`,
                                    minHeight: '4px'
                                }}
                            />
                            <div className="text-xs text-gray-600 mt-2">{item.label}</div>
                        </div>
                    ))}
                </div>
                <div className="text-center text-xs text-gray-500">
                    Time values in seconds
                </div>
            </div>
        )
    }

    return (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {renderCompletionChart()}
            {renderScoreDistributionChart()}
            {renderTimeMetricsChart()}
        </div>
    )
}

export default AnalyticsCharts