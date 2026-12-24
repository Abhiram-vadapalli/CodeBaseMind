
import {
  useState,
  useEffect,
  useCallback,
} from 'react'

import { WorkspaceContext } from '../hooks/useWorkspace'

import useRepository from '../hooks/useRepository'

import apiClient from '../api/client'


export default function WorkspaceProvider({ children }) {

  // Layout state

  const [sidebarCollapsed, setSidebarCollapsed] =
    useState(false)

  const [contextOpen, setContextOpen] =
    useState(true)

  const [mobileSidebarOpen, setMobileSidebarOpen] =
    useState(false)

  const [commandOpen, setCommandOpen] =
    useState(false)

  const [backendStatus, setBackendStatus] =
    useState('checking')


  // Single source of truth for repository state

  const {
    repositories,
    activeRepository,
    activeRepositoryId,
    selectRepository,
    isRepositoryReady,
  } = useRepository()


  // Compatibility with existing workspace components

  const setActiveRepository = useCallback(
    (repository) => {
      return selectRepository(
        repository?.repository_id || null
      )
    },
    [selectRepository]
  )


  // Backend connectivity

  const checkBackend = useCallback(async (signal) => {

    setBackendStatus('checking')

    try {

      const response = await apiClient.get(
        '/openapi.json',
        {
          timeout: 10000,
          signal,
        }
      )

      if (signal?.aborted) return

      if (!response.data?.openapi) {
        throw new Error('Invalid API response')
      }

      setBackendStatus('connected')

    } catch {

      if (!signal?.aborted) {
        setBackendStatus('disconnected')
      }

    }

  }, [])


  useEffect(() => {

    const controller = new AbortController()

    checkBackend(controller.signal)

    return () => controller.abort()

  }, [checkBackend])


  // Keyboard shortcuts

  useEffect(() => {

    const handleKeyDown = (event) => {

      if (
        (event.ctrlKey || event.metaKey) &&
        event.key.toLowerCase() === 'k'
      ) {

        event.preventDefault()

        setCommandOpen(
          (previous) => !previous
        )

      }

    }

    window.addEventListener(
      'keydown',
      handleKeyDown
    )

    return () => {

      window.removeEventListener(
        'keydown',
        handleKeyDown
      )

    }

  }, [])


  // Layout controls

  const toggleSidebar = () => {

    setSidebarCollapsed(
      (previous) => !previous
    )

  }


  const toggleContext = () => {

    setContextOpen(
      (previous) => !previous
    )

  }


  const value = {

    sidebarCollapsed,
    toggleSidebar,

    contextOpen,
    toggleContext,

    mobileSidebarOpen,
    setMobileSidebarOpen,

    commandOpen,
    setCommandOpen,

    repositories,
    activeRepository,
    activeRepositoryId,
    setActiveRepository,
    selectRepository,
    isRepositoryReady,

    backendStatus,
    checkBackend,

  }


  return (

    <WorkspaceContext.Provider value={value}>

      {children}

    </WorkspaceContext.Provider>

  )

}
