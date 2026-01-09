/**
 * Connection status indicator component for showing online/offline status
 * and queued operations count.
 */

import React, { useState, useEffect } from 'react'
import { Wifi, WifiOff, Clock, CheckCircle } from 'lucide-react'
import errorService from '../../services/errorService'

interface ConnectionStatusProps {
    className?: string
}

const ConnectionStatus: React.FC<ConnectionStatusProps> = ({ className = '' }) => {
    const [isOnline, setIsOnline] = useState(navigator.onLine)
    const [queuedCount, setQueuedCount] = useState(0)
    const [showDetails, setShowDetails] = useState(false)
    const [isSyncing, setIsSyncing] = useState(false)

    useEffect(() => {
        const updateStatus = () => {
            setIsOnline(errorService.isConnected())
            setQueuedCount(errorService.getQueuedRequestsCount())
        }

        // Initial status
        updateStatus()

        // Listen for online/offline events
        const handleOnline = () => {
            setIsOnline(true)
            updateStatus()
        }

        const handleOffline = () => {
            setIsOnline(false)
            updateStatus()
        }

        window.addEventListener('online', handleOnline)
        window.addEventListener('offline', handleOffline)

        // Update queued count periodically
        const interval = setInterval(updateStatus, 5000)

        return () => {
            window.removeEventListener('online', handleOnline)
            window.removeEventListener('offline', handleOffline)
            clearInterval(interval)
        }
    }, [])

    const handleSync = async () => {
        if (!isOnline || queuedCount === 0) return

        setIsSyncing(true)
        try {
            await errorService.forceSync()
            setQueuedCount(errorService.getQueuedRequestsCount())
        } catch (error) {
            console.error('Manual sync failed:', error)
        } finally {
            setIsSyncing(false)
        }
    }

    // Don't show anything if online and no queued items
    if (isOnline && queuedCount === 0) {
        return null
    }

    return (
        <div className={`fixed top-4 right-4 z-50 ${className}`}>
            <div
                className={`
          flex items-center space-x-2 px-3 py-2 rounded-lg shadow-lg cursor-pointer transition-all duration-200
          ${isOnline
                        ? 'bg-blue-50 border border-blue-200 text-blue-800'
                        : 'bg-red-50 border border-red-200 text-red-800'
                    }
          ${showDetails ? 'rounded-b-none' : ''}
        `}
                onClick={() => setShowDetails(!showDetails)}
            >
                {isOnline ? (
                    <Wifi className="w-4 h-4" />
                ) : (
                    <WifiOff className="w-4 h-4" />
                )}

                <span className="text-sm font-medium">
                    {isOnline ? 'Online' : 'Offline'}
                </span>

                {queuedCount > 0 && (
                    <>
                        <Clock className="w-4 h-4" />
                        <span className="text-sm">
                            {queuedCount} queued
                        </span>
                    </>
                )}
            </div>

            {showDetails && (
                <div className={`
          absolute top-full left-0 right-0 rounded-b-lg shadow-lg border-t-0
          ${isOnline
                        ? 'bg-blue-50 border border-blue-200'
                        : 'bg-red-50 border border-red-200'
                    }
        `}>
                    <div className="p-3 space-y-2">
                        <div className="text-xs text-gray-600">
                            {isOnline ? (
                                <div className="flex items-center space-x-1">
                                    <CheckCircle className="w-3 h-3 text-green-500" />
                                    <span>Connected to server</span>
                                </div>
                            ) : (
                                <div>
                                    <p>You're currently offline.</p>
                                    <p>Changes will be saved when connection is restored.</p>
                                </div>
                            )}
                        </div>

                        {queuedCount > 0 && (
                            <div className="text-xs text-gray-600">
                                <p>{queuedCount} operations waiting to sync:</p>
                                <ul className="list-disc list-inside ml-2 mt-1">
                                    <li>Time tracking data</li>
                                    <li>Assessment progress</li>
                                    <li>Content interactions</li>
                                </ul>
                            </div>
                        )}

                        {isOnline && queuedCount > 0 && (
                            <button
                                onClick={handleSync}
                                disabled={isSyncing}
                                className={`
                  w-full px-2 py-1 text-xs rounded border transition-colors
                  ${isSyncing
                                        ? 'bg-gray-100 text-gray-400 cursor-not-allowed'
                                        : 'bg-white text-blue-700 border-blue-300 hover:bg-blue-50'
                                    }
                `}
                            >
                                {isSyncing ? 'Syncing...' : 'Sync Now'}
                            </button>
                        )}
                    </div>
                </div>
            )}
        </div>
    )
}

export default ConnectionStatus