import axios from 'axios'


// Regular backend API

const BASE_URL = (
  import.meta.env.VITE_API_BASE_URL ||
  'http://localhost:8000'
).replace(/\/+$/, '')


// Production OAuth uses the Vercel proxy.
// Local development continues using the backend.

const OAUTH_BASE_URL = import.meta.env.PROD
  ? window.location.origin
  : BASE_URL


// Main authentication client

const authClient = axios.create({
  baseURL: BASE_URL,
  withCredentials: true,
  timeout: 30000,
})


// Dedicated GitHub OAuth client

const oauthClient = axios.create({
  baseURL: OAUTH_BASE_URL,
  withCredentials: true,
  timeout: 30000,
})


// Signup

export const signup = async (data) =>
  (await authClient.post('/auth/signup', data)).data


// Login

export const login = async (data) =>
  (await authClient.post('/auth/login', data)).data


// Verify email

export const verifyEmail = async (token) =>
  (await authClient.post('/auth/verify-email', {
    token,
  })).data


// Resend verification

export const resendVerification = async (email) =>
  (await authClient.post('/auth/resend-verification', {
    email,
  })).data


// Forgot password

export const forgotPassword = async (email) =>
  (await authClient.post('/auth/forgot-password', {
    email,
  })).data


// Reset password

export const resetPassword = async (token, new_password) =>
  (await authClient.post('/auth/reset-password', {
    token,
    new_password,
  })).data


// Refresh session

export const refreshSession = async (refresh_token) =>
  (await authClient.post('/auth/refresh', {
    refresh_token,
  })).data


// Current user

export const getCurrentUser = async (token) =>
  (await authClient.get('/auth/me', {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  })).data


// Logout

export const logout = async (token) =>
  (await authClient.post('/auth/logout', null, {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  })).data


// GitHub OAuth login

export const githubLogin = () => {
  window.location.assign(
    `${OAUTH_BASE_URL}/auth/github`
  )
}


// Exchange GitHub OAuth session

export const exchangeGithubSession = async () =>
  (await oauthClient.post(
    '/auth/github/exchange'
  )).data