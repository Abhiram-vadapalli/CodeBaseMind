
import {
  useState,
  useEffect,
  useCallback,
  useMemo,
  useRef,
} from 'react'

import RepositoryContext from './RepositoryContext'

import {
  listRepositories,
  getRepositoryStatus,
} from '../api/repositoryApi'

import {
  getErrorMessage,
  isRequestCancelled,
} from '../utils/apiError'

import {
  getSavedRepositoryId,
  saveRepositoryId,
  clearSavedRepositoryId,
} from '../utils/repositoryStorage'

import {
  isValidRepositoryId,
} from '../utils/repositoryNavigation'


export default function RepositoryProvider({
  children,
}) {

  // ---------------------------------------------
  // Repository state
  // ---------------------------------------------

  const [repositories, setRepositories] =
    useState([])

const [activeRepositoryId, setActiveRepositoryId] =
  useState(() => {

    const savedId = getSavedRepositoryId()

    return isValidRepositoryId(savedId)
      ? savedId
      : null

  })

  const [loading, setLoading] =
    useState(true)

  const [initialized, setInitialized] =
    useState(false)

  const [error, setError] =
    useState(null)

  const [warnings, setWarnings] =
    useState([])


  // ---------------------------------------------
  // Request management
  // ---------------------------------------------

  const listControllerRef = useRef(null)

  const statusControllersRef =
    useRef(new Map())

  const selectionRef =
    useRef(activeRepositoryId)

  const repositoriesRef =
    useRef([])


  // ---------------------------------------------
  // Persist repository selection
  // ---------------------------------------------

  const updateSelection = useCallback(
    (repositoryId) => {

      selectionRef.current = repositoryId

      setActiveRepositoryId(repositoryId)

      if (repositoryId) {
        saveRepositoryId(repositoryId)
      } else {
        clearSavedRepositoryId()
      }

    },
    []
  )


  // ---------------------------------------------
  // Refresh repository list
  // ---------------------------------------------

  const refreshRepositories = useCallback(
    async () => {

      // Cancel an older listing request.

      listControllerRef.current?.abort()

      // Cancel status requests to avoid applying
      // stale status responses over the new list.

      for (
        const controller of
        statusControllersRef.current.values()
      ) {
        controller.abort()
      }

      statusControllersRef.current.clear()

      const controller =
        new AbortController()

      listControllerRef.current = controller

      setLoading(true)

      setError(null)

      try {

        const data = await listRepositories({
          signal: controller.signal,
        })

if (
  controller.signal.aborted ||
  listControllerRef.current !== controller
) {
  return null
}

        const items = data.repositories

        repositoriesRef.current = items

        setRepositories(items)

        const listingWarnings =
          Array.isArray(data.warnings)
            ? data.warnings
            : []

        setWarnings(listingWarnings)

        const currentId =
          selectionRef.current

        const selectionExists = items.some(
          (repository) =>
            repository.repository_id === currentId
        )

        // Restore the previous selection only
        // when it still exists in the backend.

        if (currentId && !selectionExists) {

          // An incomplete listing may have omitted
          // a repository temporarily.

          if (listingWarnings.length === 0) {
            updateSelection(null)
          }

        }

        setInitialized(true)

        return data

} catch (requestError) {

  if (
    listControllerRef.current === controller &&
    !controller.signal.aborted &&
    !isRequestCancelled(requestError)
  ) {

    setError(
      getErrorMessage(requestError)
    )

  }

  return null

} finally {

  if (
    listControllerRef.current === controller &&
    !controller.signal.aborted
  ) {

    listControllerRef.current = null

    setLoading(false)

    setInitialized(true)

  }

}

    },
    [updateSelection]
  )


  // ---------------------------------------------
  // Select a repository
  // ---------------------------------------------

 const selectRepository = useCallback(
  (repositoryId) => {

    if (
      repositoryId === null ||
      repositoryId === undefined ||
      repositoryId === ''
    ) {

      updateSelection(null)

      return true

    }

    if (!isValidRepositoryId(repositoryId)) {
      return false
    }

    const repositoryExists =
      repositoriesRef.current.some(
        repository =>
          repository.repository_id === repositoryId
      )

    if (!repositoryExists) {
      return false
    }

    if (selectionRef.current === repositoryId) {
      return true
    }

    updateSelection(repositoryId)

    return true

  },
  [updateSelection]
)
  // ---------------------------------------------
  // Clear repository selection
  // ---------------------------------------------

  const clearActiveRepository = useCallback(
    () => {
      updateSelection(null)
    },
    [updateSelection]
  )


  // ---------------------------------------------
  // Refresh a single repository
  // ---------------------------------------------

  const refreshRepositoryStatus = useCallback(
    async (repositoryId) => {

      if (!isValidRepositoryId(repositoryId)) {
  return null
}

      const controllers =
        statusControllersRef.current

      controllers.get(repositoryId)?.abort()

      const controller =
        new AbortController()

      controllers.set(
        repositoryId,
        controller
      )

      try {

        const repository =
          await getRepositoryStatus(
            repositoryId,
            {
              signal: controller.signal,
            }
          )

        if (controller.signal.aborted) {
          return null
        }

        const exists =
          repositoriesRef.current.some(
            (item) =>
              item.repository_id === repositoryId
          )

        const updatedRepositories = exists
          ? repositoriesRef.current.map(
              (item) =>
                item.repository_id === repositoryId
                  ? repository
                  : item
            )
          : [
              ...repositoriesRef.current,
              repository,
            ]

        repositoriesRef.current =
          updatedRepositories

        setRepositories(updatedRepositories)

        return repository

      } catch (requestError) {

       if (
  controller.signal.aborted ||
  controllers.get(repositoryId) !== controller ||
  isRequestCancelled(requestError)
) {
  return null
}
        throw requestError

      } finally {

        if (
          controllers.get(repositoryId) ===
          controller
        ) {

          controllers.delete(repositoryId)

        }

      }

    },
    []
  )


  // ---------------------------------------------
  // Load repositories on application startup
  // ---------------------------------------------

  useEffect(() => {

    const controllers =
      statusControllersRef.current

    refreshRepositories()

    return () => {

      listControllerRef.current?.abort()

      for (
        const controller of
        controllers.values()
      ) {
        controller.abort()
      }

      controllers.clear()

    }

  }, [refreshRepositories])


  // ---------------------------------------------
  // Derived repository state
  // ---------------------------------------------

  const activeRepository = useMemo(
    () => {

      return repositories.find(
        (repository) =>
          repository.repository_id ===
          activeRepositoryId
      ) || null

    },
    [repositories, activeRepositoryId]
  )


  const indexedRepositories = useMemo(
    () => {

      return repositories.filter(
        (repository) =>
          repository.is_indexed === true
      )

    },
    [repositories]
  )


  const repositoryStats = useMemo(
    () => ({

      total: repositories.length,

      indexed: indexedRepositories.length,

      pending: repositories.filter(
        (repository) =>
          !repository.is_indexed &&
          repository.status !== 'error'
      ).length,

      errors: repositories.filter(
        (repository) =>
          repository.status === 'error'
      ).length,

    }),
    [repositories, indexedRepositories]
  )


  const isRepositoryReady =
    activeRepository?.ready_for_rag === true


  // ---------------------------------------------
  // Shared context value
  // ---------------------------------------------

  const value = useMemo(
    () => ({

      repositories,

      activeRepositoryId,

      activeRepository,

      indexedRepositories,

      repositoryStats,

      isRepositoryReady,

      loading,

      initialized,

      error,

      warnings,

      selectRepository,

      clearActiveRepository,

      refreshRepositories,

      refreshRepositoryStatus,

    }),
    [
      repositories,
      activeRepositoryId,
      activeRepository,
      indexedRepositories,
      repositoryStats,
      isRepositoryReady,
      loading,
      initialized,
      error,
      warnings,
      selectRepository,
      clearActiveRepository,
      refreshRepositories,
      refreshRepositoryStatus,
    ]
  )


  return (

    <RepositoryContext.Provider value={value}>

      {children}

    </RepositoryContext.Provider>

  )
}
