import React, { useState } from 'react'
import { Users, BookOpen, Settings, GraduationCap } from 'lucide-react'
import { EnrollmentManagement } from '../components/admin/EnrollmentManagement'
import { AssignedModules } from '../components/learner/AssignedModules'

export const EnrollmentDemo: React.FC = () => {
    const [activeView, setActiveView] = useState<'admin' | 'learner'>('admin')

    return (
        <div className="min-h-screen bg-gray-50">
            {/* Header */}
            <div className="bg-white shadow">
                <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                    <div className="flex justify-between items-center py-6">
                        <div className="flex items-center">
                            <GraduationCap className="h-8 w-8 text-blue-600 mr-3" />
                            <div>
                                <h1 className="text-2xl font-bold text-gray-900">Credit Risk LMS</h1>
                                <p className="text-sm text-gray-600">Learning Management System Demo</p>
                            </div>
                        </div>

                        {/* View Toggle */}
                        <div className="flex bg-gray-100 rounded-lg p-1">
                            <button
                                onClick={() => setActiveView('admin')}
                                className={`flex items-center px-4 py-2 rounded-md text-sm font-medium transition-colors ${activeView === 'admin'
                                        ? 'bg-white text-blue-600 shadow'
                                        : 'text-gray-600 hover:text-gray-900'
                                    }`}
                            >
                                <Settings className="h-4 w-4 mr-2" />
                                Admin View
                            </button>
                            <button
                                onClick={() => setActiveView('learner')}
                                className={`flex items-center px-4 py-2 rounded-md text-sm font-medium transition-colors ${activeView === 'learner'
                                        ? 'bg-white text-blue-600 shadow'
                                        : 'text-gray-600 hover:text-gray-900'
                                    }`}
                            >
                                <BookOpen className="h-4 w-4 mr-2" />
                                Learner View
                            </button>
                        </div>
                    </div>
                </div>
            </div>

            {/* Demo Info Banner */}
            <div className="bg-blue-50 border-l-4 border-blue-400 p-4 mb-6">
                <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                    <div className="flex">
                        <div className="flex-shrink-0">
                            <Users className="h-5 w-5 text-blue-400" />
                        </div>
                        <div className="ml-3">
                            <h3 className="text-sm font-medium text-blue-800">
                                Credit Risk Training System Demo
                            </h3>
                            <div className="mt-2 text-sm text-blue-700">
                                <p>
                                    This demo showcases the enrollment and assignment functionality with:
                                </p>
                                <ul className="list-disc list-inside mt-1 space-y-1">
                                    <li><strong>10 dummy learners</strong> from various credit risk roles</li>
                                    <li><strong>4 credit risk training modules</strong> covering fundamentals to advanced topics</li>
                                    <li><strong>Assignment system</strong> with mandatory, recommended, and optional training</li>
                                    <li><strong>Progress tracking</strong> and due date management</li>
                                </ul>
                                <p className="mt-2">
                                    <strong>Demo Credentials:</strong> Admin: admin@creditrisk.com / admin123 |
                                    Learners: sarah.johnson@bank.com / learner123 (and others)
                                </p>
                            </div>
                        </div>
                    </div>
                </div>
            </div>

            {/* Content */}
            <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pb-12">
                {activeView === 'admin' ? (
                    <div>
                        <div className="mb-6">
                            <h2 className="text-xl font-semibold text-gray-900 mb-2">Administrator Dashboard</h2>
                            <p className="text-gray-600">
                                Manage training assignments, track learner progress, and oversee the credit risk training program.
                            </p>
                        </div>
                        <EnrollmentManagement />
                    </div>
                ) : (
                    <div>
                        <div className="mb-6">
                            <h2 className="text-xl font-semibold text-gray-900 mb-2">Learner Portal</h2>
                            <p className="text-gray-600">
                                View your assigned training modules, track progress, and complete credit risk certifications.
                            </p>
                        </div>
                        <AssignedModules />
                    </div>
                )}
            </div>

            {/* Features Overview */}
            <div className="bg-white border-t border-gray-200">
                <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
                    <h3 className="text-lg font-semibold text-gray-900 mb-6">Key Features Implemented</h3>
                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                        <div className="p-4 border border-gray-200 rounded-lg">
                            <h4 className="font-medium text-gray-900 mb-2">User Management</h4>
                            <ul className="text-sm text-gray-600 space-y-1">
                                <li>• Role-based access control</li>
                                <li>• Team-based organization</li>
                                <li>• Dummy learner accounts</li>
                            </ul>
                        </div>

                        <div className="p-4 border border-gray-200 rounded-lg">
                            <h4 className="font-medium text-gray-900 mb-2">Content Management</h4>
                            <ul className="text-sm text-gray-600 space-y-1">
                                <li>• Credit risk training modules</li>
                                <li>• Rich content with assessments</li>
                                <li>• Version control and publishing</li>
                            </ul>
                        </div>

                        <div className="p-4 border border-gray-200 rounded-lg">
                            <h4 className="font-medium text-gray-900 mb-2">Assignment System</h4>
                            <ul className="text-sm text-gray-600 space-y-1">
                                <li>• Individual and bulk assignments</li>
                                <li>• Assignment types and due dates</li>
                                <li>• Progress tracking</li>
                            </ul>
                        </div>

                        <div className="p-4 border border-gray-200 rounded-lg">
                            <h4 className="font-medium text-gray-900 mb-2">Assessment Engine</h4>
                            <ul className="text-sm text-gray-600 space-y-1">
                                <li>• Question banks and randomization</li>
                                <li>• Multiple question types</li>
                                <li>• Scoring and pass/fail logic</li>
                            </ul>
                        </div>

                        <div className="p-4 border border-gray-200 rounded-lg">
                            <h4 className="font-medium text-gray-900 mb-2">Enrollment Groups</h4>
                            <ul className="text-sm text-gray-600 space-y-1">
                                <li>• Bulk user management</li>
                                <li>• Group-based assignments</li>
                                <li>• Flexible enrollment workflows</li>
                            </ul>
                        </div>

                        <div className="p-4 border border-gray-200 rounded-lg">
                            <h4 className="font-medium text-gray-900 mb-2">Reporting & Analytics</h4>
                            <ul className="text-sm text-gray-600 space-y-1">
                                <li>• Completion tracking</li>
                                <li>• Overdue assignment alerts</li>
                                <li>• Progress dashboards</li>
                            </ul>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    )
}