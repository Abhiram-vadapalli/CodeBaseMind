import {
  BrowserRouter,
  Routes,
  Route,
  Outlet,
} from 'react-router-dom'

import { MotionConfig } from 'framer-motion'

// Context providers
import AuthProvider from './context/AuthContext'
import RepositoryProvider from './context/RepositoryProvider'
import WorkspaceProvider from './context/WorkspaceContext'
import ChatProvider from './context/ChatProvider'

// Authentication
import useAuth from './hooks/useAuth'
import ProtectedRoute from './components/auth/ProtectedRoute'

// Layout
import AppLayout from './components/layout/AppLayout'

// Existing feature pages
import WorkspacePage from './pages/WorkspacePage'
import RepositoriesPage from './pages/RepositoriesPage'
import OverviewPage from './pages/OverviewPage'
import DependenciesPage from './pages/DependenciesPage'
import ImpactPage from './pages/ImpactPage'
import BugInvestigatorPage from './pages/BugInvestigatorPage'
import MemoryPage from './pages/MemoryPage'
import OnboardingPage from './pages/OnboardingPage'
import PlaceholderPage from './pages/PlaceholderPage'
import NotFoundPage from './pages/NotFoundPage'

// Authentication pages
import LoginPage from './pages/LoginPage'
import SignupPage from './pages/SignupPage'
import VerifyEmailPage from './pages/VerifyEmailPage'
import ForgotPasswordPage from './pages/ForgotPasswordPage'
import ResetPasswordPage from './pages/ResetPasswordPage'
import OAuthCallbackPage from './pages/OAuthCallbackPage'

// Utilities
import { NAVIGATION } from './constants/navigation'
import { Toast } from './components/ui'


// Mount repository and workspace providers
// only after successful authentication.

function PrivateWorkspace() {
  const { user } = useAuth()

  if (!user) {
    return null
  }

  return (
    <RepositoryProvider key={user.id}>

      <WorkspaceProvider>

        <ChatProvider>

          <Outlet />

        </ChatProvider>

      </WorkspaceProvider>

    </RepositoryProvider>
  )
}


function App() {

  const implementedRoutes = [
    '/',
    '/repositories',
    '/overview',
    '/dependencies',
    '/impact',
    '/bug-investigator',
    '/memory',
    '/onboarding',
  ]

  return (

    <MotionConfig reducedMotion="user">

      <BrowserRouter>

        <AuthProvider>

          <Routes>

            {/* Public authentication routes */}

            <Route
              path="/login"
              element={<LoginPage />}
            />

            <Route
              path="/signup"
              element={<SignupPage />}
            />

            <Route
              path="/verify-email"
              element={<VerifyEmailPage />}
            />

            <Route
              path="/forgot-password"
              element={<ForgotPasswordPage />}
            />

            <Route
              path="/reset-password"
              element={<ResetPasswordPage />}
            />

            <Route
              path="/oauth/callback"
              element={<OAuthCallbackPage />}
            />


            {/* Protected application routes */}

            <Route element={<ProtectedRoute />}>

              <Route element={<PrivateWorkspace />}>

                <Route element={<AppLayout />}>

                  <Route
                    index
                    element={<WorkspacePage />}
                  />

                  <Route
                    path="/repositories"
                    element={<RepositoriesPage />}
                  />

                  <Route
                    path="/overview"
                    element={<OverviewPage />}
                  />

                  <Route
                    path="/dependencies"
                    element={<DependenciesPage />}
                  />

                  <Route
                    path="/impact"
                    element={<ImpactPage />}
                  />

                  <Route
                    path="/bug-investigator"
                    element={<BugInvestigatorPage />}
                  />

                  <Route
                    path="/memory"
                    element={<MemoryPage />}
                  />

                  <Route
                    path="/onboarding"
                    element={<OnboardingPage />}
                  />


                  {/* Preserve additional navigation pages */}

                  {NAVIGATION
                    .filter(
                      item =>
                        !implementedRoutes.includes(item.path)
                    )
                    .map(item => (

                      <Route
                        key={item.id}
                        path={item.path}
                        element={
                          <PlaceholderPage item={item} />
                        }
                      />

                    ))}


                  <Route
                    path="*"
                    element={<NotFoundPage />}
                  />

                </Route>

              </Route>

            </Route>

          </Routes>

          <Toast />

        </AuthProvider>

      </BrowserRouter>

    </MotionConfig>

  )
}

export default App