import React from 'react'
import { Link, useLocation } from 'react-router-dom'
import {
    Home,
    BookOpen,
    GraduationCap,
    ClipboardList,
    BarChart3
} from 'lucide-react'

export const LearnerNavigation: React.FC = () => {
    const location = useLocation()

    const isActive = (path: string) => {
        if (path === '/learner' && location.pathname === '/learner') return true
        if (path !== '/learner' && location.pathname.startsWith(path)) return true
        return false
    }

    const navItems = [
        {
            path: '/learner',
            label: 'Dashboard',
            icon: Home,
            description: 'Overview and progress'
        },
        {
            path: '/learner/assignments',
            label: 'My Assignments',
            icon: ClipboardList,
            description: 'Assigned training modules'
        },
        {
            path: '/learner/modules',
            label: 'Browse Modules',
            icon: BookOpen,
            description: 'All available content'
        }
    ]

    return (
        <div className="bg-white shadow-sm border-b border-gray-200 mb-6">
            <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                <nav className="flex space-x-8">
                    {navItems.map((item) => {
                        const Icon = item.icon
                        const active = isActive(item.path)

                        return (
                            <Link
                                key={item.path}
                                to={item.path}
                                className={`flex items-center space-x-2 py-4 px-1 border-b-2 font-medium text-sm transition-colors ${active
                                        ? 'border-blue-500 text-blue-600'
                                        : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                                    }`}
                            >
                                <Icon className="h-4 w-4" />
                                <span>{item.label}</span>
                            </Link>
                        )
                    })}
                </nav>
            </div>
        </div>
    )
}