import React, { useState } from 'react'
import analyticsService, { AnalyticsFilters } from '../../services/analyticsService'

interface ScheduledReportsProps {
    filters: AnalyticsFilters
}

interface ScheduleConfig {
    name: string
    reportType: string
    format: string
    frequency: string
    recipients: string[]
    enabled: boolean
}

const ScheduledReports: React.FC<ScheduledReportsProps> = ({ filters }) => {
    const [showCreateForm, setShowCreateForm] = useState(false)
    const [scheduleConfig, setScheduleConfig] = useState<ScheduleConfig>({
        name: '',
        reportType: 'comprehensive',
        format: 'csv',
        frequency: 'weekly',
        recipients: [],
        enabled: true
    })
    const [recipientEmail, setRecipientEmail] = useState('')
    const [isCreating, setIsCreating] = useState(false)
    const [createError, setCreateError] = useState<string | null>(null)
    const [createSuccess, setCreateSuccess] = useState<string | null>(null)

    const frequencyOptions = [
        { value: 'daily', label: 'Daily', cron: '0 9 * * *' },
        { value: 'weekly', label: 'Weekly (Monday)', cron: '0 9 * * 1' },
        { value: 'monthly', label: 'Monthly (1st)', cron: '0 9 1 * *' },
        { value: 'quarterly', label: 'Quarterly', cron: '0 9 1 */3 *' }
    ]

    const addRecipient = () => {
        if (recipientEmail && !scheduleConfig.recipients.includes(recipientEmail)) {
            setScheduleConfig(prev => ({
                ...prev,
                recipients: [...prev.recipients, recipientEmail]
            }))
            setRecipientEmail('')
        }
    }

    const removeRecipient = (email: string) => {
        setScheduleConfig(prev => ({
            ...prev,
            recipients: prev.recipients.filter(r => r !== email)
        }))
    }

    const handleCreateSchedule = async () => {
        try {
            setIsCreating(true)
            setCreateError(null)
            setCreateSuccess(null)

            const frequency = frequencyOptions.find(f => f.value === scheduleConfig.frequency)
            if (!frequency) {
                throw new Error('Invalid frequency selected')
            }

            const scheduledReportConfig = {
                name: scheduleConfig.name,
                report_config: {
                    report_type: scheduleConfig.reportType as any,
                    filters,
                    include_charts: true,
                    format: scheduleConfig.format as any
                },
                cron_expression: frequency.cron,
                recipients: scheduleConfig.recipients,
                enabled: scheduleConfig.enabled
            }

            const result = await analyticsService.scheduleReport(scheduledReportConfig)

            setCreateSuccess(`Report "${scheduleConfig.name}" scheduled successfully!`)
            setShowCreateForm(false)
            setScheduleConfig({
                name: '',
                reportType: 'comprehensive',
                format: 'csv',
                frequency: 'weekly',
                recipients: [],
                enabled: true
            })
        } catch (err) {
            setCreateError(err instanceof Error ? err.message : 'Failed to schedule report')
        } finally {
            setIsCreating(false)
        }
    }

    return (
        <div className="bg-white rounded-lg shadow p-6">
            <div className="flex justify-between items-center mb-4">
                <h3 className="text-lg font-semibold">Scheduled Reports</h3>
                <button
                    onClick={() => setShowCreateForm(!showCreateForm)}
                    className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
                >
                    {showCreateForm ? 'Cancel' : 'Schedule New Report'}
                </button>
            </div>

            {createSuccess && (
                <div className="bg-green-50 border border-green-200 rounded-md p-3 mb-4">
                    <div className="text-green-800 text-sm">{createSuccess}</div>
                </div>
            )}

            {createError && (
                <div className="bg-red-50 border border-red-200 rounded-md p-3 mb-4">
                    <div className="text-red-800 text-sm">{createError}</div>
                </div>
            )}

            {showCreateForm && (
                <div className="border rounded-lg p-4 mb-6 bg-gray-50">
                    <h4 className="font-medium mb-4">Create Scheduled Report</h4>

                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-2">
                                Report Name
                            </label>
                            <input
                                type="text"
                                value={scheduleConfig.name}
                                onChange={(e) => setScheduleConfig(prev => ({ ...prev, name: e.target.value }))}
                                placeholder="e.g., Weekly Team Performance Report"
                                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                            />
                        </div>

                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-2">
                                Report Type
                            </label>
                            <select
                                value={scheduleConfig.reportType}
                                onChange={(e) => setScheduleConfig(prev => ({ ...prev, reportType: e.target.value }))}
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
                                value={scheduleConfig.format}
                                onChange={(e) => setScheduleConfig(prev => ({ ...prev, format: e.target.value }))}
                                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                            >
                                <option value="csv">CSV</option>
                                <option value="excel">Excel</option>
                                <option value="json">JSON</option>
                            </select>
                        </div>

                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-2">
                                Frequency
                            </label>
                            <select
                                value={scheduleConfig.frequency}
                                onChange={(e) => setScheduleConfig(prev => ({ ...prev, frequency: e.target.value }))}
                                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                            >
                                {frequencyOptions.map(option => (
                                    <option key={option.value} value={option.value}>
                                        {option.label}
                                    </option>
                                ))}
                            </select>
                        </div>
                    </div>

                    {/* Recipients */}
                    <div className="mb-4">
                        <label className="block text-sm font-medium text-gray-700 mb-2">
                            Email Recipients
                        </label>
                        <div className="flex space-x-2 mb-2">
                            <input
                                type="email"
                                value={recipientEmail}
                                onChange={(e) => setRecipientEmail(e.target.value)}
                                placeholder="Enter email address"
                                className="flex-1 px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                                onKeyPress={(e) => e.key === 'Enter' && addRecipient()}
                            />
                            <button
                                onClick={addRecipient}
                                className="px-4 py-2 bg-gray-600 text-white rounded hover:bg-gray-700"
                            >
                                Add
                            </button>
                        </div>

                        {scheduleConfig.recipients.length > 0 && (
                            <div className="flex flex-wrap gap-2">
                                {scheduleConfig.recipients.map((email, index) => (
                                    <span
                                        key={index}
                                        className="inline-flex items-center px-3 py-1 rounded-full text-sm bg-blue-100 text-blue-800"
                                    >
                                        {email}
                                        <button
                                            onClick={() => removeRecipient(email)}
                                            className="ml-2 text-blue-600 hover:text-blue-800"
                                        >
                                            ×
                                        </button>
                                    </span>
                                ))}
                            </div>
                        )}
                    </div>

                    {/* Enable/Disable */}
                    <div className="mb-4">
                        <label className="flex items-center">
                            <input
                                type="checkbox"
                                checked={scheduleConfig.enabled}
                                onChange={(e) => setScheduleConfig(prev => ({ ...prev, enabled: e.target.checked }))}
                                className="mr-2"
                            />
                            <span className="text-sm text-gray-700">Enable this scheduled report</span>
                        </label>
                    </div>

                    <div className="flex justify-end space-x-3">
                        <button
                            onClick={() => setShowCreateForm(false)}
                            className="px-4 py-2 text-gray-600 border border-gray-300 rounded hover:bg-gray-50"
                        >
                            Cancel
                        </button>
                        <button
                            onClick={handleCreateSchedule}
                            disabled={isCreating || !scheduleConfig.name}
                            className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 disabled:opacity-50"
                        >
                            {isCreating ? 'Creating...' : 'Schedule Report'}
                        </button>
                    </div>
                </div>
            )}

            {/* Existing Scheduled Reports */}
            <div>
                <h4 className="font-medium mb-3">Current Scheduled Reports</h4>
                <div className="text-sm text-gray-500 text-center py-8">
                    No scheduled reports configured yet.
                    <br />
                    Create your first scheduled report to automatically receive analytics data.
                </div>
            </div>

            {/* Information Box */}
            <div className="mt-6 bg-blue-50 border border-blue-200 rounded-md p-4">
                <h5 className="font-medium text-blue-800 mb-2">About Scheduled Reports</h5>
                <div className="text-sm text-blue-700 space-y-1">
                    <p>• Reports are automatically generated and sent to specified recipients</p>
                    <p>• All current filters are applied to scheduled reports</p>
                    <p>• Reports include the same data as manual exports</p>
                    <p>• You can pause or modify schedules at any time</p>
                </div>
            </div>
        </div>
    )
}

export default ScheduledReports