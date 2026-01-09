import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import { Layout } from './components/Layout'
import { HomePage } from './pages/HomePage'
import { LearnerPortal } from './pages/LearnerPortal'
import AuthoringStudioPage from './pages/AuthoringStudioPage'
import { AuditDashboard } from './pages/AuditDashboard'
import AnalyticsPage from './pages/AnalyticsPage'
import AdminDashboard from './pages/AdminDashboard'
import { useTimeTrackingSystem } from './hooks/useTimeTracking'
import { AuthProvider } from './contexts/AuthContext'
import { ProtectedRoute } from './components/auth/ProtectedRoute'
import ErrorBoundary from './components/common/ErrorBoundary'
import ConnectionStatus from './components/common/ConnectionStatus'

function App() {
    // Initialize time tracking system
    useTimeTrackingSystem({
        heartbeatInterval: 5000,    // 5 seconds
        syncInterval: 30000,       // 30 seconds
        maxBufferSize: 50,
        inactivityThreshold: 30000 // 30 seconds
    })

    return (
        <ErrorBoundary>
            <AuthProvider>
                <Router>
                    <ProtectedRoute>
                        <Layout>
                            <Routes>
                                <Route path="/" element={<HomePage />} />
                                <Route path="/learner/*" element={<LearnerPortal />} />
                                <Route path="/authoring/*" element={<AuthoringStudioPage />} />
                                <Route path="/audit" element={<AuditDashboard />} />
                                <Route path="/analytics" element={<AnalyticsPage />} />
                                <Route path="/admin" element={<AdminDashboard />} />
                            </Routes>
                            <ConnectionStatus />
                        </Layout>
                    </ProtectedRoute>
                </Router>
            </AuthProvider>
        </ErrorBoundary>
    )
}

export default App