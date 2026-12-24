import {

  useState,

  useEffect,

  useRef,

  useCallback,

} from 'react'

import { toast } from 'sonner'

import useRepository from './useRepository'

import {

  detectRepositoryTechnologies,

  getTechnologyProfile,

  analyzeRepositoryArchitecture,

  getArchitectureProfile,

  identifyImportantFiles,

  getImportantFileProfile,

  generateRepositoryLearningOrder,

  getRepositoryLearningOrder,

  analyzeDeveloperSkillGaps,

  generatePersonalizedLearningPath,

  generateAIOnboardingReport,

} from '../api/onboardingApi'

import {

  getErrorMessage,

  isRequestCancelled,

} from '../utils/apiError'

import {

  createDefaultDeveloperProfile,

  validateDeveloperProfile,

} from '../utils/onboardingUtils'


const INITIAL_STATE = {

  repositoryId: null,

  status: 'idle',

  operation: null,

  currentStage: null,

  technologyProfile: null,

  architectureProfile: null,

  importantFileProfile: null,

  learningOrder: null,

  skillGapProfile: null,

  learningPath: null,

  report: null,

  warnings: [],

  error: null,

  startedAt: null,

  completedAt: null,

}


export default function useOnboarding() {

  const {

    activeRepository,

    activeRepositoryId,

    isRepositoryReady,

  } = useRepository()


  const [state, setState] = useState(INITIAL_STATE)

  const [developerProfile, setDeveloperProfile] =
    useState(createDefaultDeveloperProfile)

  const [profileErrors, setProfileErrors] =
    useState({})

  const requestRef = useRef(null)


  const currentState =

    state.repositoryId === activeRepositoryId

      ? state

      : INITIAL_STATE


  // ==========================================
  // Centralized Operation Controller
  // ==========================================

  const runOperation = useCallback(

    async (operation, task) => {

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


      const updateStage = stage => {

        if (!isCurrent()) return

        setState(previous => ({

          ...previous,

          currentStage: stage,

        }))

      }


      setState(previous => ({

        ...(
          previous.repositoryId === activeRepositoryId
            ? previous
            : INITIAL_STATE
        ),

        repositoryId: activeRepositoryId,

        operation,

        status: 'loading',

        currentStage: null,

        error: null,

        startedAt: Date.now(),

        completedAt: null,

      }))


      try {

        const patch = await task({

          signal: controller.signal,

          isCurrent,

          updateStage,

        })


        if (!isCurrent()) return null


        setState(previous => ({

          ...previous,

          ...patch,

          repositoryId: activeRepositoryId,

          status: patch.status || 'ready',

          operation: null,

          currentStage: null,

          completedAt: Date.now(),

        }))


        return patch


      } catch (error) {

        if (!isCurrent()) return null

        if (isRequestCancelled(error)) {

          setState(previous => ({

            ...previous,

            operation: null,

            currentStage: null,

            status: 'cancelled',

            completedAt: Date.now(),

          }))

          return null

        }


        const message = getErrorMessage(error)


        setState(previous => ({

          ...previous,

          status: 'error',

          operation: null,

          currentStage: null,

          error: message,

          completedAt: Date.now(),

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


  // ==========================================
  // Load Existing Repository Profiles
  // ==========================================

  const fetchSavedProfiles = useCallback(

  async signal => {

    const requests = [

      {
        key: 'technologyProfile',
        label: 'Technology analysis',
        fetch: getTechnologyProfile,
      },

      {
        key: 'architectureProfile',
        label: 'Architecture analysis',
        fetch: getArchitectureProfile,
      },

      {
        key: 'importantFileProfile',
        label: 'Important files',
        fetch: getImportantFileProfile,
      },

      {
        key: 'learningOrder',
        label: 'Learning order',
        fetch: getRepositoryLearningOrder,
      },

    ]


    const results = await Promise.allSettled(

      requests.map(request =>

        request.fetch(
          activeRepositoryId,
          { signal }
        )

      )

    )


    const patch = {}

    const warnings = []

    const failures = []

    let availableProfiles = 0

    let missingProfiles = 0


    results.forEach((result, index) => {

      const { key, label } = requests[index]


      if (result.status === 'fulfilled') {

        patch[key] = result.value

        availableProfiles += 1

        if (Array.isArray(result.value?.warnings)) {

          warnings.push(...result.value.warnings)

        }

        return

      }


      const error = result.reason


      if (isRequestCancelled(error)) {

        throw error

      }


      patch[key] = null


      const status =
        error?.status ?? error?.response?.status


      if (status === 404) {

        missingProfiles += 1

        return

      }


      failures.push(error)

      warnings.push(
        `${label}: ${getErrorMessage(error)}`
      )

    })


    if (
      availableProfiles === 0 &&
      failures.length > 0
    ) {

      throw failures[0]

    }


    if (missingProfiles === requests.length) {

      patch.status = 'missing'

    } else if (
      availableProfiles === requests.length
    ) {

      patch.status = 'ready'

    } else {

      patch.status = 'partial'

    }


    patch.warnings = [...new Set(warnings)]


    return patch

  },

  [activeRepositoryId]

)
  const loadProfiles = useCallback(

    () => runOperation(

      'loading-profiles',

      async ({ signal }) => ({

        ...(await fetchSavedProfiles(signal)),

        skillGapProfile: null,

        learningPath: null,

        report: null,

      })

    ),

    [runOperation, fetchSavedProfiles]

  )


  // ==========================================
  // Repository Lifecycle
  // ==========================================

  useEffect(() => {

    if (requestRef.current) {

      requestRef.current.controller.abort()

      requestRef.current = null

    }


    setState({

      ...INITIAL_STATE,

      repositoryId: activeRepositoryId,

    })


    setDeveloperProfile(
      createDefaultDeveloperProfile()
    )

    setProfileErrors({})


    if (activeRepositoryId) {

      void loadProfiles()

    }


    return () => {

      if (requestRef.current) {

        requestRef.current.controller.abort()

        requestRef.current = null

      }

    }

  }, [activeRepositoryId, loadProfiles])


  // ==========================================
  // Developer Profile Management
  // ==========================================

  const updateDeveloperProfile = useCallback(

    (field, value) => {

      if (requestRef.current) return


      setDeveloperProfile(previous => ({

        ...previous,

        [field]: value,

      }))


      setProfileErrors(previous => ({

        ...previous,

        [field]: undefined,

      }))


      setState(previous => ({

        ...previous,

        skillGapProfile: null,

        learningPath: null,

        report: null,

        error: null,

      }))

    },

    []

  )


  const resetDeveloperProfile = useCallback(() => {

    if (requestRef.current) return

    setDeveloperProfile(
      createDefaultDeveloperProfile()
    )

    setProfileErrors({})

    setState(previous => ({

      ...previous,

      skillGapProfile: null,

      learningPath: null,

      report: null,

      error: null,

    }))

  }, [])


  const getValidatedProfile = useCallback(() => {

    const validation =
      validateDeveloperProfile(developerProfile)

    setProfileErrors(validation.errors)

    if (!validation.valid) {

      toast.error(
        'Please correct the developer profile.'
      )

      return null

    }

    return validation.payload

  }, [developerProfile])


  // ==========================================
  // Generate Repository Assessment
  // ==========================================

  const generateRepositoryAssessment = useCallback(

    () => {

      if (!activeRepositoryId) {

        return Promise.resolve(null)

      }


      return runOperation(

        'repository-assessment',

        async ({
          signal,
          isCurrent,
          updateStage,
        }) => {

          updateStage('Detecting technology stack')

          const technologyProfile =
            await detectRepositoryTechnologies(

              activeRepositoryId,

              { signal }

            )


          if (!isCurrent()) return {}


          updateStage('Analyzing repository architecture')

          const architectureProfile =
            await analyzeRepositoryArchitecture(

              activeRepositoryId,

              {
                refreshTechnology: false,
                signal,
              }

            )


          if (!isCurrent()) return {}


          updateStage('Identifying important files')

          const importantFileProfile =
            await identifyImportantFiles(

              activeRepositoryId,

              {
                refreshArchitecture: false,
                signal,
              }

            )


          if (!isCurrent()) return {}


          updateStage('Generating dependency learning order')

          const learningOrder =
            await generateRepositoryLearningOrder(

              activeRepositoryId,

              {
                refreshProfiles: false,
                maxStageMinutes: 120,
                signal,
              }

            )


          if (!isCurrent()) return {}


          const warnings = [

            technologyProfile,

            architectureProfile,

            importantFileProfile,

            learningOrder,

          ].flatMap(profile =>

            Array.isArray(profile.warnings)
              ? profile.warnings
              : []

          )


          toast.success(
            'Repository assessment completed.'
          )


          return {

            technologyProfile,

            architectureProfile,

            importantFileProfile,

            learningOrder,

            skillGapProfile: null,

            learningPath: null,

            report: null,

            warnings: [...new Set(warnings)],

          }

        }

      )

    },

    [activeRepositoryId, runOperation]

  )


  // ==========================================
  // Personalized Skill Gap Analysis
  // ==========================================

  const analyzeSkillGaps = useCallback(

    ({ refreshProfiles = false } = {}) => {

      if (requestRef.current) {

        return Promise.resolve(null)

      }

      const profile = getValidatedProfile()

      if (!profile) return Promise.resolve(null)


      return runOperation(

        'skill-gap-analysis',

        async ({
          signal,
          isCurrent,
          updateStage,
        }) => {

          updateStage('Analyzing developer skill gaps')


          const skillGapProfile =
            await analyzeDeveloperSkillGaps(

              activeRepositoryId,

              profile,

              {
                refreshProfiles,
                signal,
              }

            )


          if (!isCurrent()) return {}


          const profiles =
            await fetchSavedProfiles(signal)


          if (!isCurrent()) return {}


          toast.success(
            'Developer skill assessment completed.'
          )


          return {

            ...profiles,

            skillGapProfile,

            learningPath: null,

            report: null,

            warnings: [...new Set([

              ...profiles.warnings,

              ...(skillGapProfile.warnings || []),

            ])],

          }

        }

      )

    },

    [

      activeRepositoryId,

      getValidatedProfile,

      runOperation,

      fetchSavedProfiles,

    ]

  )


  // ==========================================
  // Personalized Learning Roadmap
  // ==========================================

  const generateLearningPath = useCallback(

    ({
      refreshProfiles = false,
      maxStageMinutes = 120,
    } = {}) => {

      if (requestRef.current) {

        return Promise.resolve(null)

      }

      const profile = getValidatedProfile()

      if (!profile) return Promise.resolve(null)


      if (
        !Number.isInteger(maxStageMinutes) ||
        maxStageMinutes < 30 ||
        maxStageMinutes > 720
      ) {

        toast.error('Invalid learning stage duration.')

        return Promise.resolve(null)

      }


      return runOperation(

        'learning-path',

        async ({
          signal,
          isCurrent,
          updateStage,
        }) => {

          updateStage('Generating personalized learning roadmap')


          const learningPath =
            await generatePersonalizedLearningPath(

              activeRepositoryId,

              profile,

              {
                refreshProfiles,
                maxStageMinutes,
                signal,
              }

            )


          if (!isCurrent()) return {}


          const profiles =
            await fetchSavedProfiles(signal)


          if (!isCurrent()) return {}


          toast.success(
            'Personalized learning roadmap generated.'
          )


          return {

            ...profiles,

            learningPath,

            skillGapProfile: null,

            report: null,

            warnings: [...new Set([

              ...profiles.warnings,

              ...(learningPath.warnings || []),

            ])],

          }

        }

      )

    },

    [

      activeRepositoryId,

      getValidatedProfile,

      runOperation,

      fetchSavedProfiles,

    ]

  )


  // ==========================================
  // AI Onboarding Report
  // ==========================================

  const generateReport = useCallback(

    ({
      refreshProfiles = false,
      memoryTopK = 3,
    } = {}) => {

      if (requestRef.current) {

        return Promise.resolve(null)

      }

      const profile = getValidatedProfile()

      if (!profile) return Promise.resolve(null)


      if (
        !Number.isInteger(memoryTopK) ||
        memoryTopK < 1 ||
        memoryTopK > 10
      ) {

        toast.error('Invalid historical evidence limit.')

        return Promise.resolve(null)

      }


      return runOperation(

        'ai-report',

        async ({
          signal,
          isCurrent,
          updateStage,
        }) => {

          updateStage(
            'Generating AI onboarding report with repository memory'
          )


          const report =
            await generateAIOnboardingReport(

              activeRepositoryId,

              profile,

              {
                refreshProfiles,
                memoryTopK,
                signal,
              }

            )


          if (!isCurrent()) return {}


          const profiles =
            await fetchSavedProfiles(signal)


          if (!isCurrent()) return {}


          if (
            report.status ===
            'onboarding_report_requires_review'
          ) {

            toast.warning(
              'Report generated but requires review.'
            )

          } else {

            toast.success(
              'AI onboarding report generated.'
            )

          }


        return {
  ...profiles,
  report,
  warnings: [...new Set([
    ...profiles.warnings,
    ...(report.warnings || []),
  ])],
}

        }

      )

    },

    [

      activeRepositoryId,

      getValidatedProfile,

      runOperation,

      fetchSavedProfiles,

    ]

  )


  // ==========================================
  // Cancel Active Request
  // ==========================================

  const cancelOperation = useCallback(() => {

    const request = requestRef.current

    if (!request) return


    requestRef.current = null

    request.controller.abort()


    setState(previous => ({

      ...previous,

      status: 'cancelled',

      operation: null,

      currentStage: null,

      completedAt: Date.now(),

    }))


    toast.info(

      'Request cancelled. Server processing may continue.'

    )

  }, [])


  const clearError = useCallback(() => {

    setState(previous => ({

      ...previous,

      error: null,

    }))

  }, [])


  // ==========================================
  // Derived State
  // ==========================================

  const operation = currentState.operation

  const busy = Boolean(operation)


  const assessmentAvailable = Boolean(

    currentState.technologyProfile &&

    currentState.architectureProfile &&

    currentState.importantFileProfile &&

    currentState.learningOrder

  )


  const durationMs =

    currentState.startedAt != null &&
    currentState.completedAt != null

      ? currentState.completedAt -
        currentState.startedAt

      : null


  // ==========================================
  // Public Hook Interface
  // ==========================================

  return {

    repository: activeRepository,

    repositoryId: activeRepositoryId,

    isRepositoryReady,

    developerProfile,

    profileErrors,

    technologyProfile:
      currentState.technologyProfile,

    architectureProfile:
      currentState.architectureProfile,

    importantFileProfile:
      currentState.importantFileProfile,

    learningOrder:
      currentState.learningOrder,

    skillGapProfile:
      currentState.skillGapProfile,

    learningPath:
      currentState.learningPath,

    report:
      currentState.report,

    status: currentState.status,

    operation,

    currentStage: currentState.currentStage,

    warnings: currentState.warnings,

    error: currentState.error,

    durationMs,

    busy,

    assessmentAvailable,

    loadingProfiles:
      operation === 'loading-profiles',

    generatingAssessment:
      operation === 'repository-assessment',

    analyzingSkills:
      operation === 'skill-gap-analysis',

    generatingLearningPath:
      operation === 'learning-path',

    generatingReport:
      operation === 'ai-report',

    updateDeveloperProfile,

    resetDeveloperProfile,

    loadProfiles,

    generateRepositoryAssessment,

    analyzeSkillGaps,

    generateLearningPath,

    generateReport,

    cancelOperation,

    clearError,

  }

}
