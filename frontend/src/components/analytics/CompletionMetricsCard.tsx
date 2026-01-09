import React from 'react'
import { CompletionMetrics } from '../../services/analyticsService'

interface CompletionMetricsCardProps {
    metrics: CompletionMetrics
}

const CompletionMetricsCard: React.FC<CompletionMetricsCardProps> = ({ metrics }) => {
    const completionPercentage = Math.round(metrics.completion_rate * 100)

    return (
        <div className="relative overflow-hidden bg-gradient-to-br from-green-50 to-emerald-100 p-6 rounded-xl shadow-lg hover:shadow-xl transition-all duration-300 border border-green-100">
            {/* Background decoration */}
            <div className="absolute top-0 right-0 -mt-4 -mr-4 w-24 h-24 bg-gradient-to-br from-green-400 to-emerald-500 rounded-full opacity-10"></div>

            {/* Header */}
            <div className="flex items-center justify-between mb-6">
                <div className="flex items-center space-x-3">
                    <div className="w-10 h-10 bg-gradient-to-r from-green-500 to-emerald-600 rounded-lg flex items-center justify-center">
                        <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                        </svg>
                    </div>
                    <h5 className="text-lg font-bold text-gray-800">Completion Metrics</h5>
                </div>
                <div className="px-3 py-1 bg-green-100 text-green-700 text-xs font-semibold rounded-full">
                    {completionPercentage}%
                </div>
            </div>

            {/* Completion Rate Circle */}
            <div className="flex items-center justify-center mb-6">
                <div className="relative w-24 h-24">
                    <svg className="w-24 h-24 transform -rotate-90" viewBox="0 0 36 36">
                        <path
                            className="text-green-200"
                            stroke="currentColor"
                            strokeWidth="3"
                            fill="none"
                            d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831"
                        />
                        <path
                            className="text-green-600"
                            stroke="currentColor"
                            strokeWidth="3"
                            strokeDasharray={`${completionPercentage}, 100`}
                            strokeLinecap="round"
                            fill="none"
                            d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831"
                        />
                    </svg>
                    <div className="absolute inset-0 flex items-center justify-center">
                        <div className="text-center">
                            <div className="text-xl font-bold text-green-600">{completionPercentage}%</div>
                            <div className="text-xs text-green-500 font-medium">Complete</div>
                        </div>
                    </div>
                </div>
            </div>

            {/* Detailed Stats */}
            <div className="space-y-3">
                <div className="bg-white/60 backdrop-blur-sm rounded-lg p-3 border border-green-200">
                    <div className="flex justify-between items-center">
                        <div className="flex items-center space-x-2">
                            <div className="w-3 h-3 bg-green-500 rounded-full"></div>
                            <span className="text-sm font-medium text-gray-600">Completed</span>
                        </div>
                        <span className="text-lg font-bold text-green-700">{metrics.completed_learners}</span>
                    </div>
                </div>

                <div className="bg-white/60 backdrop-blur-sm rounded-lg p-3 border border-green-200">
                    <div className="flex justify-between items-center">
                        <div className="flex items-center space-x-2">
                            <div className="w-3 h-3 bg-yellow-500 rounded-full"></div>
                            <span className="text-sm font-medium text-gray-600">In Progress</span>
                        </div>
                        <span className="text-lg font-bold text-yellow-700">{metrics.in_progress_learners}</span>
                    </div>
                </div>

                <div className="bg-white/60 backdrop-blur-sm rounded-lg p-3 border border-green-200">
                    <div className="flex justify-between items-center">
                        <div className="flex items-center space-x-2">
                            <div className="w-3 h-3 bg-gray-400 rounded-full"></div>
                            <span className="text-sm font-medium text-gray-600">Not Started</span>
                        </div>
                        <span className="text-lg font-bold text-gray-700">{metrics.not_started_learners}</span>
                    </div>
                </div>
            </div>

            {/* Footer */}
            <div className="mt-6 pt-4 border-t border-green-200">
                <div className="flex items-center justify-between">
                    <span className="text-sm font-medium text-gray-600">Total Learners</span>
                    <span className="text-xl font-bold text-gray-800">{metrics.total_learners}</span>
                </div>
            </div>
        </div>
    )
}

export default CompletionMetricsCard