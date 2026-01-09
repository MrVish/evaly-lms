import React, { useState, useEffect } from 'react'
import { useAuth } from '../../contexts/AuthContext'
import { adminService, TeamMembership } from '../../services/adminService'

const TeamManagement: React.FC = () => {
    const { user } = useAuth()
    const [selectedTeam, setSelectedTeam] = useState<string>('')
    const [teamMembers, setTeamMembers] = useState<TeamMembership[]>([])
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState<string | null>(null)

    // Get teams user can manage
    const managedTeams = user?.team_memberships?.filter(
        (m: any) => m.role === 'platform_admin' || m.role === 'team_admin'
    ) || []

    useEffect(() => {
        // Set default team
        if (managedTeams.length > 0 && !selectedTeam) {
            setSelectedTeam(managedTeams[0].team_id)
        }
    }, [managedTeams, selectedTeam])

    useEffect(() => {
        if (selectedTeam) {
            fetchTeamMembers()
        }
    }, [selectedTeam])

    const fetchTeamMembers = async () => {
        if (!selectedTeam) return

        try {
            setLoading(true)
            const members = await adminService.getTeamMembers(selectedTeam)
            setTeamMembers(members)
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to load team members')
        } finally {
            setLoading(false)
        }
    }

    const handleRoleChange = async (membershipId: string, newRole: string) => {
        try {
            await adminService.updateTeamMemberRole(selectedTeam, membershipId, { role: newRole as any })
            await fetchTeamMembers() // Refresh the list
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to update role')
        }
    }

    const handleRemoveMember = async (membershipId: string) => {
        if (!confirm('Are you sure you want to remove this team member?')) return

        try {
            await adminService.removeTeamMember(selectedTeam, membershipId)
            await fetchTeamMembers() // Refresh the list
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to remove team member')
        }
    }

    const roleLabels = {
        platform_admin: 'Platform Admin',
        team_admin: 'Team Admin',
        content_author: 'Content Author',
        manager: 'Manager',
        learner: 'Learner',
    }

    return (
        <div className="space-y-6">
            <div className="bg-white shadow rounded-lg">
                <div className="px-6 py-4 border-b border-gray-200">
                    <div className="flex justify-between items-center">
                        <h2 className="text-lg font-medium text-gray-900">Team Management</h2>
                        <button
                            className="bg-blue-600 text-white px-4 py-2 rounded-md text-sm font-medium hover:bg-blue-700"
                            disabled
                        >
                            Add Member
                        </button>
                    </div>
                </div>

                <div className="p-6">
                    {/* Team Selection */}
                    <div className="mb-6">
                        <label className="block text-sm font-medium text-gray-700 mb-2">
                            Select Team
                        </label>
                        <select
                            value={selectedTeam}
                            onChange={(e) => setSelectedTeam(e.target.value)}
                            className="block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                        >
                            <option value="">Select a team...</option>
                            {managedTeams.map((membership: any) => (
                                <option key={membership.team_id} value={membership.team_id}>
                                    {membership.team?.name || `Team ${membership.team_id}`}
                                </option>
                            ))}
                        </select>
                    </div>

                    {error && (
                        <div className="bg-red-50 border border-red-200 rounded-md p-4 mb-6">
                            <div className="text-sm text-red-700">{error}</div>
                        </div>
                    )}

                    {/* Team Members List */}
                    {selectedTeam && (
                        <div>
                            <h3 className="text-lg font-medium text-gray-900 mb-4">Team Members</h3>

                            {loading ? (
                                <div className="flex justify-center py-8">
                                    <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-blue-600"></div>
                                </div>
                            ) : (
                                <div className="overflow-hidden shadow ring-1 ring-black ring-opacity-5 md:rounded-lg">
                                    <table className="min-w-full divide-y divide-gray-300">
                                        <thead className="bg-gray-50">
                                            <tr>
                                                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                                                    User
                                                </th>
                                                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                                                    Role
                                                </th>
                                                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                                                    Joined
                                                </th>
                                                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                                                    Actions
                                                </th>
                                            </tr>
                                        </thead>
                                        <tbody className="bg-white divide-y divide-gray-200">
                                            {teamMembers.map((member) => (
                                                <tr key={member.id}>
                                                    <td className="px-6 py-4 whitespace-nowrap">
                                                        <div>
                                                            <div className="text-sm font-medium text-gray-900">
                                                                {member.user?.name || 'Unknown User'}
                                                            </div>
                                                            <div className="text-sm text-gray-500">
                                                                {member.user?.email || 'No email'}
                                                            </div>
                                                        </div>
                                                    </td>
                                                    <td className="px-6 py-4 whitespace-nowrap">
                                                        <select
                                                            value={member.role}
                                                            onChange={(e) => handleRoleChange(member.id, e.target.value)}
                                                            className="text-sm border border-gray-300 rounded px-2 py-1"
                                                        >
                                                            {Object.entries(roleLabels).map(([value, label]) => (
                                                                <option key={value} value={value}>
                                                                    {label}
                                                                </option>
                                                            ))}
                                                        </select>
                                                    </td>
                                                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                                                        {new Date(member.created_at).toLocaleDateString()}
                                                    </td>
                                                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                                                        <button
                                                            onClick={() => handleRemoveMember(member.id)}
                                                            className="text-red-600 hover:text-red-900"
                                                        >
                                                            Remove
                                                        </button>
                                                    </td>
                                                </tr>
                                            ))}
                                        </tbody>
                                    </table>
                                </div>
                            )}
                        </div>
                    )}
                </div>
            </div>
        </div>
    )
}

export default TeamManagement