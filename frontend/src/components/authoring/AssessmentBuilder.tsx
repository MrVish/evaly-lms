/**
 * Assessment Builder Component - Create and configure assessments
 * Requirements: 2.1, 2.4, 2.5
 */

import React, { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import authoringService from '../../services/authoringService'
import {
    AssessmentCreate,
    AssessmentWithQuestionBanks,
    QuestionBank
} from '../../types/authoring'
import { LearningModule } from '../../types/learner'

interface AssessmentBuilderProps {
    assessmentId?: string
}

const AssessmentBuilder: React.FC<AssessmentBuilderProps> = ({ assessmentId }) => {
    const navigate = useNavigate()
    const params = useParams()
    const currentAssessmentId = assessmentId || params.assessmentId

    const [assessment, setAssessment] = useState<AssessmentWithQuestionBanks | null>(null)
    const [modules, setModules] = useState<LearningModule[]>([])
    const [availableQuestionBanks, setAvailableQuestionBanks] = useState<QuestionBank[]>([])
    const [isLoading, setIsLoading] = useState(true)
    const [isSaving, setIsSaving] = useState(false)
    const [error, setError] = useState<string | null>(null)
    const [unsavedChanges, setUnsavedChanges] = useState(false)

    // Form state
    const [assessmentForm, setAssessmentForm] = useState<AssessmentCreate>({
        title: '',
        description: '',
        module_id: undefined,
        max_attempts: 3,
        pass_percentage: 70,
        time_limit_seconds: undefined,
        randomization_config: {
            shuffle_questions: true,
            shuffle_options: true
        }
    })

    // Question bank configuration modal
    const [showBankModal, setShowBankModal] = useState(false)
    const [selectedBankId, setSelectedBankId] = useState('')
    const [questionsToSelect, setQuestionsToSelect] = useState(1)

    useEffect(() => {
        loadData()
    }, [currentAssessmentId])

    const loadData = async () => {
        try {
            setIsLoading(true)

            const [modulesData, questionBanksData] = await Promise.all([
                authoringService.getTeamModules(),
                authoringService.getQuestionBanks()
            ])

            setModules(modulesData)
            setAvailableQuestionBanks(questionBanksData)

            if (currentAssessmentId) {
                const assessmentData = await authoringService.getAssessment(currentAssessmentId)
                setAssessment(assessmentData)
                setAssessmentForm({
                    title: assessmentData.title,
                    description: assessmentData.description || '',
                    module_id: assessmentData.module_id || '',
                    max_attempts: assessmentData.max_attempts,
                    pass_percentage: assessmentData.pass_percentage,
                    time_limit_seconds: assessmentData.time_limit_seconds,
                    randomization_config: assessmentData.randomization_config
                })
            }
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to load data')
        } finally {
            setIsLoading(false)
        }
    }

    const handleFormChange = (field: keyof AssessmentCreate, value: any) => {
        setAssessmentForm(prev => ({ ...prev, [field]: value }))
        setUnsavedChanges(true)
    }

    const handleRandomizationChange = (field: string, value: boolean) => {
        setAssessmentForm(prev => ({
            ...prev,
            randomization_config: {
                ...prev.randomization_config,
                [field]: value
            }
        }))
        setUnsavedChanges(true)
    }

    const saveAssessment = async () => {
        try {
            setIsSaving(true)

            // Clean up the form data before sending
            const cleanedForm = {
                ...assessmentForm,
                module_id: assessmentForm.module_id && assessmentForm.module_id.trim() !== ''
                    ? assessmentForm.module_id
                    : undefined,
                description: assessmentForm.description && assessmentForm.description.trim() !== ''
                    ? assessmentForm.description
                    : undefined
            }

            console.log('Saving assessment:', {
                isUpdate: !!currentAssessmentId,
                formData: cleanedForm
            })

            if (currentAssessmentId) {
                const updatedAssessment = await authoringService.updateAssessment(currentAssessmentId, cleanedForm)
                setAssessment(prev => prev ? { ...prev, ...updatedAssessment } : null)
            } else {
                const newAssessment = await authoringService.createAssessment(cleanedForm)
                navigate(`/authoring/assessments/${newAssessment.id}`)
                return
            }

            setUnsavedChanges(false)
        } catch (err) {
            console.error('Assessment save error:', err)
            setError(err instanceof Error ? err.message : 'Failed to save assessment')
        } finally {
            setIsSaving(false)
        }
    }

    const publishAssessment = async () => {
        if (!currentAssessmentId || !assessment) return

        console.log('Publishing assessment:', {
            assessmentId: currentAssessmentId,
            questionBanksCount: assessment.question_banks?.length || 0,
            questionBanks: assessment.question_banks?.map(bank => ({
                id: bank.id,
                name: bank.name,
                questionsCount: bank.questions?.length || 0
            }))
        })

        if (!assessment.question_banks.length) {
            setError('Assessment must have at least one question bank before publishing')
            return
        }

        if (!confirm('Are you sure you want to publish this assessment? Published assessments cannot be modified.')) {
            return
        }

        try {
            setIsSaving(true)
            await authoringService.publishAssessment(currentAssessmentId)
            await loadData() // Reload to get updated status
        } catch (err) {
            console.error('Assessment publish error:', err)
            setError(err instanceof Error ? err.message : 'Failed to publish assessment')
        } finally {
            setIsSaving(false)
        }
    }

    const openBankModal = () => {
        setSelectedBankId('')
        setQuestionsToSelect(1)
        setShowBankModal(true)
    }

    const closeBankModal = () => {
        setShowBankModal(false)
        setSelectedBankId('')
        setQuestionsToSelect(1)
    }

    const addQuestionBank = async () => {
        if (!currentAssessmentId || !selectedBankId) return

        try {
            setIsSaving(true)
            await authoringService.addQuestionBankToAssessment(currentAssessmentId, {
                question_bank_id: selectedBankId,
                questions_to_select: questionsToSelect
            })

            await loadData() // Reload to get updated question banks
            closeBankModal()
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to add question bank')
        } finally {
            setIsSaving(false)
        }
    }

    const removeQuestionBank = async (bankId: string) => {
        if (!currentAssessmentId || !confirm('Remove this question bank from the assessment?')) return

        try {
            setIsSaving(true)
            await authoringService.removeQuestionBankFromAssessment(currentAssessmentId, bankId)
            await loadData() // Reload to get updated question banks
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to remove question bank')
        } finally {
            setIsSaving(false)
        }
    }

    const formatTimeLimit = (seconds?: number): string => {
        if (!seconds) return 'No limit'
        const minutes = Math.floor(seconds / 60)
        const remainingSeconds = seconds % 60
        return remainingSeconds > 0 ? `${minutes}m ${remainingSeconds}s` : `${minutes}m`
    }

    if (isLoading) {
        return (
            <div className="flex items-center justify-center h-64">
                <div className="text-gray-500">Loading assessment...</div>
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
                        <h1 className="text-2xl font-bold text-gray-900">
                            {currentAssessmentId ? 'Edit Assessment' : 'New Assessment'}
                        </h1>
                        {assessment && (
                            <div className="flex items-center space-x-2 mt-1">
                                <span className={`px-2 py-1 rounded-full text-xs font-medium ${authoringService.getStatusColor(assessment.status)
                                    }`}>
                                    {assessment.status}
                                </span>
                                {unsavedChanges && (
                                    <span className="text-sm text-yellow-600">Unsaved changes</span>
                                )}
                            </div>
                        )}
                    </div>

                    <div className="flex items-center space-x-3">
                        <button
                            onClick={saveAssessment}
                            disabled={isSaving}
                            className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 disabled:opacity-50"
                        >
                            {isSaving ? 'Saving...' : 'Save Assessment'}
                        </button>

                        {assessment && assessment.status === 'draft' && (
                            <button
                                onClick={publishAssessment}
                                disabled={isSaving}
                                className="px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700 disabled:opacity-50"
                            >
                                Publish
                            </button>
                        )}
                    </div>
                </div>
            </div>

            {/* Main Content */}
            <div className="flex-1 overflow-y-auto">
                <div className="max-w-4xl mx-auto p-6 space-y-8">
                    {/* Basic Information */}
                    <div className="bg-white border border-gray-200 rounded-lg p-6">
                        <h2 className="text-lg font-semibold text-gray-900 mb-4">Basic Information</h2>

                        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                            <div className="md:col-span-2">
                                <label className="block text-sm font-medium text-gray-700 mb-1">Title</label>
                                <input
                                    type="text"
                                    value={assessmentForm.title}
                                    onChange={(e) => handleFormChange('title', e.target.value)}
                                    className="w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:border-blue-500"
                                    placeholder="Assessment title"
                                />
                            </div>

                            <div className="md:col-span-2">
                                <label className="block text-sm font-medium text-gray-700 mb-1">Description</label>
                                <textarea
                                    value={assessmentForm.description}
                                    onChange={(e) => handleFormChange('description', e.target.value)}
                                    className="w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:border-blue-500"
                                    placeholder="Assessment description (optional)"
                                    rows={3}
                                />
                            </div>

                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-1">Associated Module</label>
                                <select
                                    value={assessmentForm.module_id}
                                    onChange={(e) => handleFormChange('module_id', e.target.value)}
                                    className="w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:border-blue-500"
                                >
                                    <option value="">No module (standalone assessment)</option>
                                    {modules.map((module) => (
                                        <option key={module.id} value={module.id}>
                                            {module.title}
                                        </option>
                                    ))}
                                </select>
                            </div>
                        </div>
                    </div>

                    {/* Configuration */}
                    <div className="bg-white border border-gray-200 rounded-lg p-6">
                        <h2 className="text-lg font-semibold text-gray-900 mb-4">Configuration</h2>

                        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-1">Max Attempts</label>
                                <input
                                    type="number"
                                    min="1"
                                    max="10"
                                    value={assessmentForm.max_attempts}
                                    onChange={(e) => handleFormChange('max_attempts', parseInt(e.target.value))}
                                    className="w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:border-blue-500"
                                />
                            </div>

                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-1">Pass Percentage</label>
                                <input
                                    type="number"
                                    min="0"
                                    max="100"
                                    value={assessmentForm.pass_percentage}
                                    onChange={(e) => handleFormChange('pass_percentage', parseInt(e.target.value))}
                                    className="w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:border-blue-500"
                                />
                            </div>

                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-1">Time Limit (minutes)</label>
                                <input
                                    type="number"
                                    min="0"
                                    value={assessmentForm.time_limit_seconds ? Math.floor(assessmentForm.time_limit_seconds / 60) : ''}
                                    onChange={(e) => {
                                        const minutes = parseInt(e.target.value)
                                        handleFormChange('time_limit_seconds', minutes > 0 ? minutes * 60 : undefined)
                                    }}
                                    className="w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:border-blue-500"
                                    placeholder="No limit"
                                />
                            </div>
                        </div>
                    </div>

                    {/* Randomization Settings */}
                    <div className="bg-white border border-gray-200 rounded-lg p-6">
                        <h2 className="text-lg font-semibold text-gray-900 mb-4">Randomization Settings</h2>

                        <div className="space-y-4">
                            <div className="flex items-center">
                                <input
                                    type="checkbox"
                                    id="shuffle_questions"
                                    checked={assessmentForm.randomization_config.shuffle_questions || false}
                                    onChange={(e) => handleRandomizationChange('shuffle_questions', e.target.checked)}
                                    className="w-4 h-4 text-blue-600 border-gray-300 rounded focus:ring-blue-500"
                                />
                                <label htmlFor="shuffle_questions" className="ml-2 text-sm text-gray-700">
                                    Shuffle question order for each attempt
                                </label>
                            </div>

                            <div className="flex items-center">
                                <input
                                    type="checkbox"
                                    id="shuffle_options"
                                    checked={assessmentForm.randomization_config.shuffle_options || false}
                                    onChange={(e) => handleRandomizationChange('shuffle_options', e.target.checked)}
                                    className="w-4 h-4 text-blue-600 border-gray-300 rounded focus:ring-blue-500"
                                />
                                <label htmlFor="shuffle_options" className="ml-2 text-sm text-gray-700">
                                    Shuffle answer options for each question
                                </label>
                            </div>
                        </div>
                    </div>

                    {/* Question Banks */}
                    {currentAssessmentId && (
                        <div className="bg-white border border-gray-200 rounded-lg p-6">
                            <div className="flex items-center justify-between mb-4">
                                <h2 className="text-lg font-semibold text-gray-900">Question Banks</h2>
                                {assessment?.status === 'draft' && (
                                    <button
                                        onClick={openBankModal}
                                        className="px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700"
                                    >
                                        Add Question Bank
                                    </button>
                                )}
                            </div>

                            {assessment?.question_banks.length === 0 ? (
                                <div className="text-center py-8 text-gray-500">
                                    No question banks configured. Add question banks to define the assessment content.
                                </div>
                            ) : (
                                <div className="space-y-4">
                                    {assessment?.question_banks.map((bank) => (
                                        <div key={bank.id} className="border border-gray-200 rounded p-4">
                                            <div className="flex items-center justify-between">
                                                <div>
                                                    <h3 className="font-medium text-gray-900">{bank.name}</h3>
                                                    {bank.description && (
                                                        <p className="text-sm text-gray-600 mt-1">{bank.description}</p>
                                                    )}
                                                </div>

                                                {assessment?.status === 'draft' && (
                                                    <button
                                                        onClick={() => removeQuestionBank(bank.id)}
                                                        className="text-red-600 hover:text-red-800 text-sm"
                                                    >
                                                        Remove
                                                    </button>
                                                )}
                                            </div>
                                        </div>
                                    ))}
                                </div>
                            )}
                        </div>
                    )}

                    {/* Assessment Summary */}
                    {assessment && (
                        <div className="bg-gray-50 border border-gray-200 rounded-lg p-6">
                            <h2 className="text-lg font-semibold text-gray-900 mb-4">Assessment Summary</h2>

                            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
                                <div>
                                    <div className="text-gray-500">Max Attempts</div>
                                    <div className="font-medium">{assessment.max_attempts}</div>
                                </div>
                                <div>
                                    <div className="text-gray-500">Pass Percentage</div>
                                    <div className="font-medium">{assessment.pass_percentage}%</div>
                                </div>
                                <div>
                                    <div className="text-gray-500">Time Limit</div>
                                    <div className="font-medium">{formatTimeLimit(assessment.time_limit_seconds)}</div>
                                </div>
                                <div>
                                    <div className="text-gray-500">Question Banks</div>
                                    <div className="font-medium">{assessment.question_banks.length}</div>
                                </div>
                            </div>
                        </div>
                    )}
                </div>
            </div>

            {/* Question Bank Modal */}
            {showBankModal && (
                <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
                    <div className="bg-white rounded-lg p-6 w-full max-w-md">
                        <h3 className="text-lg font-semibold mb-4">Add Question Bank</h3>

                        <div className="space-y-4">
                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-1">Question Bank</label>
                                <select
                                    value={selectedBankId}
                                    onChange={(e) => setSelectedBankId(e.target.value)}
                                    className="w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:border-blue-500"
                                >
                                    <option value="">Select a question bank</option>
                                    {availableQuestionBanks
                                        .filter(bank => !assessment?.question_banks.some(ab => ab.id === bank.id))
                                        .map((bank) => (
                                            <option key={bank.id} value={bank.id}>
                                                {bank.name}
                                            </option>
                                        ))}
                                </select>
                            </div>

                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-1">Questions to Select</label>
                                <input
                                    type="number"
                                    min="1"
                                    value={questionsToSelect}
                                    onChange={(e) => setQuestionsToSelect(parseInt(e.target.value))}
                                    className="w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:border-blue-500"
                                    placeholder="Number of questions to randomly select"
                                />
                            </div>
                        </div>

                        <div className="flex justify-end space-x-3 mt-6">
                            <button
                                onClick={closeBankModal}
                                className="px-4 py-2 border border-gray-300 text-gray-700 rounded hover:bg-gray-50"
                            >
                                Cancel
                            </button>
                            <button
                                onClick={addQuestionBank}
                                disabled={isSaving || !selectedBankId}
                                className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 disabled:opacity-50"
                            >
                                {isSaving ? 'Adding...' : 'Add'}
                            </button>
                        </div>
                    </div>
                </div>
            )}
        </div>
    )
}

export default AssessmentBuilder