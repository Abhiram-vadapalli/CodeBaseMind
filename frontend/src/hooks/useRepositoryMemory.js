import {

  useState,

  useEffect,

  useRef,

  useCallback,

} from 'react'

import { toast } from 'sonner'

import useRepository from './useRepository'

import {

  importGitHistory,

  syncRepositoryMemory,

  getRepositoryHistory,

  getRepositoryHistoryAnalytics,

  getRepositoryDecisions,

  createDevelopmentDecision,

  searchDevelopmentDecisions,

  updateDevelopmentDecisionStatus,

  generateHistoryReport,

} from '../api/memoryApi'

import {

  getErrorMessage,

  isRequestCancelled,

} from '../utils/apiError'

import {

  getAllowedDecisionStatuses,

} from '../utils/memoryUtils'


const INITIAL_STATE = {

  repositoryId: null,

  status: 'idle',

  history: null,

  analytics: null,

  decisions: [],

  report: null,

  error: null,

  warnings: [],

  operation: null,

  decisionQuery: '',

  decisionStatusFilter: null,

  decisionResultsLimited: false,

}


export default function useRepositoryMemory() {

  const {

    activeRepository,

    activeRepositoryId,

  } = useRepository()


  const [state, setState] =
    useState(INITIAL_STATE)

  const [historyLimit, setHistoryLimit] =
    useState(100)

  const requestRef = useRef(null)


  // ----------------------------------------
  // Repository-scoped state
  // ----------------------------------------

  const currentState =

    state.repositoryId === activeRepositoryId

      ? state

      : INITIAL_STATE


  const isGithubRepository =

    activeRepository?.source === 'github' ||

    Boolean(activeRepository?.github_url)


  // ----------------------------------------
  // Load memory data
  // ----------------------------------------

  const fetchMemoryData = useCallback(

    async signal => {

      const results = await Promise.allSettled([

        getRepositoryHistory(

          activeRepositoryId,

          {

            limit: historyLimit,

            signal,

          }

        ),

        getRepositoryHistoryAnalytics(

          activeRepositoryId,

          {

            limit: historyLimit,

            signal,

          }

        ),

        getRepositoryDecisions(

          activeRepositoryId,

          {

            limit: 500,

            signal,

          }

        ),

      ])


      const [

        historyResult,

        analyticsResult,

        decisionsResult,

      ] = results


      const failures = results.filter(

        result => result.status === 'rejected'

      )


      const memoryMissing =

        failures.length === results.length &&

        failures.every(
          result => result.reason?.status === 404
        )


      if (memoryMissing) {

        return {

          status: 'missing',

          history: null,

          analytics: null,

          decisions: [],

          warnings: [],

          error: null,

          decisionQuery: '',

          decisionStatusFilter: null,

          decisionResultsLimited: false,

        }

      }


      if (failures.length === results.length) {

        throw failures[0].reason

      }


      const warnings = []


      if (historyResult.status === 'rejected') {

        warnings.push(

          `Git history: ${getErrorMessage(historyResult.reason)}`

        )

      }


      if (analyticsResult.status === 'rejected') {

        warnings.push(

          `History analytics: ${getErrorMessage(analyticsResult.reason)}`

        )

      }


      if (decisionsResult.status === 'rejected') {

        warnings.push(

          `Development decisions: ${getErrorMessage(decisionsResult.reason)}`

        )

      }


      const decisions =

        decisionsResult.status === 'fulfilled'

          ? decisionsResult.value.decisions

          : []


      return {

        status: failures.length
          ? 'partial'
          : 'ready',

        history:

          historyResult.status === 'fulfilled'

            ? historyResult.value

            : null,

        analytics:

          analyticsResult.status === 'fulfilled'

            ? analyticsResult.value

            : null,

        decisions,

        warnings,

        error: null,

        decisionQuery: '',

        decisionStatusFilter: null,

        decisionResultsLimited:
          decisions.length >= 500,

      }

    },

    [

      activeRepositoryId,

      historyLimit,

    ]

  )


  // ----------------------------------------
  // Execute a repository memory operation
  // ----------------------------------------

  const runOperation = useCallback(

    async (

      operation,

      task,

      {

        successMessage = null,

        isLoading = false,

      } = {}

    ) => {

      if (

        !activeRepositoryId ||

        requestRef.current

      ) {

        return null

      }


      const controller = new AbortController()

      const request = {

        controller,

        repositoryId: activeRepositoryId,

      }

      requestRef.current = request


      const isCurrent = () =>

        requestRef.current === request &&

        !controller.signal.aborted


      setState(previous => {

        const base =

          previous.repositoryId === activeRepositoryId

            ? previous

            : INITIAL_STATE

        return {

          ...base,

          repositoryId: activeRepositoryId,

          operation,

          error: null,

          status: isLoading
            ? 'loading'
            : base.status,

        }

      })


      try {

        const patch = await task(
          controller.signal,
          isCurrent
        )


        if (!isCurrent()) {

          return null

        }


        setState(previous => ({

          ...previous,

          ...patch,

          repositoryId: activeRepositoryId,

          operation: null,

        }))


        if (successMessage) {

          toast.success(successMessage)

        }


        return patch

      } catch (error) {

        if (

          !isCurrent() ||

          isRequestCancelled(error)

        ) {

          return null

        }


        const message = getErrorMessage(error)


        setState(previous => ({

          ...previous,

          operation: null,

          status: isLoading
            ? 'error'
            : previous.status,

          error: message,

        }))


        toast.error(message)

        return null

      } finally {

        if (requestRef.current === request) {

          requestRef.current = null

        }

      }

    },

    [activeRepositoryId]

  )


  // ----------------------------------------
  // Refresh memory
  // ----------------------------------------

  const loadMemory = useCallback(

    () => runOperation(

      'loading',

  async signal => ({

  ...(await fetchMemoryData(signal)),

  report: null,

}),

      { isLoading: true }

    ),

    [

      runOperation,

      fetchMemoryData,

    ]

  )


  // ----------------------------------------
  // Load memory when repository changes
  // ----------------------------------------

  useEffect(() => {

    if (requestRef.current) {

      requestRef.current.controller.abort()

      requestRef.current = null

    }


    setState({

      ...INITIAL_STATE,

      repositoryId: activeRepositoryId,

    })


    if (activeRepositoryId) {

      void loadMemory()

    }


    return () => {

      if (requestRef.current) {

        requestRef.current.controller.abort()

        requestRef.current = null

      }

    }

  }, [

    activeRepositoryId,

    loadMemory,

  ])


  // ----------------------------------------
  // Initialize Git history and database memory
  // ----------------------------------------

  const initializeMemory = useCallback(

    () => {

      if (!isGithubRepository) {

        toast.error(
          'Git history import requires a GitHub repository.'
        )

        return Promise.resolve(null)

      }


      return runOperation(

        'initializing',

        async (signal, isCurrent) => {

          try {

            await importGitHistory(

              activeRepositoryId,

              { signal }

            )

          } catch (error) {

            // Existing clone can still be synchronized.

            if (error?.status !== 409) {

              throw error

            }

          }


          if (!isCurrent()) {

            return {}

          }


          setState(previous => ({

            ...previous,

            operation: 'synchronizing',

          }))


          await syncRepositoryMemory(

            activeRepositoryId,

            { signal }

          )


          if (!isCurrent()) {

            return {}

          }


          const data = await fetchMemoryData(signal)

          return {

            ...data,

            report: null,

          }

        }

      )

    },

    [

      activeRepositoryId,

      isGithubRepository,

      runOperation,

      fetchMemoryData,

    ]

  )


  // ----------------------------------------
  // Synchronize existing Git clone
  // ----------------------------------------

  const synchronizeMemory = useCallback(

    () => {

      if (!isGithubRepository) {

        toast.error(
          'Git synchronization requires a GitHub repository.'
        )

        return Promise.resolve(null)

      }


      return runOperation(

        'synchronizing',

        async signal => {

          await syncRepositoryMemory(

            activeRepositoryId,

            { signal }

          )

          const data = await fetchMemoryData(signal)

          return {

            ...data,

            report: null,

          }

        }

      )

    },

    [

      activeRepositoryId,

      isGithubRepository,

      runOperation,

      fetchMemoryData,

    ]

  )


  // ----------------------------------------
  // Create development decision
  // ----------------------------------------

  const createDecision = useCallback(

    input => runOperation(

      'creating-decision',

      async signal => {

        const response =
          await createDevelopmentDecision(

            activeRepositoryId,

            input,

            { signal }

          )


        // Keep the successful mutation even if
        // refreshing the decision list fails.

        try {

          const data = await getRepositoryDecisions(

            activeRepositoryId,

            {

              limit: 500,

              signal,

            }

          )

          return {

            decisions: data.decisions,

            decisionQuery: '',

            decisionStatusFilter: null,

            decisionResultsLimited:
              data.decisions.length >= 500,

            report: null,

            createdDecision: response.decision,

          }

        } catch {
            
          return {

            decisions: [

  response.decision,

  ...(
    currentState.decisionQuery ||
    currentState.decisionStatusFilter
      ? []
      : currentState.decisions.filter(
          decision =>
            decision.decision_id !==
            response.decision.decision_id
        )
  ),

],

            decisionQuery: '',

            decisionStatusFilter: null,

            decisionResultsLimited: true,

            report: null,

            createdDecision: response.decision,

            warnings: [

              ...currentState.warnings,

              'Decision saved, but the decision list could not be refreshed.',

            ],

          }

        }

      },

      {

        successMessage:
          'Development decision recorded.',

      }

    ),

    [

      activeRepositoryId,

      runOperation,

      currentState.decisions,
      currentState.decisionQuery,
      currentState.decisionStatusFilter,
      currentState.warnings,

    ]

  )


  // ----------------------------------------
  // Update development decision status
  // ----------------------------------------

  const updateDecisionStatus = useCallback(

    (decision, newStatus) => {

      if (

        !decision ||

        decision.repository_id !== activeRepositoryId ||

        !getAllowedDecisionStatuses(
          decision.status
        ).includes(newStatus)

      ) {

        toast.error(
          'Invalid decision status transition.'
        )

        return Promise.resolve(null)

      }


      return runOperation(

        'updating-decision',

        async signal => {

          const response =
            await updateDevelopmentDecisionStatus(

              activeRepositoryId,

              decision.decision_id,

              newStatus,

              { signal }

            )


          const updatedDecision =
            response.decision


          const updatedDecisions =

            currentState.decisions

              .map(item =>

                item.decision_id ===
                updatedDecision.decision_id

                  ? updatedDecision

                  : item

              )

              .filter(item =>

                !currentState.decisionStatusFilter ||

                item.status ===
                  currentState.decisionStatusFilter

              )


          return {

            decisions: updatedDecisions,

            report: null,

            updatedDecision,

          }

        },

        {

          successMessage:
            'Decision status updated.',

        }

      )

    },

    [

      activeRepositoryId,

      runOperation,

      currentState.decisions,

      currentState.decisionStatusFilter,

    ]

  )


  // ----------------------------------------
  // Retrieve filtered decisions
  // ----------------------------------------

  const loadDecisions = useCallback(

    (status = null) => runOperation(

      'loading-decisions',

      async signal => {

        const response =
          await getRepositoryDecisions(

            activeRepositoryId,

            {

              status,

              limit: 500,

              signal,

            }

          )

        return {

          decisions: response.decisions,

          decisionQuery: '',

          decisionStatusFilter: status,

          decisionResultsLimited:
            response.decisions.length >= 500,

        }

      }

    ),

    [

      activeRepositoryId,

      runOperation,

    ]

  )


  // ----------------------------------------
  // Search development decisions
  // ----------------------------------------

  const searchDecisions = useCallback(

    query => {

      const normalizedQuery =
        typeof query === 'string'
          ? query.trim()
          : ''

      if (!normalizedQuery) {

        return loadDecisions()

      }


      return runOperation(

        'searching-decisions',

        async signal => {

          const response =
            await searchDevelopmentDecisions(

              activeRepositoryId,

              normalizedQuery,

              {

                limit: 100,

                signal,

              }

            )

          return {

            decisions: response.decisions,

            decisionQuery: normalizedQuery,

            decisionStatusFilter: null,

            decisionResultsLimited:
              response.decisions.length >= 100,

          }

        }

      )

    },

    [

      activeRepositoryId,

      runOperation,

      loadDecisions,

    ]

  )


  // ----------------------------------------
  // Generate AI repository history report
  // ----------------------------------------

  const generateReport = useCallback(

    () => runOperation(

      'generating-report',

async (signal, isCurrent) => {

        const report = await generateHistoryReport(

          activeRepositoryId,

          {

            limit: historyLimit,

            signal,

          }

        )

        if (!isCurrent()) {

  return {}

}

        if (report.status === 'no_evidence') {

          toast.warning(
            'Insufficient evidence for a meaningful history report.'
          )

        } else {

          toast.success(
            'Repository history report generated.'
          )

        }

        return { report }

      }

    ),

    [

      activeRepositoryId,

      historyLimit,

      runOperation,

    ]

  )


  // ----------------------------------------
  // Change history analysis scope
  // ----------------------------------------

  const changeHistoryLimit = useCallback(

    value => {

      if (requestRef.current) return

      const limit = Number(value)

      if (

        Number.isInteger(limit) &&

        limit >= 1 &&

        limit <= 1000

      ) {

        setHistoryLimit(limit)

      }

    },

    []

  )


  // ----------------------------------------
  // Cancel read-only operations
  // ----------------------------------------

  const cancelOperation = useCallback(() => {

    const request = requestRef.current

    if (!request) return


    const cancellableOperations = [

      'loading',

      'loading-decisions',

      'searching-decisions',

      'generating-report',

    ]


    if (

      !cancellableOperations.includes(
        currentState.operation
      )

    ) {

      return

    }


    requestRef.current = null

    request.controller.abort()


    setState(previous => ({

      ...previous,

      operation: null,

      status:

        previous.status === 'loading'

          ? 'idle'

          : previous.status,

    }))


    toast.info('Memory request cancelled.')

  }, [currentState.operation])


  const clearError = useCallback(() => {

    setState(previous => ({

      ...previous,

      error: null,

    }))

  }, [])


  // ----------------------------------------
  // Derived state
  // ----------------------------------------

  const operation = currentState.operation

  const busy = Boolean(operation)

  const memoryAvailable =

    currentState.status === 'ready' ||

    currentState.status === 'partial'


  const canCancel = [

    'loading',

    'loading-decisions',

    'searching-decisions',

    'generating-report',

  ].includes(operation)


  // ----------------------------------------
  // Public hook interface
  // ----------------------------------------

  return {

    repository: activeRepository,

    repositoryId: activeRepositoryId,

    isGithubRepository,

    history: currentState.history,

    analytics: currentState.analytics,

    decisions: currentState.decisions,

    report: currentState.report,

    warnings: currentState.warnings,

    error: currentState.error,

    status: currentState.status,

    operation,

    busy,

    canCancel,

    memoryAvailable,

    memoryMissing:
      currentState.status === 'missing',

    loading:
      operation === 'loading',

    initializing:
      operation === 'initializing',

    synchronizing:
      operation === 'synchronizing',

    creatingDecision:
      operation === 'creating-decision',

    updatingDecision:
      operation === 'updating-decision',

    loadingDecisions:

      operation === 'loading-decisions' ||

      operation === 'searching-decisions',

    generatingReport:
      operation === 'generating-report',

    decisionQuery:
      currentState.decisionQuery,

    decisionStatusFilter:
      currentState.decisionStatusFilter,

    decisionResultsLimited:
      currentState.decisionResultsLimited,

    historyLimit,

    changeHistoryLimit,

    loadMemory,

    initializeMemory,

    synchronizeMemory,

    createDecision,

    updateDecisionStatus,

    loadDecisions,

    searchDecisions,

    generateReport,

    cancelOperation,

    clearError,

  }

}
