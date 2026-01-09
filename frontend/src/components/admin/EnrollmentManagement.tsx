import React, { useState, useEffect } from 'react'
import {
    Users,
    BookOpen,
    Calendar,
    Clock,
    CheckCircle,
    AlertTriangle,
    Plus,
    Search,
    Filter
} from 'lucide-react'
import { EnrollmentService } from '../../services/enrollmentService'
import { adminService } from '../../services/adminService'
import { ModuleAssignment, BulkAssignmentCreate } from '../../types/enrollment'

interface User {
    id: string
    name: string
    email: string
    status: string
}

interface LearningModule {
    id: string
    title: string
    description: string
    status: string
}

export const EnrollmentManagement: React.FC = () => {
    const [assignments, setAssignments] = useState<ModuleAssignment[]>([])
    const [users, setUsers] = useState<User[]>([])
    const [modules, setModules] = useState<LearningModule[]>([])
    const [loading, setLoading] = useState(true)
    const [showAssignModal, setShowAssignModal] = useState(false)
    const [selectedModule, setSelectedModule] = useState<string>('')
    const [selectedUsers, setSelectedUsers] = useState<string[]>([])
    const [assignmentType, setAssignmentType] = useState<'mandatory' | 'optional' | 'recommended'>('mandatory')
    const [dueDate, setDueDate] = useState<string>('')
    const [notes, setNotes] = useState<string>('')
    const [searchTerm, setSearchTerm] = useState<string>('')
    const [statusFilter, setStatusFilter] = useState<string>('all')

    useEffect(() => {
        loadData()
    }, [])

    const loadData = async () => {
        try {
            setLoading(true)
            // Load assignments, users, and modules
            const [overdueAssignments, usersData] = await Promise.all([
                EnrollmentService.getOverdueAssignments(),
                adminService.getUsers()
            ])

            setAssignments(overdueAssignments)
            setUsers(usersData)

            // Load modules from API
            const modulesData = await adminService.getModules()
            setModules(modulesData)
        } catch (error) {
            console.error('Error loading enrollment data:', error)
        } finally {
            setLoading(false)
        }
    }

    const handleBulkAssign = async () => {
        if (!selectedModule || selectedUsers.length === 0) {
            alert('Please select a module and at least one user')
            return
        }

        try {
            const assignmentData: BulkAssignmentCreate = {
                module_id: selectedModule,
                user_ids: selectedUsers,
                assignment_type: assignmentType,
                due_date: dueDate ? new Date(dueDate).toISOString() : undefined,
                notes: notes || undefined
            }

            const result = await EnrollmentService.bulkAssignModule(assignmentData)

            alert(`Assignment completed! ${result.successful} successful, ${result.failed} failed`)

            // Reset form
            setSelectedModule('')
            setSelectedUsers([])
            setDueDate('')
            setNotes('')
            setShowAssignModal(false)

            // Reload data
            loadData()
        } catch (error) {
            console.error('Error assigning module:', error)
            alert('Error assigning module. Please try again.')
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

    const filteredUsers = users.filter(user =>
        user.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
        user.email.toLowerCase().includes(searchTerm.toLowerCase())
    )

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
            <div className="flex justify-between items-center">
                <div>
                    <h1 className="text-2xl font-bold text-gray-900">Enrollment Management</h1>
                    <p className="text-gray-600">Assign training modules to learners and track progress</p>
                </div>
                <button
                    onClick={() => setShowAssignModal(true)}
                    className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 flex items-center gap-2"
                >
                    <Plus className="h-4 w-4" />
                    Assign Module
                </button>
            </div>

            {/* Stats Cards */}
            <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
                <div className="bg-white p-6 rounded-lg shadow">
                    <div className="flex items-center">
                        <Users className="h-8 w-8 text-blue-600" />
                        <div className="ml-4">
                            <p className="text-sm font-medium text-gray-600">Total Learners</p>
                            <p className="text-2xl font-bold text-gray-900">{users.length}</p>
                        </div>
                    </div>
                </div>

                <div className="bg-white p-6 rounded-lg shadow">
                    <div className="flex items-center">
                        <BookOpen className="h-8 w-8 text-green-600" />
                        <div className="ml-4">
                            <p className="text-sm font-medium text-gray-600">Available Modules</p>
                            <p className="text-2xl font-bold text-gray-900">{modules.length}</p>
                        </div>
                    </div>
                </div>

                <div className="bg-white p-6 rounded-lg shadow">
                    <div className="flex items-center">
                        <Clock className="h-8 w-8 text-yellow-600" />
                        <div className="ml-4">
                            <p className="text-sm font-medium text-gray-600">Overdue</p>
                            <p className="text-2xl font-bold text-gray-900">{assignments.length}</p>
                        </div>
                    </div>
                </div>

                <div className="bg-white p-6 rounded-lg shadow">
                    <div className="flex items-center">
                        <CheckCircle className="h-8 w-8 text-green-600" />
                        <div className="ml-4">
                            <p className="text-sm font-medium text-gray-600">Completion Rate</p>
                            <p className="text-2xl font-bold text-gray-900">85%</p>
                        </div>
                    </div>
                </div>
            </div>

            {/* Overdue Assignments */}
            {assignments.length > 0 && (
                <div className="bg-white rounded-lg shadow">
                    <div className="px-6 py-4 border-b border-gray-200">
                        <h2 className="text-lg font-semibold text-gray-900 flex items-center gap-2">
                            <AlertTriangle className="h-5 w-5 text-red-600" />
                            Overdue Assignments
                        </h2>
                    </div>
                    <div className="overflow-x-auto">
                        <table className="min-w-full divide-y divide-gray-200">
                            <thead className="bg-gray-50">
                                <tr>
                                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                                        User
                                    </th>
                                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                                        Module
                                    </th>
                                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                                        Type
                                    </th>
                                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                                        Due Date
                                    </th>
                                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                                        Status
                                    </th>
                                </tr>
                            </thead>
                            <tbody className="bg-white divide-y divide-gray-200">
                                {assignments.map((assignment) => (
                                    <tr key={assignment.id}>
                                        <td className="px-6 py-4 whitespace-nowrap">
                                            <div className="text-sm font-medium text-gray-900">
                                                {users.find(u => u.id === assignment.user_id)?.name || 'Unknown User'}
                                            </div>
                                            <div className="text-sm text-gray-500">
                                                {users.find(u => u.id === assignment.user_id)?.email}
                                            </div>
                                        </td>
                                        <td className="px-6 py-4 whitespace-nowrap">
                                            <div className="text-sm font-medium text-gray-900">
                                                {modules.find(m => m.id === assignment.module_id)?.title || 'Unknown Module'}
                                            </div>
                                        </td>
                                        <td className="px-6 py-4 whitespace-nowrap">
                                            <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${getAssignmentTypeColor(assignment.assignment_type)}`}>
                                                {assignment.assignment_type}
                                            </span>
                                        </td>
                                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                                            {assignment.due_date ? new Date(assignment.due_date).toLocaleDateString() : 'No due date'}
                                        </td>
                                        <td className="px-6 py-4 whitespace-nowrap">
                                            <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${getStatusColor(assignment.status)}`}>
                                                {assignment.status}
                                            </span>
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                </div>
            )}

            {/* Assignment Modal */}
            {showAssignModal && (
                <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
                    <div className="bg-white rounded-lg p-6 w-full max-w-2xl max-h-[90vh] overflow-y-auto">
                        <h2 className="text-xl font-bold text-gray-900 mb-4">Assign Module to Users</h2>

                        {/* Module Selection */}
                        <div className="mb-4">
                            <label className="block text-sm font-medium text-gray-700 mb-2">
                                Select Module
                            </label>
                            <select
                                value={selectedModule}
                                onChange={(e) => setSelectedModule(e.target.value)}
                                className="w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
                            >
                                <option value="">Choose a module...</option>
                                {modules.map((module) => (
                                    <option key={module.id} value={module.id}>
                                        {module.title}
                                    </option>
                                ))}
                            </select>
                        </div>

                        {/* Assignment Type */}
                        <div className="mb-4">
                            <label className="block text-sm font-medium text-gray-700 mb-2">
                                Assignment Type
                            </label>
                            <select
                                value={assignmentType}
                                onChange={(e) => setAssignmentType(e.target.value as any)}
                                className="w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
                            >
                                <option value="mandatory">Mandatory</option>
                                <option value="recommended">Recommended</option>
                                <option value="optional">Optional</option>
                            </select>
                        </div>

                        {/* Due Date */}
                        <div className="mb-4">
                            <label className="block text-sm font-medium text-gray-700 mb-2">
                                Due Date (Optional)
                            </label>
                            <input
                                type="date"
                                value={dueDate}
                                onChange={(e) => setDueDate(e.target.value)}
                                className="w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
                            />
                        </div>

                        {/* Notes */}
                        <div className="mb-4">
                            <label className="block text-sm font-medium text-gray-700 mb-2">
                                Notes (Optional)
                            </label>
                            <textarea
                                value={notes}
                                onChange={(e) => setNotes(e.target.value)}
                                rows={3}
                                className="w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
                                placeholder="Add any additional notes for this assignment..."
                            />
                        </div>

                        {/* User Selection */}
                        <div className="mb-6">
                            <label className="block text-sm font-medium text-gray-700 mb-2">
                                Select Users ({selectedUsers.length} selected)
                            </label>

                            {/* Search */}
                            <div className="relative mb-3">
                                <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
                                <input
                                    type="text"
                                    placeholder="Search users..."
                                    value={searchTerm}
                                    onChange={(e) => setSearchTerm(e.target.value)}
                                    className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                                />
                            </div>

                            {/* User List */}
                            <div className="border border-gray-300 rounded-md max-h-60 overflow-y-auto">
                                {filteredUsers.map((user) => (
                                    <label key={user.id} className="flex items-center p-3 hover:bg-gray-50 cursor-pointer">
                                        <input
                                            type="checkbox"
                                            checked={selectedUsers.includes(user.id)}
                                            onChange={(e) => {
                                                if (e.target.checked) {
                                                    setSelectedUsers([...selectedUsers, user.id])
                                                } else {
                                                    setSelectedUsers(selectedUsers.filter(id => id !== user.id))
                                                }
                                            }}
                                            className="mr-3 h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
                                        />
                                        <div>
                                            <div className="text-sm font-medium text-gray-900">{user.name}</div>
                                            <div className="text-sm text-gray-500">{user.email}</div>
                                        </div>
                                    </label>
                                ))}
                            </div>
                        </div>

                        {/* Actions */}
                        <div className="flex justify-end gap-3">
                            <button
                                onClick={() => setShowAssignModal(false)}
                                className="px-4 py-2 text-gray-700 bg-gray-200 rounded-md hover:bg-gray-300"
                            >
                                Cancel
                            </button>
                            <button
                                onClick={handleBulkAssign}
                                disabled={!selectedModule || selectedUsers.length === 0}
                                className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
                            >
                                Assign Module
                            </button>
                        </div>
                    </div>
                </div>
            )}
        </div>
    )
}