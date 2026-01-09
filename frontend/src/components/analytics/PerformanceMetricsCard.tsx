import React from 'react'

interface PerformanceMetricsCardProps {
    metrics: any
}

const PerformanceMetricsCard: React.FC<PerformanceMetricsCardProps> = () => {
    return (
        <div className="relative overflow-hidden bg-gradient-to-br from-purple-50 to-indigo-100 p-6 rounded-xl shadow-lg hover:shadow-xl transition-all duration-300 border border-purple-100">
            {/* Background decoration */}
            <div className="absolute top-0 right-0 -mt-4 -mr-4 w-24 h-24 bg-gradient-to-br from-purple-400 to-indigo-500 rounded-full opacity-10"></div>

            {/* Header */}
            <div className="flex items-center justify-between mb-4">
                <div className="flex items-center space-x-3">
                    <div className="w-10 h-10 bg-gradient-to-r from-purple-500 to-indigo-600 rounded-lg flex items-center justify-center">
                        <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                        </svg>
                    </div>
                    <h3 className="text-lg font-bold text-gray-800">Performance Metrics</h3>
                </div>
                <div className="px-3 py-1 bg-purple-100 text-purple-700 text-xs font-semibold rounded-full">
                    Live
                </div>
            </div>

            {/* Mock metrics */}
            <div className="space-y-4">
                <div className="flex justify-between items-center">
                    <span className="text-sm font-medium text-gray-600">Average Score</span>
                    <div className="flex items-center space-x-2">
                        <div className="w-16 h-2 bg-gray-200 rounded-full overflow-hidden">
                            <div className="w-3/4 h-full bg-gradient-to-r from-green-400 to-green-500 rounded-full"></div>
                        </div>
                        <span className="text-lg font-bold text-green-600">85%</span>
                    </div>
                </div>

                <div className="flex justify-between items-center">
                    <span className="text-sm font-medium text-gray-600">Pass Rate</span>
                    <div className="flex items-center space-x-2">
                        <div className="w-16 h-2 bg-gray-200 rounded-full overflow-hidden">
                            <div className="w-4/5 h-full bg-gradient-to-r from-blue-400 to-blue-500 rounded-full"></div>
                        </div>
                        <span className="text-lg font-bold text-blue-600">92%</span>
                    </div>
                </div>

                <div className="flex justify-between items-center">
                    <span className="text-sm font-medium text-gray-600">Completion Rate</span>
                    <div className="flex items-center space-x-2">
                        <div className="w-16 h-2 bg-gray-200 rounded-full overflow-hidden">
                            <div className="w-5/6 h-full bg-gradient-to-r from-purple-400 to-purple-500 rounded-full"></div>
                        </div>
                        <span className="text-lg font-bold text-purple-600">96%</span>
                    </div>
                </div>
            </div>

            {/* Footer */}
            <div className="mt-6 pt-4 border-t border-purple-200">
                <div className="flex items-center justify-between text-xs text-gray-500">
                    <span>Updated 2 min ago</span>
                    <div className="flex items-center space-x-1">
                        <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse"></div>
                        <span>Real-time</span>
                    </div>
                </div>
            </div>
        </div>
    )
}

export default PerformanceMetricsCard