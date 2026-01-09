import React from 'react'

interface TimeMetricsCardProps {
    metrics: any
}

const TimeMetricsCard: React.FC<TimeMetricsCardProps> = () => {
    return (
        <div className="relative overflow-hidden bg-gradient-to-br from-emerald-50 to-teal-100 p-6 rounded-xl shadow-lg hover:shadow-xl transition-all duration-300 border border-emerald-100">
            {/* Background decoration */}
            <div className="absolute top-0 right-0 -mt-4 -mr-4 w-24 h-24 bg-gradient-to-br from-emerald-400 to-teal-500 rounded-full opacity-10"></div>

            {/* Header */}
            <div className="flex items-center justify-between mb-4">
                <div className="flex items-center space-x-3">
                    <div className="w-10 h-10 bg-gradient-to-r from-emerald-500 to-teal-600 rounded-lg flex items-center justify-center">
                        <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
                        </svg>
                    </div>
                    <h3 className="text-lg font-bold text-gray-800">Time Analytics</h3>
                </div>
                <div className="px-3 py-1 bg-emerald-100 text-emerald-700 text-xs font-semibold rounded-full">
                    Active
                </div>
            </div>

            {/* Mock time metrics */}
            <div className="space-y-4">
                <div className="bg-white/60 backdrop-blur-sm rounded-lg p-4 border border-emerald-200">
                    <div className="flex justify-between items-center mb-2">
                        <span className="text-sm font-medium text-gray-600">Average Session</span>
                        <span className="text-2xl font-bold text-emerald-600">24m</span>
                    </div>
                    <div className="w-full h-2 bg-emerald-200 rounded-full overflow-hidden">
                        <div className="w-3/5 h-full bg-gradient-to-r from-emerald-400 to-emerald-500 rounded-full animate-pulse"></div>
                    </div>
                </div>

                <div className="grid grid-cols-2 gap-3">
                    <div className="text-center">
                        <div className="text-2xl font-bold text-teal-600">156</div>
                        <div className="text-xs text-gray-500 font-medium">Total Hours</div>
                    </div>
                    <div className="text-center">
                        <div className="text-2xl font-bold text-emerald-600">42</div>
                        <div className="text-xs text-gray-500 font-medium">Active Users</div>
                    </div>
                </div>

                <div className="bg-white/60 backdrop-blur-sm rounded-lg p-3 border border-emerald-200">
                    <div className="flex items-center justify-between">
                        <span className="text-sm font-medium text-gray-600">Engagement Rate</span>
                        <div className="flex items-center space-x-2">
                            <div className="flex space-x-1">
                                {[1, 2, 3, 4, 5].map((i) => (
                                    <div key={i} className={`w-1 h-4 rounded-full ${i <= 4 ? 'bg-emerald-400' : 'bg-gray-200'}`}></div>
                                ))}
                            </div>
                            <span className="text-sm font-bold text-emerald-600">High</span>
                        </div>
                    </div>
                </div>
            </div>

            {/* Footer */}
            <div className="mt-6 pt-4 border-t border-emerald-200">
                <div className="flex items-center justify-between text-xs text-gray-500">
                    <span>Last sync: Just now</span>
                    <div className="flex items-center space-x-1">
                        <div className="w-2 h-2 bg-emerald-400 rounded-full animate-bounce"></div>
                        <span>Tracking</span>
                    </div>
                </div>
            </div>
        </div>
    )
}

export default TimeMetricsCard