import React, { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import {
    BookOpen,
    Clock,
    Calendar,
    CheckCircle,
    AlertTriangle,
    Play,
    Award,
    Target
} from 'lucide-react'
import { EnrollmentService } from '../../services/enrollmentService'
import { adminService } from '../../services/adminService'
import { ModuleAssignment } from '../../types/enrollment'

interface ModuleDetails {
    id: string
    title: string
    description: string
    status: string
}

interface AssignmentWithModule extends ModuleAssignment {
    module?: ModuleDetails
}

export const AssignedModules: React.FC = () => {
    const navigate = useNavigate()
    const [assignments, setAssignments] = useState<AssignmentWithModule[]>([])
    const [loading, setLoading] = useState(true)
    const [filter, setFilter] = useState<string>('all')

    useEffect(() => {
        loadAssignments()
    }, [])

    const loadAssignments = async () => {
        try {
            setLoading(true)
            console.log('🔍 Loading assignments...')

            const data = await EnrollmentService.getMyAssignments()
            console.log('📋 Raw assignments data:', data)

            // Load modules from API
            const modulesData = await adminService.getModules()
            console.log('📚 Modules data:', modulesData)

            const moduleMap: Record<string, ModuleDetails> = {}
            modulesData.forEach(module => {
                moduleMap[module.id] = {
                    id: module.id,
                    title: module.title,
                    description: module.description,
                    status: module.status
                }
            })

            // Enhance assignments with module details
            const enhancedAssignments = data.map(assignment => ({
                ...assignment,
                module: moduleMap[assignment.module_id] || {
                    id: assignment.module_id,
                    title: `Module ${assignment.module_id}`,
                    description: 'Training module',
                    status: 'published'
                }
            }))

            console.log('✨ Enhanced assignments:', enhancedAssignments)
            setAssignments(enhancedAssignments)
        } catch (error) {
            console.error('❌ Error loading assignments:', error)
        } finally {
            setLoading(false)
        }
    }

    const getStatusColor = (status: string) => {
        switch (status) {
            case 'completed': return 'text-green-600 bg-green-100'
            case 'in_progress': return 'text-blue-600 bg-blue-100'
            case 'overdue': return 'text-red-600 bg-red-100'
            default: return 'text-gray-600 bg-gray-100'
        }
    }

    const getAssignmentTypeColor = (type: string) => {
        switch (type) {
            case 'mandatory': return 'text-red-600 bg-red-100'
            case 'recommended': return 'text-yellow-600 bg-yellow-100'
            case 'optional': return 'text-green-600 bg-green-100'
            default: return 'text-gray-600 bg-gray-100'
        }
    }

    const getStatusIcon = (status: string) => {
        switch (status) {
            case 'completed': return <CheckCircle className="h-5 w-5 text-green-600" />
            case 'in_progress': return <Play className="h-5 w-5 text-blue-600" />
            case 'overdue': return <AlertTriangle className="h-5 w-5 text-red-600" />
            default: return <Clock className="h-5 w-5 text-gray-600" />
        }
    }

    const getDaysUntilDue = (dueDate: string) => {
        const due = new Date(dueDate)
        const now = new Date()
        const diffTime = due.getTime() - now.getTime()
        const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24))
        return diffDays
    }

    const handleStartTraining = async (assignment: AssignmentWithModule) => {
        try {
            console.log('🚀 Starting training for assignment:', assignment.id)

            // Update assignment status to in_progress
            await EnrollmentService.updateAssignmentStatus(assignment.id, 'in_progress')

            // Navigate to the module content
            navigate(`/learner/modules/${assignment.module_id}`)

            // Reload assignments to reflect status change
            loadAssignments()
        } catch (error) {
            console.error('❌ Error starting training:', error)
            alert('Failed to start training. Please try again.')
        }
    }

    const handleContinueTraining = (assignment: AssignmentWithModule) => {
        console.log('▶️ Continuing training for assignment:', assignment.id)
        navigate(`/learner/modules/${assignment.module_id}`)
    }

    const handleReviewTraining = (assignment: AssignmentWithModule) => {
        console.log('📖 Reviewing training for assignment:', assignment.id)
        navigate(`/learner/modules/${assignment.module_id}`)
    }

    const handleResumeTraining = async (assignment: AssignmentWithModule) => {
        try {
            console.log('🔄 Resuming training for assignment:', assignment.id)

            // Update assignment status to in_progress
            await EnrollmentService.updateAssignmentStatus(assignment.id, 'in_progress')

            // Navigate to the module content
            navigate(`/learner/modules/${assignment.module_id}`)

            // Reload assignments to reflect status change
            loadAssignments()
        } catch (error) {
            console.error('❌ Error resuming training:', error)
            alert('Failed to resume training. Please try again.')
        }
    }

    const filteredAssignments = assignments.filter(assignment => {
        if (filter === 'all') return true
        return assignment.status === filter
    })

    const stats = {
        total: assignments.length,
        completed: assignments.filter(a => a.status === 'completed').length,
        inProgress: assignments.filter(a => a.status === 'in_progress').length,
        overdue: assignments.filter(a => a.status === 'overdue').length,
        assigned: assignments.filter(a => a.status === 'assigned').length
    }

    if (loading) {
        return (
            <div className="flex items-center justify-center h-64">
                <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
            </div>
        )
    }

    return (
        <div className="space-y-6">
            {/* Header */}
            <div>
                <h1 className="text-2xl font-bold text-gray-900">My Assigned Training</h1>
                <p className="text-gray-600">Complete your assigned credit risk training modules</p>
            </div>

            {/* Stats Cards */}
            <div className="grid grid-cols-1 md:grid-cols-5 gap-4">
                <div className="bg-white p-4 rounded-lg shadow">
                    <div className="flex items-center">
                        <BookOpen className="h-6 w-6 text-blue-600" />
                        <div className="ml-3">
                            <p className="text-sm font-medium text-gray-600">Total</p>
                            <p className="text-xl font-bold text-gray-900">{stats.total}</p>
                        </div>
                    </div>
                </div>

                <div className="bg-white p-4 rounded-lg shadow">
                    <div className="flex items-center">
                        <Target className="h-6 w-6 text-gray-600" />
                        <div className="ml-3">
                            <p className="text-sm font-medium text-gray-600">Assigned</p>
                            <p className="text-xl font-bold text-gray-900">{stats.assigned}</p>
                        </div>
                    </div>
                </div>

                <div className="bg-white p-4 rounded-lg shadow">
                    <div className="flex items-center">
                        <Play className="h-6 w-6 text-blue-600" />
                        <div className="ml-3">
                            <p className="text-sm font-medium text-gray-600">In Progress</p>
                            <p className="text-xl font-bold text-gray-900">{stats.inProgress}</p>
                        </div>
                    </div>
                </div>

                <div className="bg-white p-4 rounded-lg shadow">
                    <div className="flex items-center">
                        <CheckCircle className="h-6 w-6 text-green-600" />
                        <div className="ml-3">
                            <p className="text-sm font-medium text-gray-600">Completed</p>
                            <p className="text-xl font-bold text-gray-900">{stats.completed}</p>
                        </div>
                    </div>
                </div>

                <div className="bg-white p-4 rounded-lg shadow">
                    <div className="flex items-center">
                        <AlertTriangle className="h-6 w-6 text-red-600" />
                        <div className="ml-3">
                            <p className="text-sm font-medium text-gray-600">Overdue</p>
                            <p className="text-xl font-bold text-gray-900">{stats.overdue}</p>
                        </div>
                    </div>
                </div>
            </div>

            {/* Filter Tabs */}
            <div className="border-b border-gray-200">
                <nav className="-mb-px flex space-x-8">
                    {[
                        { key: 'all', label: 'All Assignments', count: stats.total },
                        { key: 'assigned', label: 'Not Started', count: stats.assigned },
                        { key: 'in_progress', label: 'In Progress', count: stats.inProgress },
                        { key: 'completed', label: 'Completed', count: stats.completed },
                        { key: 'overdue', label: 'Overdue', count: stats.overdue }
                    ].map((tab) => (
                        <button
                            key={tab.key}
                            onClick={() => setFilter(tab.key)}
                            className={`py-2 px-1 border-b-2 font-medium text-sm ${filter === tab.key
                                ? 'border-blue-500 text-blue-600'
                                : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                                }`}
                        >
                            {tab.label} ({tab.count})
                        </button>
                    ))}
                </nav>
            </div>

            {/* Assignments List */}
            <div className="space-y-4">
                {filteredAssignments.length === 0 ? (
                    <div className="text-center py-12">
                        <BookOpen className="mx-auto h-12 w-12 text-gray-400" />
                        <h3 className="mt-2 text-sm font-medium text-gray-900">No assignments found</h3>
                        <p className="mt-1 text-sm text-gray-500">
                            {filter === 'all'
                                ? "You don't have any training assignments yet."
                                : `No assignments with status "${filter}".`
                            }
                        </p>
                    </div>
                ) : (
                    filteredAssignments.map((assignment) => (
                        <div key={assignment.id} className="bg-white rounded-lg shadow p-6">
                            <div className="flex items-start justify-between">
                                <div className="flex-1">
                                    <div className="flex items-center gap-3 mb-2">
                                        {getStatusIcon(assignment.status)}
                                        <h3 className="text-lg font-semibold text-gray-900">
                                            {assignment.module?.title || `Module ${assignment.module_id}`}
                                        </h3>
                                        <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${getAssignmentTypeColor(assignment.assignment_type)}`}>
                                            {assignment.assignment_type}
                                        </span>
                                    </div>

                                    {assignment.module?.description && (
                                        <p className="text-sm text-gray-600 mb-3">
                                            {assignment.module.description}
                                        </p>
                                    )}

                                    <div className="flex items-center gap-6 text-sm text-gray-600 mb-3">
                                        <div className="flex items-center gap-1">
                                            <Calendar className="h-4 w-4" />
                                            <span>
                                                Assigned: {new Date(assignment.assigned_at).toLocaleDateString()}
                                            </span>
                                        </div>

                                        {assignment.due_date && (
                                            <div className="flex items-center gap-1">
                                                <Clock className="h-4 w-4" />
                                                <span>
                                                    Due: {new Date(assignment.due_date).toLocaleDateString()}
                                                    {(() => {
                                                        const daysUntilDue = getDaysUntilDue(assignment.due_date)
                                                        if (daysUntilDue < 0) {
                                                            return <span className="text-red-600 font-medium"> (Overdue)</span>
                                                        } else if (daysUntilDue <= 7) {
                                                            return <span className="text-yellow-600 font-medium"> ({daysUntilDue} days left)</span>
                                                        }
                                                        return null
                                                    })()}
                                                </span>
                                            </div>
                                        )}

                                        {assignment.started_at && (
                                            <div className="flex items-center gap-1">
                                                <Play className="h-4 w-4" />
                                                <span>
                                                    Started: {new Date(assignment.started_at).toLocaleDateString()}
                                                </span>
                                            </div>
                                        )}

                                        {assignment.completed_at && (
                                            <div className="flex items-center gap-1">
                                                <Award className="h-4 w-4" />
                                                <span>
                                                    Completed: {new Date(assignment.completed_at).toLocaleDateString()}
                                                </span>
                                            </div>
                                        )}
                                    </div>

                                    {assignment.notes && (
                                        <p className="text-sm text-gray-600 mb-3">
                                            <strong>Notes:</strong> {assignment.notes}
                                        </p>
                                    )}

                                    <div className="flex items-center justify-between">
                                        <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${getStatusColor(assignment.status)}`}>
                                            {assignment.status.replace('_', ' ').toUpperCase()}
                                        </span>

                                        <div className="flex gap-2">
                                            {assignment.status === 'assigned' && (
                                                <button
                                                    onClick={() => handleStartTraining(assignment)}
                                                    className="bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700 text-sm"
                                                >
                                                    Start Training
                                                </button>
                                            )}

                                            {assignment.status === 'in_progress' && (
                                                <button
                                                    onClick={() => handleContinueTraining(assignment)}
                                                    className="bg-green-600 text-white px-4 py-2 rounded-md hover:bg-green-700 text-sm"
                                                >
                                                    Continue Training
                                                </button>
                                            )}

                                            {assignment.status === 'completed' && (
                                                <button
                                                    onClick={() => handleReviewTraining(assignment)}
                                                    className="bg-gray-600 text-white px-4 py-2 rounded-md hover:bg-gray-700 text-sm"
                                                >
                                                    Review Training
                                                </button>
                                            )}

                                            {assignment.status === 'overdue' && (
                                                <button
                                                    onClick={() => handleResumeTraining(assignment)}
                                                    className="bg-red-600 text-white px-4 py-2 rounded-md hover:bg-red-700 text-sm"
                                                >
                                                    Resume Training
                                                </button>
                                            )}
                                        </div>
                                    </div>
                                </div>
                            </div>
                        </div>
                    ))
                )}
            </div>
        </div>
    )
}