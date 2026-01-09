import React from 'react'
import ReactDOM from 'react-dom/client'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import App from './App.tsx'
import './index.css'
import errorService from './services/errorService'

const queryClient = new QueryClient({
    defaultOptions: {
        queries: {
            staleTime: 5 * 60 * 1000, // 5 minutes
            retry: (failureCount, error: any) => {
                // Don't retry on authentication errors
                if (error?.status === 401 || error?.status === 403) {
                    return false
                }

                // Don't retry on validation errors
                if (error?.status === 422) {
                    return false
                }

                // Retry up to 3 times for other errors
                return failureCount < 3
            },
            retryDelay: (attemptIndex) => Math.min(1000 * 2 ** attemptIndex, 30000),
            onError: (error: any) => {
                console.error('Query error:', error)
                // Global query error handling can be added here
            }
        },
        mutations: {
            retry: (failureCount, error: any) => {
                // Don't retry mutations on client errors (4xx)
                if (error?.status >= 400 && error?.status < 500) {
                    return false
                }

                // Retry up to 2 times for server errors
                return failureCount < 2
            },
            retryDelay: (attemptIndex) => Math.min(1000 * 2 ** attemptIndex, 10000),
            onError: (error: any) => {
                console.error('Mutation error:', error)
                // Global mutation error handling can be added here
            }
        },
    },
})

// Set up global error handling
errorService.onError((error) => {
    console.error('Global error caught:', error)
    // Additional global error handling logic can be added here
})

ReactDOM.createRoot(document.getElementById('root')!).render(
    <React.StrictMode>
        <QueryClientProvider client={queryClient}>
            <App />
        </QueryClientProvider>
    </React.StrictMode>,
)