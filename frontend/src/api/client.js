import axios from 'axios'

import { normalizeApiError } from '../utils/apiError'

import {
  getSession,
  clearSession,
  refreshAccessToken,
} from '../utils/authStorage'

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || '/api'

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 180000,
  headers: {
    Accept: 'application/json',
  },
  transitional: {
    clarifyTimeoutError: true,
  },
})

apiClient.interceptors.request.use((config) => {
  const session = getSession()

  if (session?.access_token) {
    config.headers.Authorization =
      `Bearer ${session.access_token}`
  }

  return config
})

apiClient.interceptors.response.use(
  (response) => response,

  async (error) => {
    const originalRequest = error.config

    if (
      error.response?.status === 401 &&
      originalRequest &&
      !originalRequest._retry &&
      getSession()
    ) {
      originalRequest._retry = true

      let token

      try {
        token = await refreshAccessToken()
      } catch {
        clearSession()
        window.location.replace('/login')
        return Promise.reject(normalizeApiError(error))
      }

      originalRequest.headers.Authorization =
        `Bearer ${token}`

      return apiClient(originalRequest)
    }

    return Promise.reject(normalizeApiError(error))
  }
)

export default apiClient