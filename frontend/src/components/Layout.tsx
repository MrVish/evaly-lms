import { ReactNode } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'

interface LayoutProps {
    children: ReactNode
}

export function Layout({ children }: LayoutProps) {
    const location = useLocation()
    const { user, logout } = useAuth()

    const isActive = (path: string) => {
        return location.pathname.startsWith(path)
    }

    const getUserRole = () => {
        if (!user?.team_memberships) return 'Learner'

        const roles = user.team_memberships.map(m => m.role)
        if (roles.includes('platform_admin')) return 'Platform Admin'
        if (roles.includes('team_admin')) return 'Team Admin'
        if (roles.includes('manager')) return 'Manager'
        if (roles.includes('content_author')) return 'Content Author'
        return 'Learner'
    }

    const navigationItems = [
        { path: '/', label: 'Home', icon: 'M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6' },
        { path: '/learner', label: 'Learning', icon: 'M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.746 0 3.332.477 4.5 1.253v13C19.832 18.477 18.246 18 16.5 18c-1.746 0-3.332.477-4.5 1.253' },
        { path: '/authoring', label: 'Authoring', icon: 'M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z' },
        { path: '/analytics', label: 'Analytics', icon: 'M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z' },
        { path: '/audit', label: 'Audit', icon: 'M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z' },
    ]

    return (
        <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50/40 to-indigo-50/40 relative overflow-hidden">
            {/* Background decoration */}
            <div className="absolute inset-0 overflow-hidden pointer-events-none">
                <div className="absolute top-0 left-1/4 w-96 h-96 bg-gradient-to-br from-blue-400/20 to-purple-400/20 rounded-full blur-3xl animate-pulse"></div>
                <div className="absolute bottom-0 right-1/4 w-96 h-96 bg-gradient-to-br from-purple-400/20 to-pink-400/20 rounded-full blur-3xl animate-pulse" style={{ animationDelay: '2s' }}></div>
            </div>

            <header className="sticky top-0 z-50 bg-white/10 backdrop-blur-2xl shadow-2xl border-b border-white/20 relative">
                {/* Header background overlay */}
                <div className="absolute inset-0 bg-gradient-to-r from-white/5 to-white/10"></div>

                <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 relative z-10">
                    <div className="flex justify-between items-center h-16">
                        {/* Logo and Brand */}
                        <div className="flex items-center space-x-4">
                            <Link to="/" className="flex items-center space-x-3 group">
                                <div className="w-10 h-10 bg-gradient-to-r from-blue-600 to-purple-600 rounded-xl flex items-center justify-center shadow-2xl group-hover:shadow-3xl transition-all duration-200 group-hover:scale-105 backdrop-blur-sm border border-white/20 relative overflow-hidden">
                                    <div className="absolute inset-0 bg-gradient-to-br from-white/20 to-transparent rounded-xl"></div>
                                    <svg className="w-5 h-5 text-white relative z-10" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.746 0 3.332.477 4.5 1.253v13C19.832 18.477 18.246 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" />
                                    </svg>
                                </div>
                                <div className="hidden sm:block">
                                    <div className="text-lg font-bold text-gray-900 drop-shadow-sm">
                                        Learning Management
                                    </div>
                                    <div className="text-xs text-gray-700 -mt-1 drop-shadow-sm">System</div>
                                </div>
                            </Link>
                        </div>

                        {/* Navigation */}
                        <nav className="hidden md:flex items-center space-x-1">
                            {navigationItems.map((item) => {
                                const active = location.pathname === item.path || (item.path !== '/' && isActive(item.path))
                                return (
                                    <Link
                                        key={item.path}
                                        to={item.path}
                                        className={`group flex items-center space-x-2 px-4 py-2 rounded-xl text-sm font-medium transition-all duration-200 backdrop-blur-sm border border-transparent relative overflow-hidden ${active
                                            ? 'bg-gradient-to-r from-blue-500/90 to-purple-600/90 text-white shadow-2xl border-white/30'
                                            : 'text-gray-800 hover:text-gray-900 hover:bg-white/40 hover:backdrop-blur-md hover:shadow-lg hover:border-white/40'
                                            }`}
                                    >
                                        {active && <div className="absolute inset-0 bg-gradient-to-br from-white/10 to-transparent rounded-xl"></div>}
                                        <svg className="w-4 h-4 relative z-10" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d={item.icon} />
                                        </svg>
                                        <span className="relative z-10">{item.label}</span>
                                    </Link>
                                )
                            })}

                            {/* Admin Dashboard - only show for admins */}
                            {user?.team_memberships?.some((m: any) => m.role === 'platform_admin' || m.role === 'team_admin') && (
                                <Link
                                    to="/admin"
                                    className={`group flex items-center space-x-2 px-4 py-2 rounded-xl text-sm font-medium transition-all duration-200 backdrop-blur-sm border border-transparent relative overflow-hidden ${isActive('/admin')
                                        ? 'bg-gradient-to-r from-red-500/90 to-pink-600/90 text-white shadow-2xl border-white/30'
                                        : 'text-gray-800 hover:text-gray-900 hover:bg-white/40 hover:backdrop-blur-md hover:shadow-lg hover:border-white/40'
                                        }`}
                                >
                                    {isActive('/admin') && <div className="absolute inset-0 bg-gradient-to-br from-white/10 to-transparent rounded-xl"></div>}
                                    <svg className="w-4 h-4 relative z-10" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" />
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                                    </svg>
                                    <span className="relative z-10">Admin</span>
                                </Link>
                            )}
                        </nav>

                        {/* User Menu */}
                        {user && (
                            <div className="flex items-center space-x-4">
                                {/* User Info */}
                                <div className="hidden lg:flex items-center space-x-3 px-4 py-2 bg-white/40 backdrop-blur-md rounded-xl border border-white/30 relative overflow-hidden">
                                    <div className="absolute inset-0 bg-gradient-to-br from-white/10 to-transparent rounded-xl"></div>
                                    <div className="w-8 h-8 bg-gradient-to-r from-green-400 to-blue-500 rounded-full flex items-center justify-center relative z-10">
                                        <span className="text-white text-sm font-bold">
                                            {user.name?.charAt(0).toUpperCase() || 'U'}
                                        </span>
                                    </div>
                                    <div className="text-left relative z-10">
                                        <div className="text-sm font-medium text-gray-900">
                                            {user.name}
                                        </div>
                                        <div className="text-xs text-gray-700">
                                            {getUserRole()}
                                        </div>
                                    </div>
                                </div>

                                {/* Logout Button */}
                                <button
                                    onClick={logout}
                                    className="flex items-center space-x-2 px-4 py-2 text-sm font-medium text-gray-800 hover:text-gray-900 hover:bg-white/40 hover:backdrop-blur-md rounded-xl transition-all duration-200 hover:shadow-lg border border-transparent hover:border-white/40 relative overflow-hidden group"
                                >
                                    <div className="absolute inset-0 bg-gradient-to-br from-white/10 to-transparent rounded-xl opacity-0 group-hover:opacity-100 transition-opacity duration-200"></div>
                                    <svg className="w-4 h-4 relative z-10" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1" />
                                    </svg>
                                    <span className="hidden sm:inline relative z-10">Logout</span>
                                </button>
                            </div>
                        )}
                    </div>
                </div>

                {/* Mobile Navigation */}
                <div className="md:hidden border-t border-white/20 bg-white/5 backdrop-blur-md">
                    <div className="px-4 py-3 space-y-1">
                        {navigationItems.map((item) => {
                            const active = location.pathname === item.path || (item.path !== '/' && isActive(item.path))
                            return (
                                <Link
                                    key={item.path}
                                    to={item.path}
                                    className={`flex items-center space-x-3 px-3 py-2 rounded-lg text-sm font-medium transition-all duration-200 backdrop-blur-sm border border-transparent relative overflow-hidden ${active
                                        ? 'bg-gradient-to-r from-blue-500/90 to-purple-600/90 text-white border-white/30'
                                        : 'text-gray-800 hover:text-gray-900 hover:bg-white/40'
                                        }`}
                                >
                                    {active && <div className="absolute inset-0 bg-gradient-to-br from-white/10 to-transparent rounded-lg"></div>}
                                    <svg className="w-4 h-4 relative z-10" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d={item.icon} />
                                    </svg>
                                    <span className="relative z-10">{item.label}</span>
                                </Link>
                            )
                        })}

                        {user?.team_memberships?.some((m: any) => m.role === 'platform_admin' || m.role === 'team_admin') && (
                            <Link
                                to="/admin"
                                className={`flex items-center space-x-3 px-3 py-2 rounded-lg text-sm font-medium transition-all duration-200 backdrop-blur-sm border border-transparent relative overflow-hidden ${isActive('/admin')
                                    ? 'bg-gradient-to-r from-red-500/90 to-pink-600/90 text-white border-white/30'
                                    : 'text-gray-800 hover:text-gray-900 hover:bg-white/40'
                                    }`}
                            >
                                {isActive('/admin') && <div className="absolute inset-0 bg-gradient-to-br from-white/10 to-transparent rounded-lg"></div>}
                                <svg className="w-4 h-4 relative z-10" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" />
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                                </svg>
                                <span className="relative z-10">Admin</span>
                            </Link>
                        )}
                    </div>
                </div>
            </header>

            <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 relative z-10">
                {children}
            </main>
        </div>
    )
}