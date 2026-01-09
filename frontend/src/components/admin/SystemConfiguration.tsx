import React, { useState, useEffect } from 'react'
import { adminService, SystemConfig, SystemConfigUpdate } from '../../services/adminService'

const SystemConfiguration: React.FC = () => {
    const [config, setConfig] = useState<SystemConfig | null>(null)
    const [formData, setFormData] = useState<SystemConfigUpdate>({})
    const [loading, setLoading] = useState(true)
    const [saving, setSaving] = useState(false)
    const [success, setSuccess] = useState<string | null>(null)
    const [error, setError] = useState<string | null>(null)

    useEffect(() => {
        fetchConfig()
    }, [])

    const fetchConfig = async () => {
        try {
            setLoading(true)
            const configData = await adminService.getSystemConfig()
            setConfig(configData)
            setFormData(configData)
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to load system configuration')
        } finally {
            setLoading(false)
        }
    }

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault()

        try {
            setSaving(true)
            setError(null)
            setSuccess(null)

            const updatedConfig = await adminService.updateSystemConfig(formData)
            setConfig(updatedConfig)
            setSuccess('System configuration updated successfully!')
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to update system configuration')
        } finally {
            setSaving(false)
        }
    }

    const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        const { name, value, type, checked } = e.target
        setFormData(prev => ({
            ...prev,
            [name]: type === 'checkbox' ? checked : type === 'number' ? parseInt(value) : value,
        }))
    }

    const handleReset = () => {
        if (config) {
            setFormData(config)
            setSuccess(null)
            setError(null)
        }
    }

    if (loading) {
        return (
            <div className="flex justify-center items-center py-12">
                <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
            </div>
        )
    }

    return (
        <div className="space-y-6">
            <div className="bg-white shadow rounded-lg">
                <div className="px-6 py-4 border-b border-gray-200">
                    <h2 className="text-lg font-medium text-gray-900">System Configuration</h2>
                    <p className="mt-1 text-sm text-gray-600">
                        Configure global system settings and defaults
                    </p>
                </div>

                <div className="p-6">
                    <form onSubmit={handleSubmit} className="space-y-6">
                        {/* File Upload Settings */}
                        <div className="border-b border-gray-200 pb-6">
                            <h3 className="text-lg font-medium text-gray-900 mb-4">File Upload Settings</h3>

                            <div>
                                <label htmlFor="max_file_upload_size" className="block text-sm font-medium text-gray-700">
                                    Maximum File Upload Size (bytes)
                                </label>
                                <input
                                    type="number"
                                    id="max_file_upload_size"
                                    name="max_file_upload_size"
                                    value={formData.max_file_upload_size || ''}
                                    onChange={handleInputChange}
                                    className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                                />
                                <p className="mt-1 text-sm text-gray-500">
                                    Current: {((formData.max_file_upload_size || 0) / 1024 / 1024).toFixed(1)} MB
                                </p>
                            </div>
                        </div>

                        {/* Session Settings */}
                        <div className="border-b border-gray-200 pb-6">
                            <h3 className="text-lg font-medium text-gray-900 mb-4">Session Settings</h3>

                            <div>
                                <label htmlFor="session_timeout_minutes" className="block text-sm font-medium text-gray-700">
                                    Session Timeout (minutes)
                                </label>
                                <input
                                    type="number"
                                    id="session_timeout_minutes"
                                    name="session_timeout_minutes"
                                    value={formData.session_timeout_minutes || ''}
                                    onChange={handleInputChange}
                                    className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                                />
                                <p className="mt-1 text-sm text-gray-500">
                                    Current: {((formData.session_timeout_minutes || 0) / 60).toFixed(1)} hours
                                </p>
                            </div>
                        </div>

                        {/* Assessment Settings */}
                        <div className="border-b border-gray-200 pb-6">
                            <h3 className="text-lg font-medium text-gray-900 mb-4">Assessment Settings</h3>

                            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                                <div>
                                    <label htmlFor="max_assessment_attempts" className="block text-sm font-medium text-gray-700">
                                        Default Maximum Attempts
                                    </label>
                                    <input
                                        type="number"
                                        id="max_assessment_attempts"
                                        name="max_assessment_attempts"
                                        value={formData.max_assessment_attempts || ''}
                                        onChange={handleInputChange}
                                        min="1"
                                        className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                                    />
                                </div>

                                <div>
                                    <label htmlFor="default_pass_percentage" className="block text-sm font-medium text-gray-700">
                                        Default Pass Percentage
                                    </label>
                                    <input
                                        type="number"
                                        id="default_pass_percentage"
                                        name="default_pass_percentage"
                                        value={formData.default_pass_percentage || ''}
                                        onChange={handleInputChange}
                                        min="0"
                                        max="100"
                                        className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                                    />
                                </div>
                            </div>
                        </div>

                        {/* Feature Toggles */}
                        <div className="border-b border-gray-200 pb-6">
                            <h3 className="text-lg font-medium text-gray-900 mb-4">Feature Toggles</h3>

                            <div className="space-y-4">
                                <div className="flex items-center">
                                    <input
                                        type="checkbox"
                                        id="enable_audit_logging"
                                        name="enable_audit_logging"
                                        checked={formData.enable_audit_logging || false}
                                        onChange={handleInputChange}
                                        className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
                                    />
                                    <label htmlFor="enable_audit_logging" className="ml-2 block text-sm text-gray-900">
                                        Enable Audit Logging
                                    </label>
                                </div>

                                <div className="flex items-center">
                                    <input
                                        type="checkbox"
                                        id="enable_time_tracking"
                                        name="enable_time_tracking"
                                        checked={formData.enable_time_tracking || false}
                                        onChange={handleInputChange}
                                        className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
                                    />
                                    <label htmlFor="enable_time_tracking" className="ml-2 block text-sm text-gray-900">
                                        Enable Time Tracking
                                    </label>
                                </div>

                                <div className="flex items-center">
                                    <input
                                        type="checkbox"
                                        id="maintenance_mode"
                                        name="maintenance_mode"
                                        checked={formData.maintenance_mode || false}
                                        onChange={handleInputChange}
                                        className="h-4 w-4 text-red-600 focus:ring-red-500 border-gray-300 rounded"
                                    />
                                    <label htmlFor="maintenance_mode" className="ml-2 block text-sm text-gray-900">
                                        Maintenance Mode
                                    </label>
                                    {formData.maintenance_mode && (
                                        <span className="ml-2 inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-red-100 text-red-800">
                                            ⚠️ System will be unavailable to users
                                        </span>
                                    )}
                                </div>
                            </div>
                        </div>

                        {/* Success Message */}
                        {success && (
                            <div className="bg-green-50 border border-green-200 rounded-md p-4">
                                <div className="flex">
                                    <div className="flex-shrink-0">
                                        <svg className="h-5 w-5 text-green-400" viewBox="0 0 20 20" fill="currentColor">
                                            <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                                        </svg>
                                    </div>
                                    <div className="ml-3">
                                        <p className="text-sm font-medium text-green-800">{success}</p>
                                    </div>
                                </div>
                            </div>
                        )}

                        {/* Error Message */}
                        {error && (
                            <div className="bg-red-50 border border-red-200 rounded-md p-4">
                                <div className="flex">
                                    <div className="flex-shrink-0">
                                        <svg className="h-5 w-5 text-red-400" viewBox="0 0 20 20" fill="currentColor">
                                            <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
                                        </svg>
                                    </div>
                                    <div className="ml-3">
                                        <p className="text-sm font-medium text-red-800">{error}</p>
                                    </div>
                                </div>
                            </div>
                        )}

                        {/* Action Buttons */}
                        <div className="flex justify-end space-x-3">
                            <button
                                type="button"
                                onClick={handleReset}
                                className="py-2 px-4 border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
                            >
                                Reset
                            </button>
                            <button
                                type="submit"
                                disabled={saving}
                                className="py-2 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:opacity-50 disabled:cursor-not-allowed"
                            >
                                {saving ? (
                                    <>
                                        <svg className="animate-spin -ml-1 mr-3 h-5 w-5 text-white inline" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                                            <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                                            <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                                        </svg>
                                        Saving...
                                    </>
                                ) : (
                                    'Save Configuration'
                                )}
                            </button>
                        </div>
                    </form>
                </div>
            </div>
        </div>
    )
}

export default SystemConfiguration