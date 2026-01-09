/**
 * Progress bar component for visualizing completion progress
 * Requirements: 8.1, 8.4 - Progress visualization components
 */

import React from 'react'
import progressService from '../../services/progressService'

interface ProgressBarProps {
    percentage: number
    status: 'not_started' | 'in_progress' | 'completed'
    showLabel?: boolean
    size?: 'sm' | 'md' | 'lg'
    animated?: boolean
    className?: string
}

export function ProgressBar({
    percentage,
    status,
    showLabel = true,
    size = 'md',
    animated = false,
    className = ''
}: ProgressBarProps) {
    const getBarHeight = () => {
        switch (size) {
            case 'sm': return 'h-1'
            case 'lg': return 'h-4'
            default: return 'h-2'
        }
    }

    const getTextSize = () => {
        switch (size) {
            case 'sm': return 'text-xs'
            case 'lg': return 'text-base'
            default: return 'text-sm'
        }
    }

    const progressColor = progressService.getProgressColor(status)
    const textColor = progressService.getProgressTextColor(status)

    return (
        <div className={`w-full ${className}`}>
            {showLabel && (
                <div className={`flex justify-between items-center mb-1 ${getTextSize()}`}>
                    <span className={textColor}>
                        {progressService.getStatusIcon(status)} Progress
                    </span>
                    <span className="text-gray-600">
                        {progressService.formatCompletionPercentage(percentage)}
                    </span>
                </div>
            )}

            <div className={`w-full bg-gray-200 rounded-full ${getBarHeight()}`}>
                <div
                    className={`${progressColor} ${getBarHeight()} rounded-full transition-all duration-500 ease-out ${animated ? 'animate-pulse' : ''
                        }`}
                    style={{ width: `${Math.min(percentage, 100)}%` }}
                    role="progressbar"
                    aria-valuenow={percentage}
                    aria-valuemin={0}
                    aria-valuemax={100}
                    aria-label={`Progress: ${Math.round(percentage)}%`}
                />
            </div>
        </div>
    )
}

interface CircularProgressProps {
    percentage: number
    status: 'not_started' | 'in_progress' | 'completed'
    size?: number
    strokeWidth?: number
    showLabel?: boolean
    className?: string
}

export function CircularProgress({
    percentage,
    status,
    size = 80,
    strokeWidth = 8,
    showLabel = true,
    className = ''
}: CircularProgressProps) {
    const radius = (size - strokeWidth) / 2
    const circumference = radius * 2 * Math.PI
    const strokeDasharray = circumference
    const strokeDashoffset = circumference - (percentage / 100) * circumference

    const getStrokeColor = () => {
        switch (status) {
            case 'completed': return '#10B981' // green-500
            case 'in_progress': return '#3B82F6' // blue-500
            default: return '#D1D5DB' // gray-300
        }
    }

    return (
        <div className={`relative inline-flex items-center justify-center ${className}`}>
            <svg
                width={size}
                height={size}
                className="transform -rotate-90"
            >
                {/* Background circle */}
                <circle
                    cx={size / 2}
                    cy={size / 2}
                    r={radius}
                    stroke="#E5E7EB"
                    strokeWidth={strokeWidth}
                    fill="transparent"
                />

                {/* Progress circle */}
                <circle
                    cx={size / 2}
                    cy={size / 2}
                    r={radius}
                    stroke={getStrokeColor()}
                    strokeWidth={strokeWidth}
                    fill="transparent"
                    strokeDasharray={strokeDasharray}
                    strokeDashoffset={strokeDashoffset}
                    strokeLinecap="round"
                    className="transition-all duration-500 ease-out"
                />
            </svg>

            {showLabel && (
                <div className="absolute inset-0 flex items-center justify-center">
                    <div className="text-center">
                        <div className="text-lg font-semibold text-gray-900">
                            {Math.round(percentage)}%
                        </div>
                        <div className="text-xs text-gray-500">
                            {status.replace('_', ' ')}
                        </div>
                    </div>
                </div>
            )}
        </div>
    )
}

interface ProgressStepsProps {
    steps: Array<{
        id: string
        title: string
        completed: boolean
        current?: boolean
    }>
    className?: string
}

export function ProgressSteps({ steps, className = '' }: ProgressStepsProps) {
    return (
        <div className={`flex items-center ${className}`}>
            {steps.map((step, index) => (
                <React.Fragment key={step.id}>
                    <div className="flex items-center">
                        <div
                            className={`flex items-center justify-center w-8 h-8 rounded-full border-2 ${step.completed
                                    ? 'bg-green-500 border-green-500 text-white'
                                    : step.current
                                        ? 'bg-blue-500 border-blue-500 text-white'
                                        : 'bg-white border-gray-300 text-gray-500'
                                }`}
                        >
                            {step.completed ? (
                                <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                                    <path
                                        fillRule="evenodd"
                                        d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z"
                                        clipRule="evenodd"
                                    />
                                </svg>
                            ) : (
                                <span className="text-sm font-medium">{index + 1}</span>
                            )}
                        </div>

                        <div className="ml-2">
                            <div
                                className={`text-sm font-medium ${step.completed || step.current ? 'text-gray-900' : 'text-gray-500'
                                    }`}
                            >
                                {step.title}
                            </div>
                        </div>
                    </div>

                    {index < steps.length - 1 && (
                        <div
                            className={`flex-1 h-0.5 mx-4 ${step.completed ? 'bg-green-500' : 'bg-gray-300'
                                }`}
                        />
                    )}
                </React.Fragment>
            ))}
        </div>
    )
}