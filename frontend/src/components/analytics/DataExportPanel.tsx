import React, { useState } from 'react'
import analyticsService, { AnalyticsFilters, ReportConfig } from '../../services/analyticsService'

interface DataExportPanelProps {
    filters: AnalyticsFilters
    onExportComplete?: (result: any) => void
}

const DataExportPanel: React.FC<DataExportPanelProps> = ({
    filters,
    onExportComplete
}) => {
    const [exportFormat, setExportFormat] = useState<string>('csv')
    const [reportType, setReportType] = useState<string>('comprehensive')
    const [isExporting, setIsExporting] = useState(false)
    const [exportError, setExportError] = useState<string | null>(null)

    const handleQuickExport = async (type: string, format: string) => {
        try {
            setIsExporting(true)
            setExportError(null)

            const exportRequest = {
                data_type: type,
                filters,
                format: format as any,
                include_headers: true,
                flatten_nested: true
            }

            const result = await analyticsService.exportData(exportRequest)

            if (result.download_url) {
                // Trigger download
                const link = document.createElement('a')
                link.href = result.download_url
                link.download = `${type}_export_${new Date().toISOString().split('T')[0]}.${format}`
                document.body.appendChild(link)
                link.click()
                document.body.removeChild(link)
            }

            onExportComplete?.(result)
        } catch (err) {
            setExportError(err instanceof Error ? err.message : 'Export failed')
        } finally {
            setIsExporting(false)
        }
    }

    const handleCustomExport = async () => {
        try {
            setIsExporting(true)
            setExportError(null)

            const reportConfig: ReportConfig = {
                report_type: reportType as any,
                filters,
                include_charts: true,
                format: exportFormat as any
            }

            const result = await analyticsService.generateReport(reportConfig)

            if (result.download_url) {
                // Trigger download
                window.open(result.download_url, '_blank')
            } else if (result.data) {
                // Handle JSON download
                const dataStr = JSON.stringify(result.data, null, 2)
                const dataBlob = new Blob([dataStr], { type: 'application/json' })
                const url = URL.createObjectURL(dataBlob)

                const link = document.createElement('a')
                link.href = url
                link.download = `${reportType}_report_${new Date().toISOString().split('T')[0]}.json`
                document.body.appendChild(link)
                link.click()
                document.body.removeChild(link)
                URL.revokeObjectURL(url)
            }

            onExportComplete?.(result)
        } catch (err) {
            setExportError(err instanceof Error ? err.message : 'Export failed')
        } finally {
            setIsExporting(false)
        }
    }

    return (
        <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-lg font-semibold mb-4">Data Export & Reports</h3>

            {exportError && (
                <div className="bg-red-50 border border-red-200 rounded-md p-3 mb-4">
                    <div className="text-red-800 text-sm">{exportError}</div>
                </div>
            )}

            {/* Quick Export Buttons */}
            <div className="mb-6">
                <h4 className="font-medium mb-3">Quick Exports</h4>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                    <button
                        onClick={() => handleQuickExport('completion', 'csv')}
                        disabled={isExporting}
                        className="px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700 disabled:opacity-50 text-sm"
                    >
                        Completion CSV
                    </button>
                    <button
                        onClick={() => handleQuickExport('performance', 'csv')}
                        disabled={isExporting}
                        className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 disabled:opacity-50 text-sm"
                    >
                        Performance CSV
                    </button>
                    <button
                        onClick={() => handleQuickExport('time_metrics', 'csv')}
                        disabled={isExporting}
                        className="px-4 py-2 bg-purple-600 text-white rounded hover:bg-purple-700 disabled:opacity-50 text-sm"
                    >
                        Time Analytics CSV
                    </button>
                    <button
                        onClick={() => handleQuickExport('analytics', 'csv')}
                        disabled={isExporting}
                        className="px-4 py-2 bg-gray-600 text-white rounded hover:bg-gray-700 disabled:opacity-50 text-sm"
                    >
                        Full Export CSV
                    </button>
                </div>
            </div>

            {/* Custom Export Configuration */}
            <div className="border-t pt-6">
                <h4 className="font-medium mb-3">Custom Report Generation</h4>

                <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
                    <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">
                            Report Type
                        </label>
                        <select
                            value={reportType}
                            onChange={(e) => setReportType(e.target.value)}
                            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                        >
                            <option value="comprehensive">Comprehensive Report</option>
                            <option value="completion_summary">Completion Summary</option>
                            <option value="performance_summary">Performance Summary</option>
                            <option value="time_analytics">Time Analytics</option>
                            <option value="question_effectiveness">Question Effectiveness</option>
                        </select>
                    </div>

                    <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">
                            Format
                        </label>
                        <select
                            value={exportFormat}
                            onChange={(e) => setExportFormat(e.target.value)}
                            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                        >
                            <option value="json">JSON</option>
                            <option value="csv">CSV</option>
                            <option value="excel">Excel</option>
                        </select>
                    </div>

                    <div className="flex items-end">
                        <button
                            onClick={handleCustomExport}
                            disabled={isExporting}
                            className="w-full px-4 py-2 bg-indigo-600 text-white rounded hover:bg-indigo-700 disabled:opacity-50"
                        >
                            {isExporting ? 'Generating...' : 'Generate Report'}
                        </button>
                    </div>
                </div>

                {/* Report Type Descriptions */}
                <div className="text-sm text-gray-600">
                    <div className="mb-2">
                        <strong>Report Types:</strong>
                    </div>
                    <ul className="space-y-1 ml-4">
                        <li>• <strong>Comprehensive:</strong> All analytics data including completion, performance, and time metrics</li>
                        <li>• <strong>Completion Summary:</strong> Focus on module completion rates and learner progress</li>
                        <li>• <strong>Performance Summary:</strong> Assessment scores, pass rates, and performance trends</li>
                        <li>• <strong>Time Analytics:</strong> Detailed time tracking and engagement metrics</li>
                        <li>• <strong>Question Effectiveness:</strong> Question difficulty and discrimination analysis</li>
                    </ul>
                </div>
            </div>

            {/* Export Status */}
            {isExporting && (
                <div className="mt-4 flex items-center justify-center p-4 bg-blue-50 rounded-md">
                    <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-blue-600 mr-2"></div>
                    <span className="text-blue-800">Generating export...</span>
                </div>
            )}
        </div>
    )
}

export default DataExportPanel