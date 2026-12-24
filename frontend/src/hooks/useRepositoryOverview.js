import {
  useState,
  useEffect,
  useCallback,
  useMemo,
  useRef,
} from 'react'

import useRepository from './useRepository'

import {
  getRepositoryFiles,
} from '../api/repositoryApi'

import {
  calculateRepositoryAnalytics,
} from '../utils/repositoryAnalytics'

import {
  getErrorMessage,
  isRequestCancelled,
} from '../utils/apiError'


const EMPTY_FILES = []


export default function useRepositoryOverview() {

  const {
    activeRepository,
    activeRepositoryId,
    refreshRepositoryStatus,
  } = useRepository()


  const [result, setResult] = useState({

    repositoryId: null,
    files: [],
    loading: false,
    error: null,

  })


  const controllerRef = useRef(null)


  const loadFiles = useCallback(async () => {

    controllerRef.current?.abort()
    controllerRef.current = null


    if (!activeRepositoryId) {

      setResult({

        repositoryId: null,
        files: [],
        loading: false,
        error: null,

      })

      return null

    }


    const controller = new AbortController()

    controllerRef.current = controller


    setResult((previous) => ({

      repositoryId: activeRepositoryId,

      files:
        previous.repositoryId === activeRepositoryId
          ? previous.files
          : [],

      loading: true,
      error: null,

    }))


    try {

      const data = await getRepositoryFiles(

        activeRepositoryId,

        { signal: controller.signal }

      )


      if (
        controller.signal.aborted ||
        controllerRef.current !== controller
      ) {

        return null

      }


      if (!Array.isArray(data?.files)) {

        throw new Error(
          'Invalid project files response.'
        )

      }


      setResult({

        repositoryId: activeRepositoryId,
        files: data.files,
        loading: false,
        error: null,

      })


      return data


    } catch (error) {

      if (
        controller.signal.aborted ||
        isRequestCancelled(error) ||
        controllerRef.current !== controller
      ) {

        return null

      }


      const message = getErrorMessage(error)


      setResult((previous) => ({

        ...previous,

        loading: false,
        error: message,

      }))


      return {

        error: message,

      }


    } finally {

      if (controllerRef.current === controller) {

        controllerRef.current = null

      }

    }

  }, [activeRepositoryId])


  useEffect(() => {

    void loadFiles()


    return () => {

      controllerRef.current?.abort()
      controllerRef.current = null

    }

  }, [loadFiles])


  const refreshOverview = useCallback(async () => {

    if (!activeRepositoryId) {

      return null

    }


    try {

      await refreshRepositoryStatus(
        activeRepositoryId
      )

    } catch (error) {

      if (isRequestCancelled(error)) {

        return null

      }


      return {

        error: getErrorMessage(error),

      }

    }


    return loadFiles()

  }, [

    activeRepositoryId,
    refreshRepositoryStatus,
    loadFiles,

  ])


  const isCurrentRepository =

    result.repositoryId === activeRepositoryId


  const files = isCurrentRepository

    ? result.files

    : EMPTY_FILES


  const analytics = useMemo(() => {

    if (!activeRepository) {

      return null

    }


    return calculateRepositoryAnalytics(

      activeRepository,

      files

    )

  }, [activeRepository, files])


  return {

    repository: activeRepository,

    files,

    analytics,

    loading:

      Boolean(activeRepositoryId) &&

      (!isCurrentRepository || result.loading),

    error:

      isCurrentRepository
        ? result.error
        : null,

    refreshOverview,

    reloadFiles: loadFiles,

  }

}