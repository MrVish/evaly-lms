/**
 * Authentication context for managing user authentication state
 */

import { createContext, useContext, useState, useEffect, ReactNode } from 'react'
import authService from '../services/authService'

interface TeamMembership {
    team_id: string
    role: string
}

interface User {
    id: string
    email: string
    name: string
    team_memberships?: TeamMembership[]
}

interface AuthContextType {
    user: User | null
    isAuthenticated: boolean
    isLoading: boolean
    login: (email: string, password: string) => Promise<void>
    logout: () => void
}

const AuthContext = createContext<AuthContextType | undefined>(undefined)

export function useAuth() {
    const context = useContext(AuthContext)
    if (context === undefined) {
        throw new Error('useAuth must be used within an AuthProvider')
    }
    return context
}

interface AuthProviderProps {
    children: ReactNode
}

export function AuthProvider({ children }: AuthProviderProps) {
    const [user, setUser] = useState<User | null>(null)
    const [isLoading, setIsLoading] = useState(true)

    useEffect(() => {
        // Check if user is already logged in
        const initAuth = async () => {
            try {
                const token = authService.getToken()
                if (token) {
                    const userData = authService.getUser()
                    if (userData) {
                        setUser(userData)
                    } else {
                        // Token exists but no user data, try to fetch it
                        const currentUser = await authService.getCurrentUser()
                        setUser(currentUser)
                    }
                }
            } catch (error) {
                // Token might be expired, clear it
                authService.logout()
            } finally {
                setIsLoading(false)
            }
        }

        initAuth()
    }, [])

    const login = async (email: string, password: string) => {
        const loginResponse = await authService.login(email, password)
        const userData = {
            id: loginResponse.user_id,
            email: loginResponse.email,
            name: loginResponse.name,
            team_memberships: loginResponse.team_memberships || [],
        }
        setUser(userData)
    }

    const logout = () => {
        authService.logout()
        setUser(null)
    }

    const value = {
        user,
        isAuthenticated: !!user,
        isLoading,
        login,
        logout,
    }

    return (
        <AuthContext.Provider value={value}>
            {children}
        </AuthContext.Provider>
    )
}