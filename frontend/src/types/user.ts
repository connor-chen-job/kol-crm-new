export enum UserRole {
  ADMIN = 'admin',
  REGIONAL_MANAGER = 'regional_manager',
  BD_FULLTIME = 'bd_fulltime',
  BD_PARTTIME = 'bd_parttime',
}

export interface User {
  id: string
  email: string
  full_name: string
  role: UserRole
  region_id?: string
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
