import { Link } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'
import { useState, useEffect } from 'react'

export function HomePage() {
    const { user } = useAuth()
    const [currentTime, setCurrentTime] = useState(new Date())

    useEffect(() => {
        const timer = setInterval(() => setCurrentTime(new Date()), 1000)
        return () => clearInterval(timer)
    }, [])

    const getGreeting = () => {
        const hour = currentTime.getHours()
        if (hour < 12) return 'Good morning'
        if (hour < 17) return 'Good afternoon'
        return 'Good evening'
    }

    const getUserRole = () => {
        if (!user?.team_memberships) return 'Learner'

        const roles = user.team_memberships.map(m => m.role)
        if (roles.includes('platform_admin')) return 'Platform Administrator'
        if (roles.includes('team_admin')) return 'Team Administrator'
        if (roles.includes('manager')) return 'Manager'
        if (roles.includes('content_author')) return 'Content Author'
        return 'Learner'
    }

    const getAvailableFeatures = () => {
        if (!user?.team_memberships) return ['learner']

        const roles = user.team_memberships.map(m => m.role)
        const features = ['learner']

        if (roles.includes('content_author') || roles.includes('team_admin') || roles.includes('platform_admin')) {
            features.push('authoring')
        }
        if (roles.includes('team_admin') || roles.includes('platform_admin') || roles.includes('manager')) {
            features.push('analytics')
        }
        if (roles.includes('team_admin') || roles.includes('platform_admin')) {
            features.push('admin')
        }
        features.push('audit')

        return features
    }

    const features = getAvailableFeatures()

    return (
        <div className="min-h-screen bg-gradient-to-br from-blue-50 via-indigo-50 to-purple-50 relative overflow-hidden">
            {/* Enhanced Background decoration */}
            <div className="absolute inset-0 overflow-hidden pointer-events-none">
                <div className="absolute top-1/4 left-1/4 w-96 h-96 bg-gradient-to-br from-blue-400/30 to-purple-400/30 rounded-full blur-3xl animate-pulse"></div>
                <div className="absolute bottom-1/4 right-1/4 w-96 h-96 bg-gradient-to-br from-purple-400/30 to-pink-400/30 rounded-full blur-3xl animate-pulse" style={{ animationDelay: '1s' }}></div>
                <div className="absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 w-64 h-64 bg-gradient-to-br from-cyan-300/20 to-blue-400/20 rounded-full blur-2xl"></div>
            </div>

            {/* Hero Section */}
            <div className="relative overflow-hidden">
                <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12 z-10">
                    <div className="text-center">
                        <div className="mb-6">
                            <div className="inline-flex items-center px-4 py-2 bg-white/40 backdrop-blur-xl rounded-full shadow-2xl border border-white/40 relative overflow-hidden">
                                <div className="absolute inset-0 bg-gradient-to-r from-white/20 to-white/10 rounded-full"></div>
                                <div className="w-3 h-3 bg-green-500 rounded-full mr-3 animate-pulse relative z-10"></div>
                                <span className="text-sm font-medium text-gray-800 relative z-10">
                                    {getGreeting()}, {user?.name || 'Welcome'}!
                                </span>
                            </div>
                        </div>

                        <h1 className="text-4xl md:text-6xl font-bold text-gray-900 mb-6 drop-shadow-2xl">
                            <span className="bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent drop-shadow-lg">
                                Learning Management
                            </span>
                            <br />
                            <span className="text-gray-800 drop-shadow-lg">System</span>
                        </h1>

                        <p className="text-xl text-gray-700 mb-8 max-w-3xl mx-auto drop-shadow-sm">
                            Empower your team with comprehensive learning solutions. Create, deliver, and track
                            educational content with advanced analytics and seamless collaboration tools.
                        </p>

                        <div className="flex flex-col sm:flex-row gap-4 justify-center mb-12">
                            <Link
                                to="/learner"
                                className="inline-flex items-center px-8 py-4 bg-gradient-to-r from-blue-600/90 to-blue-700/90 text-white font-semibold rounded-xl hover:from-blue-700/90 hover:to-blue-800/90 transition-all duration-200 shadow-2xl hover:shadow-3xl transform hover:-translate-y-1 backdrop-blur-sm border border-white/20 relative overflow-hidden group"
                            >
                                <div className="absolute inset-0 bg-gradient-to-br from-white/10 to-transparent rounded-xl opacity-0 group-hover:opacity-100 transition-opacity duration-200"></div>
                                <svg className="w-5 h-5 mr-2 relative z-10" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.746 0 3.332.477 4.5 1.253v13C19.832 18.477 18.246 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" />
                                </svg>
                                <span className="relative z-10">Start Learning</span>
                            </Link>

                            {features.includes('authoring') && (
                                <Link
                                    to="/authoring"
                                    className="inline-flex items-center px-8 py-4 bg-white/40 text-gray-800 font-semibold rounded-xl hover:bg-white/50 transition-all duration-200 shadow-2xl hover:shadow-3xl transform hover:-translate-y-1 border border-white/40 backdrop-blur-xl relative overflow-hidden group"
                                >
                                    <div className="absolute inset-0 bg-gradient-to-br from-white/20 to-transparent rounded-xl opacity-0 group-hover:opacity-100 transition-opacity duration-200"></div>
                                    <svg className="w-5 h-5 mr-2 relative z-10" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
                                    </svg>
                                    <span className="relative z-10">Create Content</span>
                                </Link>
                            )}
                        </div>

                        {/* User Role Badge */}
                        <div className="inline-flex items-center px-4 py-2 bg-white/40 backdrop-blur-xl rounded-full border border-white/30 relative overflow-hidden">
                            <div className="absolute inset-0 bg-gradient-to-r from-white/10 to-transparent rounded-full"></div>
                            <div className="w-2 h-2 bg-purple-500 rounded-full mr-2 relative z-10"></div>
                            <span className="text-sm font-medium text-gray-800 relative z-10">
                                Signed in as {getUserRole()}
                            </span>
                        </div>
                    </div>
                </div>
            </div>

            {/* Features Grid */}
            <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16 relative z-10">
                <div className="text-center mb-12">
                    <h2 className="text-3xl font-bold text-gray-900 mb-4 drop-shadow-lg">
                        Available Features
                    </h2>
                    <p className="text-lg text-gray-700 drop-shadow-sm">
                        Access the tools and features available to your role
                    </p>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
                    {/* Learner Portal */}
                    <Link
                        to="/learner"
                        className="group relative bg-white/40 backdrop-blur-xl p-8 rounded-2xl shadow-2xl hover:shadow-3xl transition-all duration-300 border border-white/30 hover:border-white/50 transform hover:-translate-y-2 overflow-hidden"
                    >
                        <div className="absolute inset-0 bg-gradient-to-br from-white/10 to-transparent rounded-2xl"></div>
                        <div className="relative z-10">
                            <div className="w-16 h-16 bg-gradient-to-br from-blue-500 to-blue-600 rounded-xl flex items-center justify-center mb-6 group-hover:scale-110 transition-transform duration-200 shadow-2xl backdrop-blur-sm border border-white/20 relative overflow-hidden">
                                <div className="absolute inset-0 bg-gradient-to-br from-white/20 to-transparent rounded-xl"></div>
                                <svg className="w-8 h-8 text-white relative z-10" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.746 0 3.332.477 4.5 1.253v13C19.832 18.477 18.246 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" />
                                </svg>
                            </div>
                            <h3 className="text-xl font-bold text-gray-900 mb-3 drop-shadow-sm">Learner Portal</h3>
                            <p className="text-gray-700 mb-4 drop-shadow-sm">
                                Access your personalized learning dashboard, track progress, and complete assigned modules and assessments.
                            </p>
                            <div className="flex items-center text-blue-600 font-medium group-hover:text-blue-700 drop-shadow-sm">
                                <span>Explore Learning</span>
                                <svg className="w-4 h-4 ml-2 group-hover:translate-x-1 transition-transform" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                                </svg>
                            </div>
                        </div>
                    </Link>

                    {/* Authoring Studio */}
                    {features.includes('authoring') && (
                        <Link
                            to="/authoring"
                            className="group relative bg-white/80 backdrop-blur-sm p-8 rounded-2xl shadow-lg hover:shadow-2xl transition-all duration-300 border border-white/20 hover:border-green-200 transform hover:-translate-y-2"
                        >
                            <div className="absolute inset-0 bg-gradient-to-br from-green-500/5 to-emerald-500/5 rounded-2xl"></div>
                            <div className="relative">
                                <div className="w-16 h-16 bg-gradient-to-br from-green-500 to-emerald-600 rounded-xl flex items-center justify-center mb-6 group-hover:scale-110 transition-transform duration-200">
                                    <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
                                    </svg>
                                </div>
                                <h3 className="text-xl font-bold text-gray-900 mb-3">Authoring Studio</h3>
                                <p className="text-gray-600 mb-4">
                                    Create engaging learning modules, design assessments, and manage content with our intuitive authoring tools.
                                </p>
                                <div className="flex items-center text-green-600 font-medium group-hover:text-green-700">
                                    <span>Create Content</span>
                                    <svg className="w-4 h-4 ml-2 group-hover:translate-x-1 transition-transform" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                                    </svg>
                                </div>
                            </div>
                        </Link>
                    )}

                    {/* Analytics Dashboard */}
                    {features.includes('analytics') && (
                        <Link
                            to="/analytics"
                            className="group relative bg-white/80 backdrop-blur-sm p-8 rounded-2xl shadow-lg hover:shadow-2xl transition-all duration-300 border border-white/20 hover:border-purple-200 transform hover:-translate-y-2"
                        >
                            <div className="absolute inset-0 bg-gradient-to-br from-purple-500/5 to-pink-500/5 rounded-2xl"></div>
                            <div className="relative">
                                <div className="w-16 h-16 bg-gradient-to-br from-purple-500 to-pink-600 rounded-xl flex items-center justify-center mb-6 group-hover:scale-110 transition-transform duration-200">
                                    <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                                    </svg>
                                </div>
                                <h3 className="text-xl font-bold text-gray-900 mb-3">Analytics Dashboard</h3>
                                <p className="text-gray-600 mb-4">
                                    Monitor learning progress, analyze performance metrics, and generate comprehensive reports.
                                </p>
                                <div className="flex items-center text-purple-600 font-medium group-hover:text-purple-700">
                                    <span>View Analytics</span>
                                    <svg className="w-4 h-4 ml-2 group-hover:translate-x-1 transition-transform" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                                    </svg>
                                </div>
                            </div>
                        </Link>
                    )}

                    {/* Admin Dashboard */}
                    {features.includes('admin') && (
                        <Link
                            to="/admin"
                            className="group relative bg-white/80 backdrop-blur-sm p-8 rounded-2xl shadow-lg hover:shadow-2xl transition-all duration-300 border border-white/20 hover:border-red-200 transform hover:-translate-y-2"
                        >
                            <div className="absolute inset-0 bg-gradient-to-br from-red-500/5 to-orange-500/5 rounded-2xl"></div>
                            <div className="relative">
                                <div className="w-16 h-16 bg-gradient-to-br from-red-500 to-orange-600 rounded-xl flex items-center justify-center mb-6 group-hover:scale-110 transition-transform duration-200">
                                    <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" />
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                                    </svg>
                                </div>
                                <h3 className="text-xl font-bold text-gray-900 mb-3">Admin Dashboard</h3>
                                <p className="text-gray-600 mb-4">
                                    Manage users, teams, system configuration, and oversee platform operations.
                                </p>
                                <div className="flex items-center text-red-600 font-medium group-hover:text-red-700">
                                    <span>Manage System</span>
                                    <svg className="w-4 h-4 ml-2 group-hover:translate-x-1 transition-transform" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                                    </svg>
                                </div>
                            </div>
                        </Link>
                    )}

                    {/* Audit Dashboard */}
                    <Link
                        to="/audit"
                        className="group relative bg-white/80 backdrop-blur-sm p-8 rounded-2xl shadow-lg hover:shadow-2xl transition-all duration-300 border border-white/20 hover:border-indigo-200 transform hover:-translate-y-2"
                    >
                        <div className="absolute inset-0 bg-gradient-to-br from-indigo-500/5 to-blue-500/5 rounded-2xl"></div>
                        <div className="relative">
                            <div className="w-16 h-16 bg-gradient-to-br from-indigo-500 to-blue-600 rounded-xl flex items-center justify-center mb-6 group-hover:scale-110 transition-transform duration-200">
                                <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                                </svg>
                            </div>
                            <h3 className="text-xl font-bold text-gray-900 mb-3">Audit Dashboard</h3>
                            <p className="text-gray-600 mb-4">
                                Monitor system activity, track changes, and maintain compliance with detailed audit logs.
                            </p>
                            <div className="flex items-center text-indigo-600 font-medium group-hover:text-indigo-700">
                                <span>View Audit Logs</span>
                                <svg className="w-4 h-4 ml-2 group-hover:translate-x-1 transition-transform" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                                </svg>
                            </div>
                        </div>
                    </Link>
                </div>
            </div>

            {/* Key Features Section */}
            <div className="bg-white/50 backdrop-blur-sm">
                <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
                    <div className="text-center mb-12">
                        <h2 className="text-3xl font-bold text-gray-900 mb-4">
                            Why Choose Our LMS?
                        </h2>
                        <p className="text-lg text-gray-600 max-w-2xl mx-auto">
                            Built for modern teams with advanced features and intuitive design
                        </p>
                    </div>

                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
                        <div className="text-center">
                            <div className="w-16 h-16 bg-gradient-to-br from-blue-100 to-blue-200 rounded-2xl flex items-center justify-center mx-auto mb-4">
                                <svg className="w-8 h-8 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                                </svg>
                            </div>
                            <h3 className="text-lg font-semibold text-gray-900 mb-2">Fast & Intuitive</h3>
                            <p className="text-gray-600 text-sm">
                                Lightning-fast performance with an intuitive interface designed for productivity.
                            </p>
                        </div>

                        <div className="text-center">
                            <div className="w-16 h-16 bg-gradient-to-br from-green-100 to-green-200 rounded-2xl flex items-center justify-center mx-auto mb-4">
                                <svg className="w-8 h-8 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                                </svg>
                            </div>
                            <h3 className="text-lg font-semibold text-gray-900 mb-2">Advanced Analytics</h3>
                            <p className="text-gray-600 text-sm">
                                Comprehensive reporting and analytics to track learning progress and effectiveness.
                            </p>
                        </div>

                        <div className="text-center">
                            <div className="w-16 h-16 bg-gradient-to-br from-purple-100 to-purple-200 rounded-2xl flex items-center justify-center mx-auto mb-4">
                                <svg className="w-8 h-8 text-purple-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
                                </svg>
                            </div>
                            <h3 className="text-lg font-semibold text-gray-900 mb-2">Secure & Compliant</h3>
                            <p className="text-gray-600 text-sm">
                                Enterprise-grade security with comprehensive audit trails and compliance features.
                            </p>
                        </div>

                        <div className="text-center">
                            <div className="w-16 h-16 bg-gradient-to-br from-orange-100 to-orange-200 rounded-2xl flex items-center justify-center mx-auto mb-4">
                                <svg className="w-8 h-8 text-orange-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z" />
                                </svg>
                            </div>
                            <h3 className="text-lg font-semibold text-gray-900 mb-2">Team Collaboration</h3>
                            <p className="text-gray-600 text-sm">
                                Built for teams with role-based access control and collaborative content creation.
                            </p>
                        </div>
                    </div>
                </div>
            </div>

            {/* Quick Stats */}
            <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
                <div className="bg-gradient-to-r from-blue-600 to-purple-600 rounded-3xl p-8 md:p-12 text-white">
                    <div className="text-center mb-8">
                        <h2 className="text-3xl font-bold mb-4">Ready to Get Started?</h2>
                        <p className="text-blue-100 text-lg">
                            Join thousands of learners and educators using our platform
                        </p>
                    </div>

                    <div className="grid grid-cols-2 md:grid-cols-4 gap-8 text-center">
                        <div>
                            <div className="text-3xl font-bold mb-2">24/7</div>
                            <div className="text-blue-100">Support Available</div>
                        </div>
                        <div>
                            <div className="text-3xl font-bold mb-2">99.9%</div>
                            <div className="text-blue-100">Uptime Guarantee</div>
                        </div>
                        <div>
                            <div className="text-3xl font-bold mb-2">∞</div>
                            <div className="text-blue-100">Scalable Content</div>
                        </div>
                        <div>
                            <div className="text-3xl font-bold mb-2">🚀</div>
                            <div className="text-blue-100">Fast Performance</div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    )
}