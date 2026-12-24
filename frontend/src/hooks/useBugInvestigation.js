import {
  useState,
  useEffect,
  useRef,
  useCallback,
} from 'react'

import { toast } from 'sonner'

import useRepository from './useRepository'

import {
  investigateRepositoryBug,
  MAX_ERROR_LENGTH,
} from '../api/bugApi'

import {
  getErrorMessage,
  isRequestCancelled,
} from '../utils/apiError'


// ----------------------------------------
// Initial investigation state
// ----------------------------------------

const INITIAL_STATE = {

  repositoryId: null,

  status: 'idle',

  result: null,

  error: null,

  errorText: '',

  startedAt: null,

  completedAt: null,

}


// ----------------------------------------
// Bug investigation hook
// ----------------------------------------

export default function useBugInvestigation() {

  const {

    activeRepository,

    activeRepositoryId,

    isRepositoryReady,

  } = useRepository()


  const [
    investigation,
    setInvestigation,
  ] = useState(INITIAL_STATE)


  const requestRef = useRef(null)


  // ----------------------------------------
  // Reset when repository changes
  // ----------------------------------------

  useEffect(() => {

    setInvestigation({

      ...INITIAL_STATE,

      repositoryId: activeRepositoryId,

    })

    return () => {

      if (requestRef.current) {

        requestRef.current.controller.abort()

        requestRef.current = null

      }

    }

  }, [activeRepositoryId])


  // ----------------------------------------
  // Run bug investigation
  // ----------------------------------------

  const runInvestigation = useCallback(

    async errorText => {

      if (!activeRepositoryId) {

        toast.error(
          'Select a repository first.'
        )

        return null

      }


      if (!isRepositoryReady) {

        toast.error(
          'Index the repository before investigating bugs.'
        )

        return null

      }


      if (typeof errorText !== 'string') {

        toast.error(
          'Enter a valid error message.'
        )

        return null

      }


      const normalizedError =
        errorText.trim()


      if (!normalizedError) {

        toast.error(
          'Enter an error message or stack trace.'
        )

        return null

      }


      if (
        normalizedError.length >
        MAX_ERROR_LENGTH
      ) {

        toast.error(
          `Error text cannot exceed ${MAX_ERROR_LENGTH} characters.`
        )

        return null

      }


      // Prevent duplicate requests.

      if (requestRef.current) {

        return null

      }


      const controller =
        new AbortController()


      const request = {

        controller,

        repositoryId: activeRepositoryId,

      }


      requestRef.current = request


      const startedAt = Date.now()


      setInvestigation({

        repositoryId: activeRepositoryId,

        status: 'investigating',

        result: null,

        error: null,

        errorText: normalizedError,

        startedAt,

        completedAt: null,

      })


      try {

        const result =
          await investigateRepositoryBug(

            activeRepositoryId,

            normalizedError,

            {
              signal: controller.signal,
            }

          )


        // Ignore cancelled or outdated responses.

        if (

          controller.signal.aborted ||

          requestRef.current !== request

        ) {

          return null

        }


        setInvestigation({

          repositoryId: activeRepositoryId,

          status: 'completed',

          result,

          error: null,

          errorText: normalizedError,

          startedAt,

          completedAt: Date.now(),

        })


        if (result.ai_report.trim()) {

          toast.success(
            'Bug investigation completed.'
          )

        } else {

          toast.warning(
            'Investigation completed without an AI report.'
          )

        }


        return result

      } catch (error) {

        if (

          controller.signal.aborted ||

          requestRef.current !== request

        ) {

          return null

        }


        if (isRequestCancelled(error)) {

          setInvestigation({

            repositoryId: activeRepositoryId,

            status: 'cancelled',

            result: null,

            error: null,

            errorText: normalizedError,

            startedAt,

            completedAt: Date.now(),

          })

          return null

        }


        const message =
          getErrorMessage(error)


        setInvestigation({

          repositoryId: activeRepositoryId,

          status: 'failed',

          result: null,

          error: message,

          errorText: normalizedError,

          startedAt,

          completedAt: Date.now(),

        })


        toast.error(message)


        return null

      } finally {

        if (
          requestRef.current === request
        ) {

          requestRef.current = null

        }

      }

    },

    [
      activeRepositoryId,
      isRepositoryReady,
    ]

  )


  // ----------------------------------------
  // Cancel investigation
  // ----------------------------------------

  const cancelInvestigation =
    useCallback(() => {

      const request =
        requestRef.current

      if (!request) return


      requestRef.current = null

      request.controller.abort()


      setInvestigation(previous => ({

        ...previous,

        status: 'cancelled',

        result: null,

        error: null,

        completedAt: Date.now(),

      }))


      toast.info(
        'Investigation request cancelled.'
      )

    }, [])


  // ----------------------------------------
  // Reset investigation
  // ----------------------------------------

  const resetInvestigation =
    useCallback(() => {

      if (requestRef.current) {

        requestRef.current.controller.abort()

        requestRef.current = null

      }


      setInvestigation({

        ...INITIAL_STATE,

        repositoryId: activeRepositoryId,

      })

    }, [activeRepositoryId])


  // ----------------------------------------
  // Repository-scoped investigation state
  // ----------------------------------------

  const currentInvestigation =

    investigation.repositoryId ===
    activeRepositoryId

      ? investigation

      : INITIAL_STATE


  // ----------------------------------------
  // Retry previous investigation
  // ----------------------------------------

  const retryInvestigation =
    useCallback(() => {

      if (
        !currentInvestigation.errorText
      ) {

        return Promise.resolve(null)

      }

      return runInvestigation(
        currentInvestigation.errorText
      )

    }, [

      currentInvestigation.errorText,

      runInvestigation,

    ])


  // ----------------------------------------
  // Derived investigation information
  // ----------------------------------------

  const status =
    currentInvestigation.status


  const durationMs =

    currentInvestigation.startedAt != null &&

    currentInvestigation.completedAt != null

      ? Math.max(

          0,

          currentInvestigation.completedAt -
          currentInvestigation.startedAt

        )

      : null


  // ----------------------------------------
  // Public hook interface
  // ----------------------------------------

  return {

    repository: activeRepository,

    repositoryId: activeRepositoryId,

    isRepositoryReady,

    investigation: currentInvestigation,

    result: currentInvestigation.result,

    error: currentInvestigation.error,

    errorText: currentInvestigation.errorText,

    status,

    durationMs,

    isIdle:
      status === 'idle',

    isInvestigating:
      status === 'investigating',

    isCompleted:
      status === 'completed',

    isFailed:
      status === 'failed',

    isCancelled:
      status === 'cancelled',

    runInvestigation,

    cancelInvestigation,

    retryInvestigation,

    resetInvestigation,

  }

}
