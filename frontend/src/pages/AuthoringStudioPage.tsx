/**
 * Authoring Studio Page - Main page for content authoring
 * Requirements: 1.1, 1.2, 1.3, 2.1, 2.4, 2.5
 */

import React from 'react'
import { Routes, Route } from 'react-router-dom'
import AuthoringStudio from '../components/authoring/AuthoringStudio'
import ModuleEditor from '../components/authoring/ModuleEditor'
import QuestionBankManager from '../components/authoring/QuestionBankManager'
import AssessmentBuilder from '../components/authoring/AssessmentBuilder'
import ContentPreview from '../components/authoring/ContentPreview'

const AuthoringStudioPage: React.FC = () => {
    return (
        <div className="h-screen flex flex-col">
            <Routes>
                <Route path="/" element={<AuthoringStudio />} />
                <Route path="/modules/:moduleId" element={<ModuleEditor />} />
                <Route path="/modules/:moduleId/preview" element={<ContentPreview />} />
                <Route path="/question-banks" element={<QuestionBankManager />} />
                <Route path="/assessments/new" element={<AssessmentBuilder />} />
                <Route path="/assessments/:assessmentId" element={<AssessmentBuilder />} />
            </Routes>
        </div>
    )
}

export default AuthoringStudioPage