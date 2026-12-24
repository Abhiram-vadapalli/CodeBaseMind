import axios from 'axios'

const BASE_URL =
  import.meta.env.VITE_API_BASE_URL ||
  'http://localhost:8000'

const authClient = axios.create({
  baseURL: BASE_URL,
  withCredentials: true,
  timeout: 30000,
})

export const signup = async (data) =>
  (await authClient.post('/auth/signup', data)).data

export const login = async (data) =>
  (await authClient.post('/auth/login', data)).data

export const verifyEmail = async (token) =>
  (await authClient.post('/auth/verify-email', { token })).data

export const resendVerification = async (email) =>
  (await authClient.post('/auth/resend-verification', { email })).data

export const forgotPassword = async (email) =>
  (await authClient.post('/auth/forgot-password', { email })).data

export const resetPassword = async (token, new_password) =>
  (await authClient.post('/auth/reset-password', {
    token,
    new_password,
  })).data

export const refreshSession = async (refresh_token) =>
  (await authClient.post('/auth/refresh', {
    refresh_token,
  })).data

export const getCurrentUser = async (token) =>
  (await authClient.get('/auth/me', {
    headers: { Authorization: `Bearer ${token}` },
  })).data

export const logout = async (token) =>
  (await authClient.post('/auth/logout', null, {
    headers: { Authorization: `Bearer ${token}` },
  })).data

export const githubLogin = () => {
  window.location.assign(`${BASE_URL}/auth/github`)
}

export const exchangeGithubSession = async () =>
  (await authClient.post('/auth/github/exchange')).data