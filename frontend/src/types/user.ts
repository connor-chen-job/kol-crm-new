export enum UserRole {
  ADMIN = 'admin',
  REGIONAL_MANAGER = 'regional_manager',
  PAYFI_BD = 'payfi_bd',
  TRADING_BD = 'trading_bd',
}

export interface User {
  id: string
  email: string
  full_name: string
  role: UserRole
  region_id?: string
  is_active: boolean
  can_view_all_kols?: boolean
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
  region_id?: string
  can_view_all_kols?: boolean
}

export interface UserUpdatePayload {
  full_name?: string
  role?: UserRole
  region_id?: string
  is_active?: boolean
  password?: string
  can_view_all_kols?: boolean
}
