/**
 * Authoring Studio Dashboard - Main interface for content authors
 * Requirements: 1.1, 1.2, 1.3, 2.1, 2.4, 2.5
 */

import React, { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import authoringService from '../../services/authoringService'
import { LearningModule } from '../../types/learner'
import { Assessment, QuestionBank, ModuleCreate } from '../../types/authoring'

const AuthoringStudio: React.FC = () => {
    const navigate = useNavigate()

    const [modules, setModules] = useState<LearningModule[]>([])
    const [assessments, setAssessments] = useState<Assessment[]>([])
    const [questionBanks, setQuestionBanks] = useState<QuestionBank[]>([])
    const [isLoading, setIsLoading] = useState(true)
    const [error, setError] = useState<string | null>(null)

    // Modal states
    const [showModuleModal, setShowModuleModal] = useState(false)
    const [moduleForm, setModuleForm] = useState<ModuleCreate>({
        title: '',
        description: ''
    })

    useEffect(() => {
        loadDashboardData()
    }, [])

    const loadDashboardData = async () => {
        try {
            setIsLoading(true)
            const [modulesData, assessmentsData, questionBanksData] = await Promise.all([
                authoringService.getTeamModules(),
                authoringService.getAssessments(),
                authoringService.getQuestionBanks()
            ])

            setModules(modulesData)
            setAssessments(assessmentsData)
            setQuestionBanks(questionBanksData)
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to load dashboard data')
        } finally {
            setIsLoading(false)
        }
    }

    const openModuleModal = () => {
        setModuleForm({ title: '', description: '' })
        setShowModuleModal(true)
    }

    const closeModuleModal = () => {
        setShowModuleModal(false)
        setModuleForm({ title: '', description: '' })
    }

    const createModule = async () => {
        try {
            const newModule = await authoringService.createModule(moduleForm)
            setModules(prev => [...prev, newModule])
            closeModuleModal()
            navigate(`/authoring/modules/${newModule.id}`)
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to create module')
        }
    }

    const deleteModule = async (module: LearningModule) => {
        if (!confirm(`Are you sure you want to delete "${module.title}"?`)) return

        try {
            await authoringService.deleteModule(module.id)
            setModules(prev => prev.filter(m => m.id !== module.id))
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to delete module')
        }
    }

    const formatDate = (dateString: string): string => {
        return new Date(dateString).toLocaleDateString('en-US', {
            year: 'numeric',
            month: 'short',
            day: 'numeric'
        })
    }

    if (isLoading) {
        return (
            <div className="flex items-center justify-center h-64">
                <div className="text-gray-500">Loading authoring studio...</div>
            </div>
        )
    }

    return (
        <div className="h-full flex flex-col">
            {error && (
                <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded mb-4">
                    {error}
                    <button
                        onClick={() => setError(null)}
                        className="float-right text-red-500 hover:text-red-700"
                    >
                        ×
                    </button>
                </div>
            )}

            {/* Header */}
            <div className="bg-white border-b border-gray-200 px-6 py-4">
                <div className="flex items-center justify-between">
                    <div>
                        <h1 className="text-2xl font-bold text-gray-900">Authoring Studio</h1>
                        <p className="text-gray-600">Create and manage learning content</p>
                    </div>

                    <div className="flex items-center space-x-3">
                        <button
                            onClick={() => navigate('/authoring/question-banks')}
                            className="px-4 py-2 border border-gray-300 text-gray-700 rounded hover:bg-gray-50"
                        >
                            Manage Question Banks
                        </button>
                        <button
                            onClick={openModuleModal}
                            className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
                        >
                            New Module
                        </button>
                    </div>
                </div>
            </div>

            {/* Main Content */}
            <div className="flex-1 overflow-y-auto p-6">
                <div className="max-w-7xl mx-auto space-y-8">
                    {/* Quick Stats */}
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                        <div className="bg-white border border-gray-200 rounded-lg p-6">
                            <div className="flex items-center">
                                <div className="flex-1">
                                    <p className="text-sm font-medium text-gray-600">Learning Modules</p>
                                    <p className="text-2xl font-bold text-gray-900">{modules.length}</p>
                                </div>
                                <div className="w-8 h-8 bg-blue-100 rounded-full flex items-center justify-center">
                                    <svg className="w-4 h-4 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.746 0 3.332.477 4.5 1.253v13C19.832 18.477 18.246 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" />
                                    </svg>
                                </div>
                            </div>
                        </div>

                        <div className="bg-white border border-gray-200 rounded-lg p-6">
                            <div className="flex items-center">
                                <div className="flex-1">
                                    <p className="text-sm font-medium text-gray-600">Assessments</p>
                                    <p className="text-2xl font-bold text-gray-900">{assessments.length}</p>
                                </div>
                                <div className="w-8 h-8 bg-green-100 rounded-full flex items-center justify-center">
                                    <svg className="w-4 h-4 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                                    </svg>
                                </div>
                            </div>
                        </div>

                        <div className="bg-white border border-gray-200 rounded-lg p-6">
                            <div className="flex items-center">
                                <div className="flex-1">
                                    <p className="text-sm font-medium text-gray-600">Question Banks</p>
                                    <p className="text-2xl font-bold text-gray-900">{questionBanks.length}</p>
                                </div>
                                <div className="w-8 h-8 bg-purple-100 rounded-full flex items-center justify-center">
                                    <svg className="w-4 h-4 text-purple-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8.228 9c.549-1.165 2.03-2 3.772-2 2.21 0 4 1.343 4 3 0 1.4-1.278 2.575-3.006 2.907-.542.104-.994.54-.994 1.093m0 3h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                                    </svg>
                                </div>
                            </div>
                        </div>
                    </div>

                    {/* Learning Modules */}
                    <div className="bg-white border border-gray-200 rounded-lg">
                        <div className="px-6 py-4 border-b border-gray-200">
                            <div className="flex items-center justify-between">
                                <h2 className="text-lg font-semibold text-gray-900">Learning Modules</h2>
                                <button
                                    onClick={openModuleModal}
                                    className="text-blue-600 hover:text-blue-800 text-sm font-medium"
                                >
                                    Create New Module
                                </button>
                            </div>
                        </div>

                        <div className="divide-y divide-gray-200">
                            {modules.length === 0 ? (
                                <div className="px-6 py-8 text-center text-gray-500">
                                    No modules yet. Create your first learning module to get started.
                                </div>
                            ) : (
                                modules.map((module) => (
                                    <div key={module.id} className="px-6 py-4 hover:bg-gray-50">
                                        <div className="flex items-center justify-between">
                                            <div className="flex-1">
                                                <div className="flex items-center space-x-3">
                                                    <h3 className="text-lg font-medium text-gray-900">{module.title}</h3>
                                                    <span className={`px-2 py-1 rounded-full text-xs font-medium ${authoringService.getStatusColor(module.status)
                                                        }`}>
                                                        {module.status}
                                                    </span>
                                                </div>
                                                {module.description && (
                                                    <p className="text-gray-600 mt-1">{module.description}</p>
                                                )}
                                                <div className="flex items-center space-x-4 mt-2 text-sm text-gray-500">
                                                    <span>Created {formatDate(module.created_at)}</span>
                                                    <span>Updated {formatDate(module.updated_at)}</span>
                                                </div>
                                            </div>

                                            <div className="flex items-center space-x-3">
                                                <button
                                                    onClick={() => navigate(`/authoring/modules/${module.id}/preview`)}
                                                    className="text-gray-600 hover:text-gray-800 text-sm"
                                                >
                                                    Preview
                                                </button>
                                                <button
                                                    onClick={() => navigate(`/authoring/modules/${module.id}`)}
                                                    className="text-blue-600 hover:text-blue-800 text-sm font-medium"
                                                >
                                                    Edit
                                                </button>
                                                {module.status === 'draft' && (
                                                    <button
                                                        onClick={() => deleteModule(module)}
                                                        className="text-red-600 hover:text-red-800 text-sm"
                                                    >
                                                        Delete
                                                    </button>
                                                )}
                                            </div>
                                        </div>
                                    </div>
                                ))
                            )}
                        </div>
                    </div>

                    {/* Assessments */}
                    <div className="bg-white border border-gray-200 rounded-lg">
                        <div className="px-6 py-4 border-b border-gray-200">
                            <div className="flex items-center justify-between">
                                <h2 className="text-lg font-semibold text-gray-900">Assessments</h2>
                                <button
                                    onClick={() => navigate('/authoring/assessments/new')}
                                    className="text-blue-600 hover:text-blue-800 text-sm font-medium"
                                >
                                    Create New Assessment
                                </button>
                            </div>
                        </div>

                        <div className="divide-y divide-gray-200">
                            {assessments.length === 0 ? (
                                <div className="px-6 py-8 text-center text-gray-500">
                                    No assessments yet. Create your first assessment to test learner knowledge.
                                </div>
                            ) : (
                                assessments.map((assessment) => (
                                    <div key={assessment.id} className="px-6 py-4 hover:bg-gray-50">
                                        <div className="flex items-center justify-between">
                                            <div className="flex-1">
                                                <div className="flex items-center space-x-3">
                                                    <h3 className="text-lg font-medium text-gray-900">{assessment.title}</h3>
                                                    <span className={`px-2 py-1 rounded-full text-xs font-medium ${authoringService.getStatusColor(assessment.status)
                                                        }`}>
                                                        {assessment.status}
                                                    </span>
                                                </div>
                                                {assessment.description && (
                                                    <p className="text-gray-600 mt-1">{assessment.description}</p>
                                                )}
                                                <div className="flex items-center space-x-4 mt-2 text-sm text-gray-500">
                                                    <span>{assessment.max_attempts} max attempts</span>
                                                    <span>{assessment.pass_percentage}% pass rate</span>
                                                    <span>Created {formatDate(assessment.created_at)}</span>
                                                </div>
                                            </div>

                                            <div className="flex items-center space-x-3">
                                                <button
                                                    onClick={() => navigate(`/authoring/assessments/${assessment.id}`)}
                                                    className="text-blue-600 hover:text-blue-800 text-sm font-medium"
                                                >
                                                    Edit
                                                </button>
                                            </div>
                                        </div>
                                    </div>
                                ))
                            )}
                        </div>
                    </div>

                    {/* Question Banks */}
                    <div className="bg-white border border-gray-200 rounded-lg">
                        <div className="px-6 py-4 border-b border-gray-200">
                            <div className="flex items-center justify-between">
                                <h2 className="text-lg font-semibold text-gray-900">Question Banks</h2>
                                <button
                                    onClick={() => navigate('/authoring/question-banks')}
                                    className="text-blue-600 hover:text-blue-800 text-sm font-medium"
                                >
                                    Manage Question Banks
                                </button>
                            </div>
                        </div>

                        <div className="divide-y divide-gray-200">
                            {questionBanks.length === 0 ? (
                                <div className="px-6 py-8 text-center text-gray-500">
                                    No question banks yet. Create question banks to organize your assessment questions.
                                </div>
                            ) : (
                                questionBanks.slice(0, 5).map((bank) => (
                                    <div key={bank.id} className="px-6 py-4 hover:bg-gray-50">
                                        <div className="flex items-center justify-between">
                                            <div className="flex-1">
                                                <h3 className="text-lg font-medium text-gray-900">{bank.name}</h3>
                                                {bank.description && (
                                                    <p className="text-gray-600 mt-1">{bank.description}</p>
                                                )}
                                                <div className="text-sm text-gray-500 mt-2">
                                                    Created {formatDate(bank.created_at)}
                                                </div>
                                            </div>
                                        </div>
                                    </div>
                                ))
                            )}

                            {questionBanks.length > 5 && (
                                <div className="px-6 py-4 text-center">
                                    <button
                                        onClick={() => navigate('/authoring/question-banks')}
                                        className="text-blue-600 hover:text-blue-800 text-sm"
                                    >
                                        View all {questionBanks.length} question banks
                                    </button>
                                </div>
                            )}
                        </div>
                    </div>
                </div>
            </div>

            {/* Module Creation Modal */}
            {showModuleModal && (
                <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
                    <div className="bg-white rounded-lg p-6 w-full max-w-md">
                        <h3 className="text-lg font-semibold mb-4">Create New Module</h3>

                        <div className="space-y-4">
                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-1">Title</label>
                                <input
                                    type="text"
                                    value={moduleForm.title}
                                    onChange={(e) => setModuleForm(prev => ({ ...prev, title: e.target.value }))}
                                    className="w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:border-blue-500"
                                    placeholder="Module title"
                                    autoFocus
                                />
                            </div>

                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-1">Description</label>
                                <textarea
                                    value={moduleForm.description}
                                    onChange={(e) => setModuleForm(prev => ({ ...prev, description: e.target.value }))}
                                    className="w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:border-blue-500"
                                    placeholder="Optional description"
                                    rows={3}
                                />
                            </div>
                        </div>

                        <div className="flex justify-end space-x-3 mt-6">
                            <button
                                onClick={closeModuleModal}
                                className="px-4 py-2 border border-gray-300 text-gray-700 rounded hover:bg-gray-50"
                            >
                                Cancel
                            </button>
                            <button
                                onClick={createModule}
                                disabled={!moduleForm.title.trim()}
                                className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 disabled:opacity-50"
                            >
                                Create Module
                            </button>
                        </div>
                    </div>
                </div>
            )}
        </div>
    )
}

export default AuthoringStudio