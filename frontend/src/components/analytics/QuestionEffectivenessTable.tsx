import React from 'react'

interface QuestionEffectivenessTableProps {
    questions: any[]
}

const QuestionEffectivenessTable: React.FC<QuestionEffectivenessTableProps> = () => {
    // Mock data for demonstration
    const mockQuestions = [
        { id: 1, question: "What is the primary purpose of React hooks?", difficulty: 0.75, discrimination: 0.82, category: "React Basics" },
        { id: 2, question: "Explain the concept of closure in JavaScript", difficulty: 0.65, discrimination: 0.78, category: "JavaScript" },
        { id: 3, question: "What are the benefits of using TypeScript?", difficulty: 0.55, discrimination: 0.85, category: "TypeScript" },
        { id: 4, question: "How does virtual DOM work in React?", difficulty: 0.70, discrimination: 0.73, category: "React Advanced" },
    ]

    const getDifficultyColor = (difficulty: number) => {
        if (difficulty >= 0.7) return 'text-red-600 bg-red-100'
        if (difficulty >= 0.5) return 'text-yellow-600 bg-yellow-100'
        return 'text-green-600 bg-green-100'
    }

    const getDifficultyLabel = (difficulty: number) => {
        if (difficulty >= 0.7) return 'Hard'
        if (difficulty >= 0.5) return 'Medium'
        return 'Easy'
    }

    return (
        <div className="bg-gradient-to-br from-slate-50/80 to-gray-100/80 rounded-xl shadow-2xl border border-white/30 overflow-hidden backdrop-blur-xl relative">
            {/* Background overlay */}
            <div className="absolute inset-0 bg-gradient-to-br from-white/10 to-white/5"></div>

            {/* Header */}
            <div className="bg-gradient-to-r from-slate-800/90 to-gray-900/90 px-6 py-4 backdrop-blur-sm border-b border-white/10 relative">
                <div className="absolute inset-0 bg-gradient-to-r from-white/5 to-transparent"></div>
                <div className="flex items-center justify-between relative z-10">
                    <div className="flex items-center space-x-3">
                        <div className="w-8 h-8 bg-gradient-to-r from-blue-400 to-purple-500 rounded-lg flex items-center justify-center backdrop-blur-sm border border-white/20 relative overflow-hidden">
                            <div className="absolute inset-0 bg-gradient-to-br from-white/20 to-transparent rounded-lg"></div>
                            <svg className="w-4 h-4 text-white relative z-10" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
                            </svg>
                        </div>
                        <h3 className="text-lg font-bold text-white drop-shadow-sm">Question Effectiveness Analysis</h3>
                    </div>
                    <div className="flex items-center space-x-2">
                        <div className="px-3 py-1 bg-blue-500/30 text-blue-200 text-xs font-semibold rounded-full border border-blue-400/40 backdrop-blur-sm">
                            {mockQuestions.length} Questions
                        </div>
                    </div>
                </div>
            </div>

            {/* Table */}
            <div className="overflow-x-auto relative z-10">
                <table className="w-full">
                    <thead className="bg-gradient-to-r from-gray-100/80 to-slate-100/80 backdrop-blur-sm">
                        <tr>
                            <th className="px-6 py-4 text-left text-xs font-semibold text-gray-700 uppercase tracking-wider drop-shadow-sm">Question</th>
                            <th className="px-6 py-4 text-left text-xs font-semibold text-gray-700 uppercase tracking-wider drop-shadow-sm">Category</th>
                            <th className="px-6 py-4 text-left text-xs font-semibold text-gray-700 uppercase tracking-wider drop-shadow-sm">Difficulty</th>
                            <th className="px-6 py-4 text-left text-xs font-semibold text-gray-700 uppercase tracking-wider drop-shadow-sm">Discrimination</th>
                            <th className="px-6 py-4 text-left text-xs font-semibold text-gray-700 uppercase tracking-wider drop-shadow-sm">Effectiveness</th>
                        </tr>
                    </thead>
                    <tbody className="divide-y divide-gray-200/50">
                        {mockQuestions.map((question, index) => (
                            <tr key={question.id} className="hover:bg-gradient-to-r hover:from-blue-50/50 hover:to-indigo-50/50 transition-all duration-200 backdrop-blur-sm">
                                <td className="px-6 py-4">
                                    <div className="flex items-start space-x-3">
                                        <div className="flex-shrink-0 w-8 h-8 bg-gradient-to-r from-blue-500 to-purple-600 rounded-full flex items-center justify-center text-white text-sm font-bold shadow-lg backdrop-blur-sm border border-white/20 relative overflow-hidden">
                                            <div className="absolute inset-0 bg-gradient-to-br from-white/20 to-transparent rounded-full"></div>
                                            <span className="relative z-10">{index + 1}</span>
                                        </div>
                                        <div>
                                            <div className="text-sm font-medium text-gray-900 line-clamp-2 drop-shadow-sm">
                                                {question.question}
                                            </div>
                                        </div>
                                    </div>
                                </td>
                                <td className="px-6 py-4">
                                    <span className="inline-flex items-center px-3 py-1 rounded-full text-xs font-medium bg-indigo-100/80 text-indigo-800 backdrop-blur-sm border border-indigo-200/50">
                                        {question.category}
                                    </span>
                                </td>
                                <td className="px-6 py-4">
                                    <div className="flex items-center space-x-2">
                                        <span className={`inline-flex items-center px-2 py-1 rounded-full text-xs font-medium ${getDifficultyColor(question.difficulty)}`}>
                                            {getDifficultyLabel(question.difficulty)}
                                        </span>
                                        <div className="w-16 h-2 bg-gray-200 rounded-full overflow-hidden">
                                            <div
                                                className="h-full bg-gradient-to-r from-green-400 via-yellow-400 to-red-400 rounded-full transition-all duration-300"
                                                style={{ width: `${question.difficulty * 100}%` }}
                                            ></div>
                                        </div>
                                    </div>
                                </td>
                                <td className="px-6 py-4">
                                    <div className="flex items-center space-x-2">
                                        <span className="text-sm font-semibold text-gray-900">
                                            {(question.discrimination * 100).toFixed(0)}%
                                        </span>
                                        <div className="w-16 h-2 bg-gray-200 rounded-full overflow-hidden">
                                            <div
                                                className="h-full bg-gradient-to-r from-blue-400 to-blue-600 rounded-full transition-all duration-300"
                                                style={{ width: `${question.discrimination * 100}%` }}
                                            ></div>
                                        </div>
                                    </div>
                                </td>
                                <td className="px-6 py-4">
                                    <div className="flex items-center space-x-2">
                                        {question.discrimination >= 0.8 ? (
                                            <div className="flex items-center space-x-1 text-green-600">
                                                <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                                                    <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                                                </svg>
                                                <span className="text-sm font-medium">Excellent</span>
                                            </div>
                                        ) : question.discrimination >= 0.6 ? (
                                            <div className="flex items-center space-x-1 text-yellow-600">
                                                <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                                                    <path fillRule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
                                                </svg>
                                                <span className="text-sm font-medium">Good</span>
                                            </div>
                                        ) : (
                                            <div className="flex items-center space-x-1 text-red-600">
                                                <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                                                    <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
                                                </svg>
                                                <span className="text-sm font-medium">Needs Review</span>
                                            </div>
                                        )}
                                    </div>
                                </td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>

            {/* Footer */}
            <div className="bg-gradient-to-r from-gray-50 to-slate-50 px-6 py-4 border-t border-gray-200">
                <div className="flex items-center justify-between text-sm text-gray-600">
                    <div className="flex items-center space-x-4">
                        <div className="flex items-center space-x-2">
                            <div className="w-3 h-3 bg-green-400 rounded-full"></div>
                            <span>Excellent (≥80%)</span>
                        </div>
                        <div className="flex items-center space-x-2">
                            <div className="w-3 h-3 bg-yellow-400 rounded-full"></div>
                            <span>Good (60-79%)</span>
                        </div>
                        <div className="flex items-center space-x-2">
                            <div className="w-3 h-3 bg-red-400 rounded-full"></div>
                            <span>Needs Review (~60%)</span>
                        </div>
                    </div>
                    <span className="text-xs">Updated 5 minutes ago</span>
                </div>
            </div>
        </div>
    )
}

export default QuestionEffectivenessTable