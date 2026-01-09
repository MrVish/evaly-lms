/**
 * Question Bank Manager Component
 * Requirements: 2.1, 2.4, 2.5
 */

import React, { useState, useEffect } from 'react'
import authoringService from '../../services/authoringService'
import { QuestionBank, QuestionBankCreate, Question, QuestionCreate } from '../../types/authoring'

const QuestionBankManager: React.FC = () => {
    const [questionBanks, setQuestionBanks] = useState<QuestionBank[]>([])
    const [selectedBank, setSelectedBank] = useState<QuestionBank | null>(null)
    const [questions, setQuestions] = useState<Question[]>([])
    const [isLoading, setIsLoading] = useState(true)
    const [isSaving, setIsSaving] = useState(false)
    const [error, setError] = useState<string | null>(null)

    // Modal states
    const [showBankModal, setShowBankModal] = useState(false)
    const [showQuestionModal, setShowQuestionModal] = useState(false)
    const [editingBank, setEditingBank] = useState<QuestionBank | null>(null)
    const [editingQuestion, setEditingQuestion] = useState<Question | null>(null)

    // Form states
    const [bankForm, setBankForm] = useState<QuestionBankCreate>({
        name: '',
        description: ''
    })

    const [questionForm, setQuestionForm] = useState<QuestionCreate>({
        type: 'mcq_single',
        prompt: '',
        explanation: '',
        difficulty_tag: '',
        options: [
            { option_text: '', is_correct: true, order_index: 0 },
            { option_text: '', is_correct: false, order_index: 1 }
        ]
    })

    useEffect(() => {
        loadQuestionBanks()
    }, [])

    const loadQuestionBanks = async () => {
        try {
            setIsLoading(true)
            const banks = await authoringService.getQuestionBanks()
            setQuestionBanks(banks)

            if (banks.length > 0 && !selectedBank) {
                selectBank(banks[0])
            }
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to load question banks')
        } finally {
            setIsLoading(false)
        }
    }

    const selectBank = async (bank: QuestionBank) => {
        try {
            setSelectedBank(bank)
            const bankQuestions = await authoringService.getBankQuestions(bank.id)
            setQuestions(bankQuestions)
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to load questions')
        }
    }

    const openBankModal = (bank?: QuestionBank) => {
        setEditingBank(bank || null)
        setBankForm({
            name: bank?.name || '',
            description: bank?.description || ''
        })
        setShowBankModal(true)
    }

    const closeBankModal = () => {
        setShowBankModal(false)
        setEditingBank(null)
        setBankForm({ name: '', description: '' })
    }

    const saveBankForm = async () => {
        try {
            setIsSaving(true)

            if (editingBank) {
                const updatedBank = await authoringService.updateQuestionBank(editingBank.id, bankForm)
                setQuestionBanks(prev => prev.map(b => b.id === editingBank.id ? updatedBank : b))
                if (selectedBank?.id === editingBank.id) {
                    setSelectedBank(updatedBank)
                }
            } else {
                const newBank = await authoringService.createQuestionBank(bankForm)
                setQuestionBanks(prev => [...prev, newBank])
                if (!selectedBank) {
                    selectBank(newBank)
                }
            }

            closeBankModal()
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to save question bank')
        } finally {
            setIsSaving(false)
        }
    }

    const deleteBank = async (bank: QuestionBank) => {
        if (!confirm(`Are you sure you want to delete "${bank.name}"?`)) return

        try {
            setIsSaving(true)
            await authoringService.deleteQuestionBank(bank.id)

            const updatedBanks = questionBanks.filter(b => b.id !== bank.id)
            setQuestionBanks(updatedBanks)

            if (selectedBank?.id === bank.id) {
                if (updatedBanks.length > 0) {
                    selectBank(updatedBanks[0])
                } else {
                    setSelectedBank(null)
                    setQuestions([])
                }
            }
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to delete question bank')
        } finally {
            setIsSaving(false)
        }
    }

    const openQuestionModal = (question?: Question) => {
        setEditingQuestion(question || null)

        if (question) {
            setQuestionForm({
                type: question.type,
                prompt: question.prompt,
                explanation: question.explanation || '',
                difficulty_tag: question.difficulty_tag || '',
                options: question.options.map(opt => ({
                    option_text: opt.option_text,
                    is_correct: opt.is_correct,
                    order_index: opt.order_index
                }))
            })
        } else {
            setQuestionForm({
                type: 'mcq_single',
                prompt: '',
                explanation: '',
                difficulty_tag: '',
                options: [
                    { option_text: '', is_correct: true, order_index: 0 },
                    { option_text: '', is_correct: false, order_index: 1 }
                ]
            })
        }

        setShowQuestionModal(true)
    }

    const closeQuestionModal = () => {
        setShowQuestionModal(false)
        setEditingQuestion(null)
    }

    const addOption = () => {
        setQuestionForm(prev => ({
            ...prev,
            options: [
                ...prev.options,
                {
                    option_text: '',
                    is_correct: false,
                    order_index: prev.options.length
                }
            ]
        }))
    }

    const removeOption = (index: number) => {
        if (questionForm.options.length <= 2) return

        setQuestionForm(prev => ({
            ...prev,
            options: prev.options
                .filter((_, i) => i !== index)
                .map((opt, i) => ({ ...opt, order_index: i }))
        }))
    }

    const updateOption = (index: number, field: string, value: any) => {
        setQuestionForm(prev => ({
            ...prev,
            options: prev.options.map((opt, i) =>
                i === index ? { ...opt, [field]: value } : opt
            )
        }))
    }

    const saveQuestionForm = async () => {
        if (!selectedBank) return

        // Validate question
        const validationError = authoringService.validateQuestionOptions(questionForm.type, questionForm.options)
        if (validationError) {
            setError(validationError)
            return
        }

        try {
            setIsSaving(true)

            if (editingQuestion) {
                const updatedQuestion = await authoringService.updateQuestion(editingQuestion.id, questionForm)
                setQuestions(prev => prev.map(q => q.id === editingQuestion.id ? updatedQuestion : q))
            } else {
                const newQuestion = await authoringService.createQuestion(selectedBank.id, questionForm)
                setQuestions(prev => [...prev, newQuestion])
            }

            closeQuestionModal()
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to save question')
        } finally {
            setIsSaving(false)
        }
    }

    const deleteQuestion = async (question: Question) => {
        if (!confirm('Are you sure you want to delete this question?')) return

        try {
            setIsSaving(true)
            await authoringService.deleteQuestion(question.id)
            setQuestions(prev => prev.filter(q => q.id !== question.id))
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to delete question')
        } finally {
            setIsSaving(false)
        }
    }

    if (isLoading) {
        return (
            <div className="flex items-center justify-center h-64">
                <div className="text-gray-500">Loading question banks...</div>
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
                    <h1 className="text-2xl font-bold text-gray-900">Question Banks</h1>
                    <button
                        onClick={() => openBankModal()}
                        className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
                    >
                        New Question Bank
                    </button>
                </div>
            </div>

            {/* Main Content */}
            <div className="flex-1 flex">
                {/* Question Banks Sidebar */}
                <div className="w-80 bg-gray-50 border-r border-gray-200 flex flex-col">
                    <div className="flex-1 overflow-y-auto">
                        {questionBanks.map((bank) => (
                            <div
                                key={bank.id}
                                className={`p-4 border-b border-gray-200 cursor-pointer hover:bg-gray-100 ${selectedBank?.id === bank.id ? 'bg-blue-50 border-l-4 border-l-blue-500' : ''
                                    }`}
                                onClick={() => selectBank(bank)}
                            >
                                <div className="flex items-center justify-between">
                                    <div className="flex-1">
                                        <h3 className="font-medium text-gray-900">{bank.name}</h3>
                                        {bank.description && (
                                            <p className="text-sm text-gray-600 mt-1">{bank.description}</p>
                                        )}
                                    </div>
                                    <div className="flex space-x-2">
                                        <button
                                            onClick={(e) => {
                                                e.stopPropagation()
                                                openBankModal(bank)
                                            }}
                                            className="text-blue-600 hover:text-blue-800 text-sm"
                                        >
                                            Edit
                                        </button>
                                        <button
                                            onClick={(e) => {
                                                e.stopPropagation()
                                                deleteBank(bank)
                                            }}
                                            className="text-red-600 hover:text-red-800 text-sm"
                                        >
                                            Delete
                                        </button>
                                    </div>
                                </div>
                            </div>
                        ))}
                    </div>
                </div>

                {/* Questions List */}
                <div className="flex-1 flex flex-col">
                    {selectedBank ? (
                        <>
                            <div className="bg-white border-b border-gray-200 px-6 py-4">
                                <div className="flex items-center justify-between">
                                    <div>
                                        <h2 className="text-xl font-semibold text-gray-900">{selectedBank.name}</h2>
                                        <p className="text-sm text-gray-600">{questions.length} questions</p>
                                    </div>
                                    <button
                                        onClick={() => openQuestionModal()}
                                        className="px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700"
                                    >
                                        Add Question
                                    </button>
                                </div>
                            </div>

                            <div className="flex-1 overflow-y-auto">
                                {questions.length === 0 ? (
                                    <div className="flex items-center justify-center h-64 text-gray-500">
                                        No questions yet. Add your first question to get started.
                                    </div>
                                ) : (
                                    <div className="p-6 space-y-4">
                                        {questions.map((question, index) => (
                                            <div key={question.id} className="bg-white border border-gray-200 rounded-lg p-4">
                                                <div className="flex items-start justify-between">
                                                    <div className="flex-1">
                                                        <div className="flex items-center space-x-2 mb-2">
                                                            <span className="text-sm font-medium text-gray-500">Q{index + 1}</span>
                                                            <span className="px-2 py-1 bg-gray-100 text-gray-700 text-xs rounded">
                                                                {authoringService.getQuestionTypeLabel(question.type)}
                                                            </span>
                                                            {question.difficulty_tag && (
                                                                <span className="px-2 py-1 bg-blue-100 text-blue-700 text-xs rounded">
                                                                    {question.difficulty_tag}
                                                                </span>
                                                            )}
                                                        </div>

                                                        <p className="text-gray-900 mb-3">{question.prompt}</p>

                                                        <div className="space-y-1">
                                                            {question.options.map((option, optIndex) => (
                                                                <div key={option.id} className="flex items-center space-x-2">
                                                                    <span className={`w-4 h-4 rounded border-2 flex items-center justify-center text-xs ${option.is_correct
                                                                        ? 'bg-green-100 border-green-500 text-green-700'
                                                                        : 'border-gray-300'
                                                                        }`}>
                                                                        {option.is_correct ? '✓' : String.fromCharCode(65 + optIndex)}
                                                                    </span>
                                                                    <span className={option.is_correct ? 'font-medium' : ''}>
                                                                        {option.option_text}
                                                                    </span>
                                                                </div>
                                                            ))}
                                                        </div>

                                                        {question.explanation && (
                                                            <div className="mt-3 p-2 bg-gray-50 rounded text-sm text-gray-600">
                                                                <strong>Explanation:</strong> {question.explanation}
                                                            </div>
                                                        )}
                                                    </div>

                                                    <div className="flex space-x-2 ml-4">
                                                        <button
                                                            onClick={() => openQuestionModal(question)}
                                                            className="text-blue-600 hover:text-blue-800 text-sm"
                                                        >
                                                            Edit
                                                        </button>
                                                        <button
                                                            onClick={() => deleteQuestion(question)}
                                                            className="text-red-600 hover:text-red-800 text-sm"
                                                        >
                                                            Delete
                                                        </button>
                                                    </div>
                                                </div>
                                            </div>
                                        ))}
                                    </div>
                                )}
                            </div>
                        </>
                    ) : (
                        <div className="flex-1 flex items-center justify-center text-gray-500">
                            {questionBanks.length === 0 ? 'Create a question bank to get started' : 'Select a question bank to view questions'}
                        </div>
                    )}
                </div>
            </div>

            {/* Question Bank Modal */}
            {showBankModal && (
                <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
                    <div className="bg-white rounded-lg p-6 w-full max-w-md">
                        <h3 className="text-lg font-semibold mb-4">
                            {editingBank ? 'Edit Question Bank' : 'New Question Bank'}
                        </h3>

                        <div className="space-y-4">
                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-1">Name</label>
                                <input
                                    type="text"
                                    value={bankForm.name}
                                    onChange={(e) => setBankForm(prev => ({ ...prev, name: e.target.value }))}
                                    className="w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:border-blue-500"
                                    placeholder="Question bank name"
                                />
                            </div>

                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-1">Description</label>
                                <textarea
                                    value={bankForm.description}
                                    onChange={(e) => setBankForm(prev => ({ ...prev, description: e.target.value }))}
                                    className="w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:border-blue-500"
                                    placeholder="Optional description"
                                    rows={3}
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
                                onClick={saveBankForm}
                                disabled={isSaving || !bankForm.name.trim()}
                                className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 disabled:opacity-50"
                            >
                                {isSaving ? 'Saving...' : 'Save'}
                            </button>
                        </div>
                    </div>
                </div>
            )}

            {/* Question Modal */}
            {showQuestionModal && (
                <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
                    <div className="bg-white rounded-lg p-6 w-full max-w-2xl max-h-[90vh] overflow-y-auto">
                        <h3 className="text-lg font-semibold mb-4">
                            {editingQuestion ? 'Edit Question' : 'New Question'}
                        </h3>

                        <div className="space-y-4">
                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-1">Question Type</label>
                                <select
                                    value={questionForm.type}
                                    onChange={(e) => setQuestionForm(prev => ({ ...prev, type: e.target.value as any }))}
                                    className="w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:border-blue-500"
                                >
                                    <option value="mcq_single">Single Choice</option>
                                    <option value="mcq_multiple">Multiple Choice</option>
                                    <option value="true_false">True/False</option>
                                </select>
                            </div>

                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-1">Question Prompt</label>
                                <textarea
                                    value={questionForm.prompt}
                                    onChange={(e) => setQuestionForm(prev => ({ ...prev, prompt: e.target.value }))}
                                    className="w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:border-blue-500"
                                    placeholder="Enter your question here..."
                                    rows={3}
                                />
                            </div>

                            <div className="grid grid-cols-2 gap-4">
                                <div>
                                    <label className="block text-sm font-medium text-gray-700 mb-1">Difficulty Tag</label>
                                    <input
                                        type="text"
                                        value={questionForm.difficulty_tag}
                                        onChange={(e) => setQuestionForm(prev => ({ ...prev, difficulty_tag: e.target.value }))}
                                        className="w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:border-blue-500"
                                        placeholder="e.g., Easy, Medium, Hard"
                                    />
                                </div>
                            </div>

                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-1">Explanation (Optional)</label>
                                <textarea
                                    value={questionForm.explanation}
                                    onChange={(e) => setQuestionForm(prev => ({ ...prev, explanation: e.target.value }))}
                                    className="w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:border-blue-500"
                                    placeholder="Explain the correct answer..."
                                    rows={2}
                                />
                            </div>

                            <div>
                                <div className="flex items-center justify-between mb-2">
                                    <label className="block text-sm font-medium text-gray-700">Answer Options</label>
                                    {questionForm.type !== 'true_false' && (
                                        <button
                                            onClick={addOption}
                                            className="text-blue-600 hover:text-blue-800 text-sm"
                                        >
                                            Add Option
                                        </button>
                                    )}
                                </div>

                                <div className="space-y-2">
                                    {questionForm.options.map((option, index) => (
                                        <div key={index} className="flex items-center space-x-2">
                                            <input
                                                type={questionForm.type === 'mcq_single' ? 'radio' : 'checkbox'}
                                                name="correct_answer"
                                                checked={option.is_correct}
                                                onChange={(e) => {
                                                    if (questionForm.type === 'mcq_single') {
                                                        // For single choice, uncheck all others
                                                        setQuestionForm(prev => ({
                                                            ...prev,
                                                            options: prev.options.map((opt, i) => ({
                                                                ...opt,
                                                                is_correct: i === index
                                                            }))
                                                        }))
                                                    } else {
                                                        updateOption(index, 'is_correct', e.target.checked)
                                                    }
                                                }}
                                                className="w-4 h-4"
                                            />
                                            <input
                                                type="text"
                                                value={option.option_text}
                                                onChange={(e) => updateOption(index, 'option_text', e.target.value)}
                                                className="flex-1 border border-gray-300 rounded px-3 py-2 focus:outline-none focus:border-blue-500"
                                                placeholder={`Option ${String.fromCharCode(65 + index)}`}
                                            />
                                            {questionForm.type !== 'true_false' && questionForm.options.length > 2 && (
                                                <button
                                                    onClick={() => removeOption(index)}
                                                    className="text-red-600 hover:text-red-800 text-sm"
                                                >
                                                    Remove
                                                </button>
                                            )}
                                        </div>
                                    ))}
                                </div>
                            </div>
                        </div>

                        <div className="flex justify-end space-x-3 mt-6">
                            <button
                                onClick={closeQuestionModal}
                                className="px-4 py-2 border border-gray-300 text-gray-700 rounded hover:bg-gray-50"
                            >
                                Cancel
                            </button>
                            <button
                                onClick={saveQuestionForm}
                                disabled={isSaving || !questionForm.prompt.trim()}
                                className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 disabled:opacity-50"
                            >
                                {isSaving ? 'Saving...' : 'Save Question'}
                            </button>
                        </div>
                    </div>
                </div>
            )}
        </div>
    )
}

export default QuestionBankManager