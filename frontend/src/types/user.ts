export enum UserRole {
  ADMIN = 'admin',
  MANAGER = 'manager',
  OPERATOR = 'operator',
  VIEWER = 'viewer',
}

export interface User {
  id: number
  email: string
  full_name: string
  role: UserRole
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface Token {
  access_token: string
  refresh_token: string
  token_type: string
}

export interface LoginPayload {
  email: string
  password: string
}

export interface UserCreatePayload {
  email: string
  full_name: string
  password: string
  role: UserRole
}

export interface UserUpdatePayload {
  full_name?: string
  role?: UserRole
  is_active?: boolean
  password?: string
}
