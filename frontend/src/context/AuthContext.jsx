import { createContext, useContext, useEffect, useState } from 'react'
import { getCurrentUser, login as loginRequest } from '../network/authApi'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [isLoading, setIsLoading] = useState(true)
  const [authError, setAuthError] = useState(null)

  useEffect(() => {
    let cancelled = false

    async function restoreSession() {
      try {
        const currentUser = await getCurrentUser()
        if (!cancelled) {
          setUser(currentUser)
          setAuthError(null)
        }
      } catch (error) {
        if (cancelled) return

        if (error?.status === 401) {
          setUser(null)
          setAuthError(null)
        } else {
          setUser(null)
          setAuthError(
            error?.message || 'Unable to check your session. Please try again.',
          )
        }
      } finally {
        if (!cancelled) setIsLoading(false)
      }
    }

    restoreSession()

    return () => {
      cancelled = true
    }
  }, [])

  async function login(credentials) {
    const loggedInUser = await loginRequest(credentials)
    setUser(loggedInUser)
    setAuthError(null)
    return loggedInUser
  }

  const value = {
    user,
    isLoading,
    authError,
    isAuthenticated: Boolean(user),
    login,
  }

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

// The hook shares this file with its provider so callers have a single import.
// oxlint-disable-next-line react/only-export-components
export function useAuth() {
  const context = useContext(AuthContext)

  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider')
  }

  return context
}
