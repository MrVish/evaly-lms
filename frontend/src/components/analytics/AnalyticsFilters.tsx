import React, { useState, useEffect } from 'react'
import { AnalyticsFilters as AnalyticsFiltersType } from '../../services/analyticsService'

interface AnalyticsFiltersProps {
    filters: AnalyticsFiltersType
    onChange: (filters: AnalyticsFiltersType) => void
}

const AnalyticsFilters: React.FC<AnalyticsFiltersProps> = ({ filters, onChange }) => {
    const [localFilters, setLocalFilters] = useState<AnalyticsFiltersType>(filters)

    useEffect(() => {
        setLocalFilters(filters)
    }, [filters])

    const handleFilterChange = (key: keyof AnalyticsFiltersType, value: string | undefined) => {
        const newFilters = {
            ...localFilters,
            [key]: value || undefined
        }
        setLocalFilters(newFilters)
    }

    const applyFilters = () => {
        onChange(localFilters)
    }

    const clearFilters = () => {
        const clearedFilters: AnalyticsFiltersType = {}
        setLocalFilters(clearedFilters)
        onChange(clearedFilters)
    }

    const formatDateForInput = (dateString?: string) => {
        if (!dateString) return ''
        return new Date(dateString).toISOString().split('T')[0]
    }

    const handleDateChange = (key: 'startDate' | 'endDate', value: string) => {
        const dateValue = value ? new Date(value).toISOString() : undefined
        handleFilterChange(key, dateValue)
    }

    return (
        <div className="bg-white rounded-lg shadow p-4">
            <div className="flex justify-between items-center mb-4">
                <h3 className="text-lg font-medium">Analytics Filters</h3>
                <div className="space-x-2">
                    <button
                        onClick={applyFilters}
                        className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 text-sm"
                    >
                        Apply Filters
                    </button>
                    <button
                        onClick={clearFilters}
                        className="px-4 py-2 bg-gray-600 text-white rounded hover:bg-gray-700 text-sm"
                    >
                        Clear All
                    </button>
                </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                {/* Team ID */}
                <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                        Team ID
                    </label>
                    <input
                        type="text"
                        value={localFilters.teamId || ''}
                        onChange={(e) => handleFilterChange('teamId', e.target.value)}
                        placeholder="Enter team ID"
                        className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                    />
                </div>

                {/* Module ID */}
                <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                        Module ID
                    </label>
                    <input
                        type="text"
                        value={localFilters.moduleId || ''}
                        onChange={(e) => handleFilterChange('moduleId', e.target.value)}
                        placeholder="Enter module ID"
                        className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                    />
                </div>

                {/* Assessment ID */}
                <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                        Assessment ID
                    </label>
                    <input
                        type="text"
                        value={localFilters.assessmentId || ''}
                        onChange={(e) => handleFilterChange('assessmentId', e.target.value)}
                        placeholder="Enter assessment ID"
                        className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                    />
                </div>

                {/* User ID */}
                <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                        User ID
                    </label>
                    <input
                        type="text"
                        value={localFilters.userId || ''}
                        onChange={(e) => handleFilterChange('userId', e.target.value)}
                        placeholder="Enter user ID"
                        className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                    />
                </div>

                {/* Start Date */}
                <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                        Start Date
                    </label>
                    <input
                        type="date"
                        value={formatDateForInput(localFilters.startDate)}
                        onChange={(e) => handleDateChange('startDate', e.target.value)}
                        className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                    />
                </div>

                {/* End Date */}
                <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                        End Date
                    </label>
                    <input
                        type="date"
                        value={formatDateForInput(localFilters.endDate)}
                        onChange={(e) => handleDateChange('endDate', e.target.value)}
                        className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                    />
                </div>

                {/* Question ID */}
                <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                        Question ID
                    </label>
                    <input
                        type="text"
                        value={localFilters.questionId || ''}
                        onChange={(e) => handleFilterChange('questionId', e.target.value)}
                        placeholder="Enter question ID"
                        className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                    />
                </div>
            </div>

            {/* Active Filters Display */}
            {Object.values(localFilters).some(value => value !== undefined && value !== '') && (
                <div className="mt-4 pt-4 border-t border-gray-200">
                    <div className="text-sm font-medium text-gray-700 mb-2">Active Filters:</div>
                    <div className="flex flex-wrap gap-2">
                        {Object.entries(localFilters).map(([key, value]) => {
                            if (!value) return null

                            let displayValue = value
                            if (key === 'startDate' || key === 'endDate') {
                                displayValue = new Date(value).toLocaleDateString()
                            }

                            return (
                                <span
                                    key={key}
                                    className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-blue-100 text-blue-800"
                                >
                                    {key}: {displayValue}
                                    <button
                                        onClick={() => handleFilterChange(key as keyof AnalyticsFiltersType, undefined)}
                                        className="ml-1 text-blue-600 hover:text-blue-800"
                                    >
                                        ×
                                    </button>
                                </span>
                            )
                        })}
                    </div>
                </div>
            )}
        </div>
    )
}

export default AnalyticsFilters