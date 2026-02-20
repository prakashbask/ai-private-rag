import { useEffect } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { useAuthStore } from '../stores/authStore'
import api from '../services/api'

export default function OAuthCallbackPage() {
  const [searchParams] = useSearchParams()
  const navigate = useNavigate()
  const { setAuth } = useAuthStore()

  useEffect(() => {
    const code = searchParams.get('code')
    if (code) {
      handleCallback(code)
    } else {
      navigate('/login')
    }
  }, [searchParams, navigate])

  const handleCallback = async (code: string) => {
    try {
      const response = await api.get(`/api/auth/google/callback?code=${code}`)
      const { access_token } = response.data
      
      // Get user info
      const userResponse = await api.get('/api/auth/me', {
        headers: { Authorization: `Bearer ${access_token}` }
      })
      
      setAuth(access_token, userResponse.data)
      navigate('/')
    } catch (error) {
      console.error('OAuth callback failed:', error)
      alert('Authentication failed')
      navigate('/login')
    }
  }

  return <div className="min-h-screen flex items-center justify-center">Processing authentication...</div>
}
