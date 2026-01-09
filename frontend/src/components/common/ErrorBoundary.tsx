/**
 * React Error Boundary component for catching and handling React errors gracefully.
 * Provides fallback UI and error reporting capabilities.
 */

import React, { Component, ErrorInfo, ReactNode } from 'react'
import { AlertTriangle, RefreshCw, Home } from 'lucide-react'

interface Props {
    children: ReactNode
    fallback?: ReactNode
    onError?: (error: Error, errorInfo: ErrorInfo) => void
}

interface State {
    hasError: boolean
    error: Error | null
    errorInfo: ErrorInfo | null
    errorId: string | null
}

class ErrorBoundary extends Component<Props, State> {
    constructor(props: Props) {
        super(props)
        this.state = {
            hasError: false,
            error: null,
            errorInfo: null,
            errorId: null
        }
    }

    static getDerivedStateFromError(error: Error): Partial<State> {
        // Update state so the next render will show the fallback UI
        return {
            hasError: true,
            error,
            errorId: `error_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`
        }
    }

    componentDidCatch(error: Error, errorInfo: ErrorInfo) {
        // Log error details
        console.error('ErrorBoundary caught an error:', error, errorInfo)

        this.setState({
            errorInfo
        })

        // Call custom error handler if provided
        if (this.props.onError) {
            this.props.onError(error, errorInfo)
        }

        // Report error to monitoring service (if available)
        this.reportError(error, errorInfo)
    }

    private reportError(error: Error, errorInfo: ErrorInfo) {
        // In a real application, you would send this to your error monitoring service
        // Examples: Sentry, Bugsnag, LogRocket, etc.

        const errorReport = {
            message: error.message,
            stack: error.stack,
            componentStack: errorInfo.componentStack,
            errorId: this.state.errorId,
            timestamp: new Date().toISOString(),
            userAgent: navigator.userAgent,
            url: window.location.href
        }

        // For now, just log to console
        console.error('Error Report:', errorReport)

        // TODO: Send to error monitoring service
        // Example:
        // Sentry.captureException(error, {
        //   contexts: {
        //     react: {
        //       componentStack: errorInfo.componentStack
        //     }
        //   },
        //   tags: {
        //     errorId: this.state.errorId
        //   }
        // });
    }

    private handleRetry = () => {
        this.setState({
            hasError: false,
            error: null,
            errorInfo: null,
            errorId: null
        })
    };

    private handleGoHome = () => {
        window.location.href = '/'
    };

    private handleReload = () => {
        window.location.reload()
    };

    render() {
        if (this.state.hasError) {
            // Custom fallback UI
            if (this.props.fallback) {
                return this.props.fallback
            }

            // Default error UI
            return (
                <div className="min-h-screen bg-gray-50 flex flex-col justify-center py-12 sm:px-6 lg:px-8">
                    <div className="sm:mx-auto sm:w-full sm:max-w-md">
                        <div className="bg-white py-8 px-4 shadow sm:rounded-lg sm:px-10">
                            <div className="text-center">
                                <AlertTriangle className="mx-auto h-12 w-12 text-red-500" />
                                <h2 className="mt-4 text-lg font-medium text-gray-900">
                                    Something went wrong
                                </h2>
                                <p className="mt-2 text-sm text-gray-600">
                                    We're sorry, but something unexpected happened. Please try one of the options below.
                                </p>

                                {this.state.errorId && (
                                    <p className="mt-2 text-xs text-gray-500">
                                        Error ID: {this.state.errorId}
                                    </p>
                                )}
                            </div>

                            <div className="mt-6 space-y-3">
                                <button
                                    onClick={this.handleRetry}
                                    className="w-full flex justify-center items-center px-4 py-2 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
                                >
                                    <RefreshCw className="w-4 h-4 mr-2" />
                                    Try Again
                                </button>

                                <button
                                    onClick={this.handleGoHome}
                                    className="w-full flex justify-center items-center px-4 py-2 border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
                                >
                                    <Home className="w-4 h-4 mr-2" />
                                    Go to Home
                                </button>

                                <button
                                    onClick={this.handleReload}
                                    className="w-full flex justify-center items-center px-4 py-2 border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
                                >
                                    <RefreshCw className="w-4 h-4 mr-2" />
                                    Reload Page
                                </button>
                            </div>

                            {/* Development mode error details */}
                            {process.env.NODE_ENV === 'development' && this.state.error && (
                                <details className="mt-6">
                                    <summary className="cursor-pointer text-sm font-medium text-gray-700">
                                        Error Details (Development)
                                    </summary>
                                    <div className="mt-2 p-3 bg-gray-100 rounded text-xs font-mono text-gray-800 overflow-auto max-h-40">
                                        <div className="mb-2">
                                            <strong>Error:</strong> {this.state.error.message}
                                        </div>
                                        {this.state.error.stack && (
                                            <div className="mb-2">
                                                <strong>Stack:</strong>
                                                <pre className="whitespace-pre-wrap">{this.state.error.stack}</pre>
                                            </div>
                                        )}
                                        {this.state.errorInfo?.componentStack && (
                                            <div>
                                                <strong>Component Stack:</strong>
                                                <pre className="whitespace-pre-wrap">{this.state.errorInfo.componentStack}</pre>
                                            </div>
                                        )}
                                    </div>
                                </details>
                            )}
                        </div>
                    </div>
                </div>
            )
        }

        return this.props.children
    }
}

export default ErrorBoundary