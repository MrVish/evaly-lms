/**
 * Main learner portal page
 * Requirements: 8.1, 8.2, 8.3, 8.4, 8.5 - Complete learner portal interface
 */

import { Routes, Route } from 'react-router-dom'
import { ModuleBrowser } from '../components/learner/ModuleBrowser'
import { ContentReader } from '../components/learner/ContentReader'
import { AssessmentRunner } from '../components/learner/AssessmentRunner'
import { AssessmentResult } from '../components/learner/AssessmentResult'
import { LearnerDashboard } from '../components/learner/LearnerDashboard'
import { OfflineIndicator } from '../components/learner/OfflineIndicator'
import { AssignedModules } from '../components/learner/AssignedModules'
import { LearnerNavigation } from '../components/learner/LearnerNavigation'

export function LearnerPortal() {
    return (
        <div className="min-h-screen bg-gray-50">
            <OfflineIndicator />
            <LearnerNavigation />
            <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pb-8">
                <Routes>
                    {/* Main dashboard */}
                    <Route path="/" element={<LearnerDashboard />} />

                    {/* Assigned modules */}
                    <Route path="/assignments" element={<AssignedModules />} />

                    {/* Module browser */}
                    <Route path="/modules" element={<ModuleBrowser />} />

                    {/* Module content reader */}
                    <Route path="/modules/:moduleId" element={<ContentReader />} />

                    {/* Assessment runner - new attempt */}
                    <Route path="/modules/:moduleId/assessment" element={<AssessmentRunner />} />

                    {/* Assessment runner - resume attempt */}
                    <Route path="/modules/:moduleId/assessment/:attemptId" element={<AssessmentRunner />} />

                    {/* Assessment result */}
                    <Route path="/modules/:moduleId/assessment/result" element={<AssessmentResult />} />
                </Routes>
            </div>
        </div>
    )
}