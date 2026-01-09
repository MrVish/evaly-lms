import React, { useState, useEffect } from 'react'
import analyticsService, {
    AnalyticsDashboardData, AnalyticsFilters as AnalyticsFiltersType
} from '../../services/analyticsService'
import CompletionMetricsCard from './CompletionMetricsCard'
import PerformanceMetricsCard from './PerformanceMetricsCard'
import TimeMetricsCard from './TimeMetricsCard'
import QuestionEffectivenessTable from './QuestionEffectivenessTable'
import AnalyticsFilters from './AnalyticsFilters'
import AnalyticsSummary from './AnalyticsSummary'
import AnalyticsCharts from './AnalyticsCharts'
import DataExportPanel from './DataExportPanel'
import VisualizationCharts from './VisualizationCharts'
import ScheduledReports from './ScheduledReports'

interface AnalyticsDashboardProps {
    teamId?: string
    moduleId?: string
    assessmentId?: string
    showFilters?: boolean
}

const AnalyticsDashboard: React.FC<AnalyticsDashboardProps> = ({
    teamId,
    moduleId,
    assessmentId,
    showFilters = true
}) => {
    const [dashboardData, setDashboardData] = useState<AnalyticsDashboardData | null>(null)
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState<string | null>(null)
    const [activeTab, setActiveTab] = useState<string>('overview')
    const [filters, setFilters] = useState<AnalyticsFiltersType>({
        teamId,
        moduleId,
        assessmentId
    })

    useEffect(() => {
        fetchDashboardData()
    }, [filters])

    const fetchDashboardData = async () => {
        try {
            setLoading(true)
            setError(null)

            const data = await analyticsService.getDashboardData(filters)
            setDashboardData(data)
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to fetch analytics data')
        } finally {
            setLoading(false)
        }
    }

    const handleFiltersChange = (newFilters: AnalyticsFiltersType) => {
        setFilters(newFilters)
    }

    const handleExportReport = async (reportType: string) => {
        try {
            const reportConfig = {
                report_type: reportType as any,
                filters,
                include_charts: true,
                format: 'json'
            }

            const report = await analyticsService.generateReport(reportConfig)

            // Create download link
            const dataStr = JSON.stringify(report.data, null, 2)
            const dataBlob = new Blob([dataStr], { type: 'application/json' })
            const url = URL.createObjectURL(dataBlob)

            const link = document.createElement('a')
            link.href = url
            link.download = `analytics-report-${reportType}-${new Date().toISOString().split('T')[0]}.json`
            document.body.appendChild(link)
            link.click()
            document.body.removeChild(link)
            URL.revokeObjectURL(url)
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to generate report')
        }
    }

    if (loading) {
        return (
            <div className="flex items-center justify-center p-12 bg-gradient-to-br from-blue-50 to-indigo-100 rounded-xl">
                <div className="text-center">
                    <div className="relative">
                        <div className="animate-spin rounded-full h-12 w-12 border-4 border-blue-200 border-t-blue-600 mx-auto"></div>
                        <div className="absolute inset-0 rounded-full h-12 w-12 border-4 border-transparent border-t-purple-400 animate-spin" style={{ animationDirection: 'reverse', animationDuration: '1.5s' }}></div>
                    </div>
                    <div className="mt-4 text-lg font-medium text-gray-700">Loading analytics...</div>
                    <div className="mt-2 text-sm text-gray-500">Gathering insights from your data</div>
                </div>
            </div>
        )
    }

    if (error) {
        return (
            <div className="bg-gradient-to-br from-red-50 to-pink-100 border-2 border-red-200 rounded-xl p-6 shadow-lg">
                <div className="flex items-start space-x-4">
                    <div className="flex-shrink-0">
                        <div className="w-10 h-10 bg-gradient-to-r from-red-500 to-pink-600 rounded-full flex items-center justify-center">
                            <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.964-.833-2.732 0L3.732 16.5c-.77.833.192 2.5 1.732 2.5z" />
                            </svg>
                        </div>
                    </div>
                    <div className="flex-1">
                        <h3 className="text-lg font-semibold text-red-800 mb-2">Unable to Load Analytics</h3>
                        <p className="text-red-700 mb-4">{error}</p>
                        <button
                            onClick={fetchDashboardData}
                            className="inline-flex items-center px-4 py-2 bg-gradient-to-r from-red-600 to-pink-600 text-white font-medium rounded-lg hover:from-red-700 hover:to-pink-700 transition-all duration-200 shadow-lg hover:shadow-xl"
                        >
                            <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                            </svg>
                            Try Again
                        </button>
                    </div>
                </div>
            </div>
        )
    }

    if (!dashboardData) {
        return (
            <div className="text-center p-12 bg-gradient-to-br from-gray-50 to-slate-100 rounded-xl border-2 border-dashed border-gray-300">
                <div className="w-16 h-16 bg-gradient-to-r from-gray-400 to-slate-500 rounded-full flex items-center justify-center mx-auto mb-4">
                    <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                    </svg>
                </div>
                <h3 className="text-xl font-semibold text-gray-700 mb-2">No Analytics Data Available</h3>
                <p className="text-gray-500">Start collecting data to see insights here</p>
            </div>
        )
    }

    return (
        <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-indigo-100 p-6">
            <div className="max-w-7xl mx-auto space-y-8">
                {/* Header */}
                <div className="bg-white/80 backdrop-blur-sm rounded-2xl shadow-xl border border-white/20 p-6">
                    <div className="flex justify-between items-center">
                        <div className="flex items-center space-x-4">
                            <div className="w-12 h-12 bg-gradient-to-r from-blue-600 to-purple-600 rounded-xl flex items-center justify-center shadow-lg">
                                <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                                </svg>
                            </div>
                            <div>
                                <h1 className="text-3xl font-bold bg-gradient-to-r from-gray-800 to-gray-600 bg-clip-text text-transparent">
                                    Analytics Dashboard
                                </h1>
                                <p className="text-gray-600 mt-1">Comprehensive insights and performance metrics</p>
                            </div>
                        </div>
                        <div className="flex space-x-3">
                            <button
                                onClick={() => handleExportReport('comprehensive')}
                                className="inline-flex items-center px-6 py-3 bg-gradient-to-r from-blue-600 to-purple-600 text-white font-medium rounded-xl hover:from-blue-700 hover:to-purple-700 transition-all duration-200 shadow-lg hover:shadow-xl transform hover:-translate-y-0.5"
                            >
                                <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                                </svg>
                                Quick Export
                            </button>
                            <button
                                onClick={fetchDashboardData}
                                className="inline-flex items-center px-6 py-3 bg-white text-gray-700 font-medium rounded-xl hover:bg-gray-50 transition-all duration-200 shadow-lg hover:shadow-xl border border-gray-200 transform hover:-translate-y-0.5"
                            >
                                <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                                </svg>
                                Refresh
                            </button>
                        </div>
                    </div>
                </div>

                {/* Filters */}
                {showFilters && (
                    <div className="bg-white/80 backdrop-blur-sm rounded-2xl shadow-xl border border-white/20 p-6">
                        <AnalyticsFilters
                            filters={filters}
                            onChange={handleFiltersChange}
                        />
                    </div>
                )}

                {/* Navigation Tabs */}
                <div className="bg-white/80 backdrop-blur-sm rounded-2xl shadow-xl border border-white/20 overflow-hidden">
                    <nav className="flex">
                        {[
                            { id: 'overview', label: 'Overview', icon: '📊' },
                            { id: 'visualizations', label: 'Charts & Graphs', icon: '📈' },
                            { id: 'export', label: 'Data Export', icon: '💾' },
                            { id: 'scheduled', label: 'Scheduled Reports', icon: '⏰' }
                        ].map((tab) => (
                            <button
                                key={tab.id}
                                onClick={() => setActiveTab(tab.id)}
                                className={`flex-1 py-4 px-6 font-medium text-sm transition-all duration-200 ${activeTab === tab.id
                                    ? 'bg-gradient-to-r from-blue-600 to-purple-600 text-white shadow-lg'
                                    : 'text-gray-600 hover:text-gray-800 hover:bg-gray-50'
                                    }`}
                            >
                                <div className="flex items-center justify-center space-x-2">
                                    <span className="text-lg">{tab.icon}</span>
                                    <span>{tab.label}</span>
                                </div>
                            </button>
                        ))}
                    </nav>
                </div>

                {/* Tab Content */}
                {activeTab === 'overview' && (
                    <div className="space-y-6">
                        {/* Team Summary */}
                        <AnalyticsSummary
                            teamAnalytics={dashboardData.team_analytics}
                            loading={loading}
                        />

                        {/* Analytics Charts */}
                        {dashboardData.team_analytics && (
                            <div>
                                <h3 className="text-lg font-semibold mb-4">Visual Analytics</h3>
                                <AnalyticsCharts
                                    completionMetrics={dashboardData.module_analytics[0]?.completion_metrics}
                                    performanceMetrics={dashboardData.assessment_analytics[0]?.performance_metrics}
                                    timeMetrics={dashboardData.module_analytics[0]?.time_metrics}
                                />
                            </div>
                        )}

                        {/* Module Analytics */}
                        {dashboardData.module_analytics.length > 0 && (
                            <div className="space-y-4">
                                <h3 className="text-lg font-semibold">Module Analytics</h3>
                                {dashboardData.module_analytics.map((module) => (
                                    <div key={module.module_id} className="bg-white rounded-lg shadow p-6">
                                        <h4 className="font-medium mb-4">{module.module_title}</h4>
                                        <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
                                            <CompletionMetricsCard metrics={module.completion_metrics} />
                                            <TimeMetricsCard metrics={module.time_metrics} />
                                            <div className="bg-gray-50 p-4 rounded-lg">
                                                <div className="text-sm font-medium text-gray-700 mb-2">Quick Stats</div>
                                                <div className="space-y-1 text-sm text-gray-600">
                                                    <div>Pages: {module.page_analytics.length}</div>
                                                    <div>Avg Time: {analyticsService.formatDuration(module.time_metrics.average_time_seconds)}</div>
                                                </div>
                                            </div>
                                        </div>
                                    </div>
                                ))}
                            </div>
                        )}

                        {/* Assessment Analytics */}
                        {dashboardData.assessment_analytics.length > 0 && (
                            <div className="space-y-4">
                                <h3 className="text-lg font-semibold">Assessment Analytics</h3>
                                {dashboardData.assessment_analytics.map((assessment) => (
                                    <div key={assessment.assessment_id} className="bg-white rounded-lg shadow p-6">
                                        <h4 className="font-medium mb-4">{assessment.assessment_title}</h4>
                                        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
                                            <PerformanceMetricsCard metrics={assessment.performance_metrics} />
                                            <TimeMetricsCard metrics={assessment.time_metrics} />
                                        </div>
                                    </div>
                                ))}
                            </div>
                        )}

                        {/* Question Effectiveness */}
                        {dashboardData.question_effectiveness.length > 0 && (
                            <div className="bg-white rounded-lg shadow p-6">
                                <div className="flex justify-between items-center mb-4">
                                    <h3 className="text-lg font-semibold">Question Effectiveness Analysis</h3>
                                    <button
                                        onClick={() => handleExportReport('question_effectiveness')}
                                        className="px-3 py-1 text-sm bg-gray-600 text-white rounded hover:bg-gray-700"
                                    >
                                        Export Questions Report
                                    </button>
                                </div>
                                <QuestionEffectivenessTable questions={dashboardData.question_effectiveness} />
                            </div>
                        )}

                        {/* Empty State */}
                        {dashboardData.module_analytics.length === 0 &&
                            dashboardData.assessment_analytics.length === 0 &&
                            dashboardData.question_effectiveness.length === 0 && (
                                <div className="text-center p-8 text-gray-500">
                                    <div className="text-lg mb-2">No analytics data available</div>
                                    <div className="text-sm">Try adjusting your filters or check back later when more data is available.</div>
                                </div>
                            )}
                    </div>
                )}

                {activeTab === 'visualizations' && (
                    <div className="space-y-6">
                        <div className="text-center mb-8">
                            <h3 className="text-2xl font-bold text-gray-800 mb-4 flex items-center justify-center">
                                <span className="text-3xl mr-3">📈</span>
                                Interactive Charts & Graphs
                            </h3>
                            <p className="text-gray-600 max-w-2xl mx-auto">
                                Visual representations of your analytics data with interactive elements and detailed breakdowns.
                            </p>
                        </div>
                        <VisualizationCharts filters={filters} />
                    </div>
                )}

                {activeTab === 'export' && (
                    <div className="space-y-6">
                        <div className="text-center mb-8">
                            <h3 className="text-2xl font-bold text-gray-800 mb-4 flex items-center justify-center">
                                <span className="text-3xl mr-3">💾</span>
                                Data Export & Reporting
                            </h3>
                            <p className="text-gray-600 max-w-2xl mx-auto">
                                Export your analytics data in various formats for further analysis or reporting.
                            </p>
                        </div>
                        <DataExportPanel
                            filters={filters}
                            onExportComplete={(result) => {
                                console.log('Export completed:', result)
                            }}
                        />
                    </div>
                )}

                {activeTab === 'scheduled' && (
                    <div className="space-y-6">
                        <div className="text-center mb-8">
                            <h3 className="text-2xl font-bold text-gray-800 mb-4 flex items-center justify-center">
                                <span className="text-3xl mr-3">⏰</span>
                                Scheduled Reports
                            </h3>
                            <p className="text-gray-600 max-w-2xl mx-auto">
                                Set up automated reports to be generated and delivered on a regular schedule.
                            </p>
                        </div>
                        <ScheduledReports filters={filters} />
                    </div>
                )}
            </div>
        </div>
    )
}

export default AnalyticsDashboard