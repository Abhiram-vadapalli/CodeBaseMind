
import {
  useState,
  useRef,
  useEffect,
  useCallback,
} from 'react'

import { toast } from 'sonner'

import useRepository from './useRepository'

import {
  runRepositoryPipeline,
} from '../utils/repositoryPipeline'

import {
  getErrorMessage,
} from '../utils/apiError'


const INITIAL_STATE = {
  stage: 'idle',
  completedStages: [],
  status: 'idle',
}


export default function useRepositoryPipeline() {

  const {
    refreshRepositories,
    refreshRepositoryStatus,
    selectRepository,
  } = useRepository()


  const [pipeline, setPipeline] =
    useState(INITIAL_STATE)

  const [repository, setRepository] =
    useState(null)

  const [repositoryId, setRepositoryId] =
    useState(null)

  const [error, setError] =
    useState('')


  const busyRef = useRef(false)

  const mountedRef = useRef(false)


  useEffect(() => {

    mountedRef.current = true

    return () => {
      mountedRef.current = false
    }

  }, [])


  const startProcessing = useCallback(

    async (id) => {

      if (busyRef.current) {
        return null
      }

      if (!id) {
        setError('Repository ID is required.')
        return null
      }

      busyRef.current = true

      setRepositoryId(id)

      setRepository(null)

      setError('')

      setPipeline({
        stage: 'checking',
        completedStages: [],
        status: 'running',
      })


      try {

        const result =
          await runRepositoryPipeline(id, {

            onStageChange: (nextState) => {

              if (mountedRef.current) {
                setPipeline(nextState)
              }

            },

            onRepositoryUpdate: (nextRepository) => {

              if (mountedRef.current) {
                setRepository(nextRepository)
              }

            },

            synchronize: async (targetId) => {

              await refreshRepositories()

              const latestRepository =
                await refreshRepositoryStatus(
                  targetId
                )

              if (!latestRepository) {

                throw new Error(
                  'Could not refresh repository status.'
                )

              }

              // Avoid changing selection after
              // the processing UI has unmounted.

              if (mountedRef.current) {

                const selected =
                  selectRepository(targetId)

                if (!selected) {

                  throw new Error(
                    'Could not select the processed repository.'
                  )

                }

              }

              return latestRepository

            },

          })


        if (mountedRef.current) {

          setRepository(result)

          toast.success(
            'Repository is ready for AI analysis.'
          )

        }

        return result

      } catch (requestError) {

        if (mountedRef.current) {

          const message =
            getErrorMessage(requestError)

          setError(message)

          setPipeline((previous) => ({
            ...previous,
            status: 'failed',
          }))

          toast.error(message)

        }

        // Refresh actual backend state after failure.

        try {

          await refreshRepositoryStatus(id)

        } catch {
          // Preserve the original pipeline error.
        }

        return null

      } finally {

        busyRef.current = false

      }

    },

    [
      refreshRepositories,
      refreshRepositoryStatus,
      selectRepository,
    ]

  )


  const retryProcessing = useCallback(() => {

    if (!repositoryId) {
      return null
    }

    return startProcessing(repositoryId)

  }, [
    repositoryId,
    startProcessing,
  ])


  const resetPipeline = useCallback(() => {

    if (busyRef.current) {
      return
    }

    setPipeline(INITIAL_STATE)

    setRepository(null)

    setRepositoryId(null)

    setError('')

  }, [])


  return {

    pipeline,

    repository,

    repositoryId,

    error,

    isProcessing:
      pipeline.status === 'running',

    isCompleted:
      pipeline.status === 'completed',

    isFailed:
      pipeline.status === 'failed',

    startProcessing,

    retryProcessing,

    resetPipeline,

  }

}
