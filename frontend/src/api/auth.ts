import client from './client'
import type { Token, User, LoginPayload } from '@/types/user'

export function login(payload: LoginPayload) {
  const formData = new URLSearchParams()
  formData.append('username', payload.email)
  formData.append('password', payload.password)
  return client.post<Token>('/auth/login', formData, {
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
  })
}

export function refresh(refreshToken: string) {
  return client.post<Token>('/auth/refresh', { refresh_token: refreshToken })
}

export function getMe() {
  return client.get<User>('/auth/me')
}
