
import {
  useState,
  useEffect,
  useRef,
  useCallback,
} from 'react'

import { toast } from 'sonner'

import useRepository from './useRepository'

import {
  analyzeCodeImpact,
} from '../api/impactApi'

import {
  getErrorMessage,
  isRequestCancelled,
} from '../utils/apiError'


const INITIAL_STATE = {

  repositoryId: null,

  status: 'idle',

  result: null,

  error: null,

  targetNode: '',

  proposedChange: '',

}


export default function useImpactAnalysis() {

  const {
    activeRepository,
    activeRepositoryId,
  } = useRepository()


  const [analysis, setAnalysis] =
    useState(INITIAL_STATE)


  const requestRef = useRef(null)


  // Reset analysis when switching repositories.

  useEffect(() => {

    setAnalysis({
      ...INITIAL_STATE,
      repositoryId: activeRepositoryId,
    })


    return () => {

      requestRef.current?.controller.abort()

      requestRef.current = null

    }

  }, [activeRepositoryId])


  // Execute impact analysis.

  const runAnalysis = useCallback(async (
    targetNode,
    proposedChange = ''
  ) => {

    if (!activeRepositoryId) {

      toast.error('Select a repository first.')

      return null

    }


    const target = String(targetNode || '').trim()

    const change = String(proposedChange || '').trim()


    if (!target) {

      toast.error('Select a target file or function.')

      return null

    }


    if (requestRef.current) {

      toast.info('An impact analysis is already running.')

      return null

    }


    const controller = new AbortController()


    const request = {

      controller,

      repositoryId: activeRepositoryId,

    }


    requestRef.current = request


    setAnalysis({

      repositoryId: activeRepositoryId,

      status: 'analyzing',

      result: null,

      error: null,

      targetNode: target,

      proposedChange: change,

    })


    try {

      const result = await analyzeCodeImpact(

        activeRepositoryId,

        target,

        change,

        {
          signal: controller.signal,
        }

      )


      if (
        controller.signal.aborted ||
        requestRef.current !== request
      ) {

        return null

      }


      setAnalysis({

        repositoryId: activeRepositoryId,

        status: 'completed',

        result,

        error: null,

        targetNode: target,

        proposedChange: change,

      })


      toast.success('Impact analysis completed.')

      return result

    } catch (error) {

      if (
        controller.signal.aborted ||
        requestRef.current !== request ||
        isRequestCancelled(error)
      ) {

        return null

      }


      const message = getErrorMessage(error)


      setAnalysis({

        repositoryId: activeRepositoryId,

        status: 'error',

        result: null,

        error: message,

        targetNode: target,

        proposedChange: change,

      })


      toast.error(message)

      return null

    } finally {

      if (requestRef.current === request) {

        requestRef.current = null

      }

    }

  }, [activeRepositoryId])


  // Cancel the active request.

  const cancelAnalysis = useCallback(() => {

    if (!requestRef.current) return


    requestRef.current.controller.abort()

    requestRef.current = null


    setAnalysis(previous => ({

      ...previous,

      status: 'cancelled',

      result: null,

      error: null,

    }))


    toast.info('Impact analysis request cancelled.')

  }, [])


  // Clear the current analysis.

  const resetAnalysis = useCallback(() => {

    requestRef.current?.controller.abort()

    requestRef.current = null


    setAnalysis({

      ...INITIAL_STATE,

      repositoryId: activeRepositoryId,

    })

  }, [activeRepositoryId])


  // Prevent displaying results from another repository.

  const currentAnalysis =

    analysis.repositoryId === activeRepositoryId

      ? analysis

      : INITIAL_STATE


  // Retry the previous analysis.

  const retryAnalysis = useCallback(() => {

    if (!currentAnalysis.targetNode) {

      return Promise.resolve(null)

    }


    return runAnalysis(

      currentAnalysis.targetNode,

      currentAnalysis.proposedChange

    )

  }, [
    currentAnalysis.targetNode,
    currentAnalysis.proposedChange,
    runAnalysis,
  ])


  return {

    repository: activeRepository,

    repositoryId: activeRepositoryId,

    analysis: currentAnalysis,

    result: currentAnalysis.result,

    error: currentAnalysis.error,

    status: currentAnalysis.status,

    isAnalyzing:
      currentAnalysis.status === 'analyzing',

    isCompleted:
      currentAnalysis.status === 'completed',

    isFailed:
      currentAnalysis.status === 'error',

    isCancelled:
      currentAnalysis.status === 'cancelled',

    runAnalysis,

    cancelAnalysis,

    retryAnalysis,

    resetAnalysis,

  }

}
