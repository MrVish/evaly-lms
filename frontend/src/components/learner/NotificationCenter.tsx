/**
 * Notification center for completion notifications
 * Requirements: 8.5 - Completion status updates and notifications
 */

import { useState, useEffect } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import progressService from '../../services/progressService'
import { CompletionNotification } from '../../types/learner'
import { useAuth } from '../../contexts/AuthContext'

interface NotificationCenterProps {
    className?: string
}

export function NotificationCenter({ className = '' }: NotificationCenterProps) {
    const [isOpen, setIsOpen] = useState(false)
    const [showUnreadOnly, setShowUnreadOnly] = useState(false)
    const { user } = useAuth()
    const queryClient = useQueryClient()

    const { data: notifications = [], isLoading } = useQuery({
        queryKey: ['notifications', user?.id, showUnreadOnly],
        queryFn: () => progressService.getUserNotifications(user!.id, showUnreadOnly),
        enabled: !!user?.id,
        refetchInterval: 30000, // Refetch every 30 seconds
    })

    const markReadMutation = useMutation({
        mutationFn: (notificationId: string) =>
            progressService.markNotificationRead(user!.id, notificationId),
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ['notifications'] })
        },
    })

    const markAllReadMutation = useMutation({
        mutationFn: () => progressService.markAllNotificationsRead(user!.id),
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ['notifications'] })
        },
    })

    const unreadCount = notifications.filter(n => !n.is_read).length

    const handleMarkAsRead = (notificationId: string) => {
        markReadMutation.mutate(notificationId)
    }

    const handleMarkAllAsRead = () => {
        markAllReadMutation.mutate()
    }

    if (!user) return null

    return (
        <div className={`relative ${className}`}>
            {/* Notification Bell */}
            <button
                onClick={() => setIsOpen(!isOpen)}
                className="relative p-2 text-gray-600 hover:text-gray-900 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 rounded-lg"
                aria-label={`Notifications ${unreadCount > 0 ? `(${unreadCount} unread)` : ''}`}
            >
                <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        strokeWidth={2}
                        d="M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.158V11a6.002 6.002 0 00-4-5.659V5a2 2 0 10-4 0v.341C7.67 6.165 6 8.388 6 11v3.159c0 .538-.214 1.055-.595 1.436L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9"
                    />
                </svg>

                {unreadCount > 0 && (
                    <span className="absolute -top-1 -right-1 bg-red-500 text-white text-xs rounded-full h-5 w-5 flex items-center justify-center">
                        {unreadCount > 9 ? '9+' : unreadCount}
                    </span>
                )}
            </button>

            {/* Notification Dropdown */}
            {isOpen && (
                <div className="absolute right-0 mt-2 w-80 bg-white rounded-lg shadow-lg border border-gray-200 z-50">
                    {/* Header */}
                    <div className="px-4 py-3 border-b border-gray-200">
                        <div className="flex items-center justify-between">
                            <h3 className="text-lg font-medium text-gray-900">Notifications</h3>
                            <button
                                onClick={() => setIsOpen(false)}
                                className="text-gray-400 hover:text-gray-600"
                            >
                                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                                </svg>
                            </button>
                        </div>

                        <div className="flex items-center justify-between mt-2">
                            <label className="flex items-center">
                                <input
                                    type="checkbox"
                                    checked={showUnreadOnly}
                                    onChange={(e) => setShowUnreadOnly(e.target.checked)}
                                    className="rounded border-gray-300 text-blue-600 focus:ring-blue-500"
                                />
                                <span className="ml-2 text-sm text-gray-600">Unread only</span>
                            </label>

                            {unreadCount > 0 && (
                                <button
                                    onClick={handleMarkAllAsRead}
                                    disabled={markAllReadMutation.isPending}
                                    className="text-sm text-blue-600 hover:text-blue-800 disabled:opacity-50"
                                >
                                    Mark all read
                                </button>
                            )}
                        </div>
                    </div>

                    {/* Notifications List */}
                    <div className="max-h-96 overflow-y-auto">
                        {isLoading ? (
                            <div className="p-4 text-center text-gray-500">
                                <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-blue-600 mx-auto"></div>
                                <p className="mt-2">Loading notifications...</p>
                            </div>
                        ) : notifications.length === 0 ? (
                            <div className="p-4 text-center text-gray-500">
                                <svg className="w-12 h-12 mx-auto text-gray-300 mb-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.158V11a6.002 6.002 0 00-4-5.659V5a2 2 0 10-4 0v.341C7.67 6.165 6 8.388 6 11v3.159c0 .538-.214 1.055-.595 1.436L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9" />
                                </svg>
                                <p>No notifications</p>
                            </div>
                        ) : (
                            <div className="divide-y divide-gray-200">
                                {notifications.map((notification) => (
                                    <NotificationItem
                                        key={notification.id}
                                        notification={notification}
                                        onMarkAsRead={handleMarkAsRead}
                                    />
                                ))}
                            </div>
                        )}
                    </div>
                </div>
            )}
        </div>
    )
}

interface NotificationItemProps {
    notification: CompletionNotification
    onMarkAsRead: (id: string) => void
}

function NotificationItem({ notification, onMarkAsRead }: NotificationItemProps) {
    const icon = progressService.getNotificationIcon(notification.notification_type)
    const colorClass = progressService.getNotificationColor(notification.notification_type)

    return (
        <div
            className={`p-4 hover:bg-gray-50 transition-colors ${!notification.is_read ? 'bg-blue-50' : ''
                }`}
        >
            <div className="flex items-start space-x-3">
                <div className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${colorClass}`}>
                    <span className="text-lg">{icon}</span>
                </div>

                <div className="flex-1 min-w-0">
                    <div className="flex items-center justify-between">
                        <p className={`text-sm font-medium ${!notification.is_read ? 'text-gray-900' : 'text-gray-700'}`}>
                            {notification.title}
                        </p>
                        {!notification.is_read && (
                            <button
                                onClick={() => onMarkAsRead(notification.id)}
                                className="ml-2 text-xs text-blue-600 hover:text-blue-800"
                            >
                                Mark read
                            </button>
                        )}
                    </div>

                    <p className="text-sm text-gray-600 mt-1">
                        {notification.message}
                    </p>

                    <p className="text-xs text-gray-400 mt-2">
                        {new Date(notification.created_at).toLocaleDateString()} at{' '}
                        {new Date(notification.created_at).toLocaleTimeString([], {
                            hour: '2-digit',
                            minute: '2-digit'
                        })}
                    </p>
                </div>
            </div>
        </div>
    )
}

// Notification Toast Component for real-time notifications
interface NotificationToastProps {
    notification: CompletionNotification
    onClose: () => void
    autoClose?: boolean
    duration?: number
}

export function NotificationToast({
    notification,
    onClose,
    autoClose = true,
    duration = 5000
}: NotificationToastProps) {
    useEffect(() => {
        if (autoClose) {
            const timer = setTimeout(onClose, duration)
            return () => clearTimeout(timer)
        }
    }, [autoClose, duration, onClose])

    const icon = progressService.getNotificationIcon(notification.notification_type)
    const colorClass = progressService.getNotificationColor(notification.notification_type)

    return (
        <div className="fixed top-4 right-4 max-w-sm w-full bg-white rounded-lg shadow-lg border border-gray-200 z-50 animate-slide-in-right">
            <div className="p-4">
                <div className="flex items-start space-x-3">
                    <div className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${colorClass}`}>
                        <span className="text-lg">{icon}</span>
                    </div>

                    <div className="flex-1 min-w-0">
                        <p className="text-sm font-medium text-gray-900">
                            {notification.title}
                        </p>
                        <p className="text-sm text-gray-600 mt-1">
                            {notification.message}
                        </p>
                    </div>

                    <button
                        onClick={onClose}
                        className="flex-shrink-0 text-gray-400 hover:text-gray-600"
                    >
                        <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                        </svg>
                    </button>
                </div>
            </div>
        </div>
    )
}