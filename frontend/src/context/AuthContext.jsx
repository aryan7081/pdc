import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react'
import { authApi } from '../api/client'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    try {
      return JSON.parse(localStorage.getItem('user') || 'null')
    } catch {
      return null
    }
  })
  const [loading, setLoading] = useState(!!localStorage.getItem('access'))

  const refreshMe = useCallback(async () => {
    if (!localStorage.getItem('access')) {
      setLoading(false)
      return null
    }
    try {
      const { data } = await authApi.me()
      setUser(data)
      localStorage.setItem('user', JSON.stringify(data))
      return data
    } catch {
      setUser(null)
      localStorage.removeItem('user')
      localStorage.removeItem('access')
      localStorage.removeItem('refresh')
      return null
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    refreshMe()
  }, [refreshMe])

  const login = async (username, password) => {
    const { data } = await authApi.login(username, password)
    localStorage.setItem('access', data.access)
    localStorage.setItem('refresh', data.refresh)
    localStorage.setItem('user', JSON.stringify(data.user))
    setUser(data.user)
    return data.user
  }

  const logout = () => {
    localStorage.removeItem('access')
    localStorage.removeItem('refresh')
    localStorage.removeItem('user')
    setUser(null)
  }

  const value = useMemo(
    () => ({ user, loading, login, logout, refreshMe, isAuthenticated: !!user }),
    [user, loading, refreshMe]
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export const useAuth = () => {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used within AuthProvider')
  return ctx
}

export const roleHome = (role) => {
  switch (role) {
    case 'ADMIN':
      return '/app/admin'
    case 'TEACHER':
      return '/app/teacher'
    case 'STUDENT':
      return '/app/student'
    case 'PARENT':
      return '/app/parent'
    default:
      return '/login'
  }
}
