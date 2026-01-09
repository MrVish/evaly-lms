/**
 * Protected route component that requires authentication
 */

import { ReactNode } from 'react'
import { useAuth } from '../../contexts/AuthContext'
import { LoginForm } from './LoginForm'

interface ProtectedRouteProps {
    children: ReactNode
}

export function ProtectedRoute({ children }: ProtectedRouteProps) {
    const { isAuthenticated, isLoading } = useAuth()

    if (isLoading) {
        return (
            <div className="min-h-screen flex items-center justify-center bg-gray-50">
                <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-blue-600"></div>
            </div>
        )
    }

    if (!isAuthenticated) {
        return <LoginForm onLoginSuccess={() => window.location.reload()} />
    }

    return <>{children}</>
}