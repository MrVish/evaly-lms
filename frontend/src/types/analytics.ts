export interface TeamMembership {
  team_id: string
  role: 'platform_admin' | 'team_admin' | 'content_author' | 'learner' | 'manager'
}

export interface User {
  id: string
  email: string
  name: string
  team_memberships?: TeamMembership[]
}