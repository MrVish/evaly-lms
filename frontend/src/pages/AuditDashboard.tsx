import React, { useState } from 'react'
import { AuditLogViewer } from '../components/audit/AuditLogViewer'
import { ContentChangeLogViewer } from '../components/audit/ContentChangeLogViewer'
import { ActivitySummary } from '../components/audit/ActivitySummary'

type TabType = 'audit-logs' | 'content-changes' | 'activity-summary'

export const AuditDashboard: React.FC = () => {
    const [activeTab, setActiveTab] = useState<TabType>('audit-logs')
    const [summaryType, setSummaryType] = useState<'user' | 'team'>('team')
    const [summaryId, setSummaryId] = useState('')

    const tabs = [
        { id: 'audit-logs' as TabType, label: 'Audit Logs', description: 'View all system activity logs' },
        { id: 'content-changes' as TabType, label: 'Content Changes', description: 'Track content modifications' },
        { id: 'activity-summary' as TabType, label: 'Activity Summary', description: 'View activity summaries' }
    ]

    return (
        <div className="min-h-screen bg-gray-50">
            <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
                {/* Header */}
                <div className="mb-8">
                    <h1 className="text-3xl font-bold text-gray-900">Audit Dashboard</h1>
                    <p className="mt-2 text-gray-600">
                        Monitor system activity, track changes, and analyze user behavior
                    </p>
                </div>

                {/* Tab Navigation */}
                <div className="mb-8">
                    <div className="border-b border-gray-200">
                        <nav className="-mb-px flex space-x-8">
                            {tabs.map((tab) => (
                                <button
                                    key={tab.id}
                                    onClick={() => setActiveTab(tab.id)}
                                    className={`py-2 px-1 border-b-2 font-medium text-sm ${activeTab === tab.id
                                            ? 'border-blue-500 text-blue-600'
                                            : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                                        }`}
                                >
                                    {tab.label}
                                </button>
                            ))}
                        </nav>
                    </div>

                    {/* Tab Description */}
                    <div className="mt-4">
                        <p className="text-sm text-gray-600">
                            {tabs.find(tab => tab.id === activeTab)?.description}
                        </p>
                    </div>
                </div>

                {/* Tab Content */}
                <div className="space-y-6">
                    {activeTab === 'audit-logs' && (
                        <AuditLogViewer className="w-full" />
                    )}

                    {activeTab === 'content-changes' && (
                        <ContentChangeLogViewer className="w-full" />
                    )}

                    {activeTab === 'activity-summary' && (
                        <div className="space-y-6">
                            {/* Summary Controls */}
                            <div className="bg-white rounded-lg shadow p-6">
                                <h2 className="text-lg font-medium text-gray-900 mb-4">Activity Summary Configuration</h2>
                                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                                    <div>
                                        <label className="block text-sm font-medium text-gray-700 mb-1">
                                            Summary Type
                                        </label>
                                        <select
                                            value={summaryType}
                                            onChange={(e) => setSummaryType(e.target.value as 'user' | 'team')}
                                            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                                        >
                                            <option value="user">User Activity</option>
                                            <option value="team">Team Activity</option>
                                        </select>
                                    </div>
                                    <div>
                                        <label className="block text-sm font-medium text-gray-700 mb-1">
                                            {summaryType === 'user' ? 'User ID' : 'Team ID'}
                                        </label>
                                        <input
                                            type="text"
                                            value={summaryId}
                                            onChange={(e) => setSummaryId(e.target.value)}
                                            placeholder={`Enter ${summaryType} ID`}
                                            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                                        />
                                    </div>
                                    <div className="flex items-end">
                                        <button
                                            onClick={() => {
                                                // Force re-render by updating key
                                                const summaryElement = document.getElementById('activity-summary')
                                                if (summaryElement) {
                                                    summaryElement.style.display = 'none'
                                                    setTimeout(() => {
                                                        summaryElement.style.display = 'block'
                                                    }, 100)
                                                }
                                            }}
                                            disabled={!summaryId.trim()}
                                            className="w-full px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:opacity-50 disabled:cursor-not-allowed"
                                        >
                                            Load Summary
                                        </button>
                                    </div>
                                </div>
                            </div>

                            {/* Activity Summary */}
                            {summaryId.trim() && (
                                <div id="activity-summary">
                                    <ActivitySummary
                                        key={`${summaryType}-${summaryId}`}
                                        type={summaryType}
                                        id={summaryId}
                                        className="w-full"
                                    />
                                </div>
                            )}
                        </div>
                    )}
                </div>

                {/* Help Section */}
                <div className="mt-12 bg-blue-50 rounded-lg p-6">
                    <h3 className="text-lg font-medium text-blue-900 mb-2">About Audit Logging</h3>
                    <div className="text-sm text-blue-800 space-y-2">
                        <p>
                            The audit system maintains comprehensive logs of all user actions and system events to ensure accountability and compliance.
                        </p>
                        <ul className="list-disc list-inside space-y-1 ml-4">
                            <li><strong>Audit Logs:</strong> Track all user actions including logins, content creation, and administrative changes</li>
                            <li><strong>Content Changes:</strong> Monitor modifications to learning modules with detailed before/after comparisons</li>
                            <li><strong>Activity Summaries:</strong> Analyze user and team activity patterns over time</li>
                            <li><strong>Immutable Records:</strong> All audit entries are permanent and cannot be modified or deleted</li>
                        </ul>
                    </div>
                </div>
            </div>
        </div>
    )
}