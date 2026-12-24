import { useState } from 'react'
import { useNavigate } from 'react-router-dom'

import {
  GraduationCap,
  FolderGit2,
  LoaderCircle,
  ArrowRight,
  ArrowLeft,
  Check,
  Sparkles,
  Layers,
  Network,
  Files,
  Route,
  BookOpen,
  FileText,
  RefreshCw,
} from 'lucide-react'

import useRepository from '../hooks/useRepository'
import useOnboarding from '../hooks/useOnboarding'

import DeveloperProfileForm from '../components/onboarding/DeveloperProfileForm'
import TechnologyStack from '../components/onboarding/TechnologyStack'
import ArchitectureOverview from '../components/onboarding/ArchitectureOverview'
import ImportantFiles from '../components/onboarding/ImportantFiles'
import SkillGapAnalysis from '../components/onboarding/SkillGapAnalysis'
import OnboardingResults from '../components/onboarding/OnboardingResults'

import {
  openRepositoryChat,
} from '../utils/repositoryNavigation'

import {
  Card,
  Button,
  Badge,
  Alert,
  EmptyState,
  Skeleton,
} from '../components/ui'


const STEPS = [
  {
    number: 1,
    title: 'Understand',
    description: 'Explore your project',
  },
  {
    number: 2,
    title: 'Personalize',
    description: 'Set your preferences',
  },
  {
    number: 3,
    title: 'Learn',
    description: 'Follow your roadmap',
  },
]


const ASSESSMENT_FEATURES = [
  {
    icon: Layers,
    title: 'Technologies',
    description: 'Discover languages and frameworks.',
  },
  {
    icon: Network,
    title: 'Project structure',
    description: 'Understand how the project works.',
  },
  {
    icon: Files,
    title: 'Important files',
    description: 'Find the files worth reading first.',
  },
  {
    icon: Route,
    title: 'Learning order',
    description: 'Know where to begin.',
  },
]


function StepIndicator({
  step,
  busy,
  assessmentAvailable,
  hasResults,
  onChange,
}) {

  return (

    <div className="grid grid-cols-3 gap-2 sm:gap-4">

      {STEPS.map(item => {

        const active = step === item.number

        const completed =
          item.number === 1
            ? assessmentAvailable
            : item.number === 2
              ? hasResults
              : false

        const accessible =
          item.number === 1 ||
          (item.number === 2 && assessmentAvailable) ||
          (item.number === 3 && hasResults)

        return (

          <button
            key={item.number}
            type="button"
            disabled={busy || !accessible}
            onClick={() => onChange(item.number)}
            aria-current={active ? 'step' : undefined}
            className={`flex items-center gap-3 rounded-xl border p-3 text-left transition-all sm:p-4 ${
              active
                ? 'border-brand bg-brand/10'
                : 'border-divider bg-elevated/30'
            } ${
              !accessible
                ? 'cursor-not-allowed opacity-50'
                : ''
            }`}
          >

            <div className={`flex h-9 w-9 shrink-0 items-center justify-center rounded-full text-sm font-semibold ${
              active
                ? 'bg-brand text-white'
                : completed
                  ? 'bg-success/10 text-success'
                  : 'bg-elevated text-muted-text'
            }`}>

              {completed && !active
                ? <Check size={17} />
                : item.number}

            </div>

            <div className="min-w-0">

              <p className={`text-xs font-semibold sm:text-sm ${
                active
                  ? 'text-lavender'
                  : 'text-primary-text'
              }`}>

                {item.title}

              </p>

              <p className="mt-1 hidden text-xs text-muted-text md:block">

                {item.description}

              </p>

            </div>

          </button>

        )

      })}

    </div>

  )

}


function OnboardingContent() {

  const navigate = useNavigate()

  const onboarding = useOnboarding()

  const [step, setStep] = useState(1)

  const {

    repository,
    repositoryId,
    isRepositoryReady,

    developerProfile,
    profileErrors,

    technologyProfile,
    architectureProfile,
    importantFileProfile,
    learningOrder,

    skillGapProfile,
    learningPath,
    report,

    assessmentAvailable,
    loadingProfiles,

    busy,
    currentStage,
    operation,
    status,
    warnings,
    error,

    updateDeveloperProfile,
    resetDeveloperProfile,
    loadProfiles,
    generateRepositoryAssessment,
    analyzeSkillGaps,
    generateLearningPath,
    generateReport,
    cancelOperation,
    clearError,

  } = onboarding


  const hasResults = Boolean(learningPath || report)


  const visibleStep =
    step === 3 && !hasResults
      ? 2
      : step === 2 && !assessmentAvailable
        ? 1
        : step


  async function handleAssessment() {

    if (busy) return

    const result = await generateRepositoryAssessment()

    if (
      result?.technologyProfile &&
      result?.architectureProfile &&
      result?.importantFileProfile &&
      result?.learningOrder
    ) {

      setStep(2)

    }

  }


  async function handleGeneratePath(options = {}) {

    if (busy) return

    const result = await generateLearningPath(options)

    if (result?.learningPath) {

      setStep(3)

    }

  }


  async function handleGenerateReport(options = {}) {

    if (busy) return

    const result = await generateReport(options)

    if (result?.report) {

      setStep(3)

    }

  }


  function handleExplainFile(filePath) {

    if (
      !isRepositoryReady ||
      busy ||
      typeof filePath !== 'string' ||
      !filePath.trim()
    ) return

    const question = [

      `Explain the file "${filePath.slice(0, 1000)}".`,

      'Explain its purpose and important code',

      'in simple words for a new developer.',

      'Include relevant source evidence.',

    ].join(' ')

    openRepositoryChat(
      navigate,
      repositoryId,
      question.slice(0, 2000)
    )

  }


  const explainFile =
    isRepositoryReady && !busy
      ? handleExplainFile
      : undefined


  if (!repository) {

    return (

      <div className="flex min-h-[60vh] items-center justify-center p-6">

        <EmptyState
          icon={GraduationCap}
          title="Choose a project to learn"
          description="Import or select a project to create your personalized learning guide."
          actionLabel="My Projects"
          onAction={() => navigate('/repositories')}
        />

      </div>

    )

  }


  return (

    <div className="ambient-background min-h-full">

      <div className="mx-auto max-w-5xl space-y-6 p-4 pb-10 sm:p-6 lg:p-8">


        {/* Page header */}

        <header>

          <div className="mb-3 flex items-center gap-2 text-lavender">

            <GraduationCap size={20} />

            <span className="text-sm font-medium">
              Your learning assistant
            </span>

          </div>

          <h1 className="text-2xl font-semibold tracking-tight sm:text-3xl">

            Learn This Project

          </h1>

          <p className="mt-2 max-w-2xl text-sm leading-relaxed text-secondary-text">

            Understand unfamiliar code, discover what matters
            and learn at your own pace.

          </p>

        </header>


        {/* Selected project */}

        <Card className="flex flex-wrap items-center justify-between gap-4">

          <div className="flex min-w-0 items-center gap-3">

            <div className="rounded-xl bg-brand/10 p-3 text-lavender">

              <FolderGit2 size={22} />

            </div>

            <div className="min-w-0">

              <p className="text-xs text-muted-text">
                Selected project
              </p>

              <p className="mt-1 break-all font-medium text-primary-text">

                {repository.repository_name || repositoryId}

              </p>

            </div>

          </div>

          <Badge variant={isRepositoryReady ? 'success' : 'warning'}>

            {isRepositoryReady
              ? 'Ready to explore'
              : 'Needs preparation'}

          </Badge>

        </Card>


        {!isRepositoryReady && (

          <Alert
            variant="info"
            title="Your project is not fully prepared"
          >

            You can still explore its structure.
            Prepare the project to enable AI file explanations.

            <Button
              variant="ghost"
              size="sm"
              disabled={busy}
              onClick={() => navigate('/repositories')}
            >

              Prepare project

              <ArrowRight size={15} />

            </Button>

          </Alert>

        )}


        {/* Step navigation */}

        <StepIndicator
          step={visibleStep}
          busy={busy}
          assessmentAvailable={assessmentAvailable}
          hasResults={hasResults}
          onChange={setStep}
        />


        {/* Operation progress */}

        {busy && (

          <Card className="border-brand/30">

            <div className="flex flex-wrap items-center justify-between gap-4">

              <div className="flex items-center gap-4">

                <LoaderCircle
                  size={26}
                  className="shrink-0 animate-spin text-lavender"
                />

                <div>

                  <p className="font-medium text-primary-text">

                    {currentStage ||
                      'Loading your project information...'}

                  </p>

                  <p className="mt-1 text-xs text-muted-text">

                    {operation === 'ai-report'
                      ? 'Preparing your detailed learning guide.'
                      : 'Please wait while we prepare your results.'}

                  </p>

                </div>

              </div>

              <Button
                variant="outline"
                size="sm"
                onClick={cancelOperation}
              >

                Cancel

              </Button>

            </div>

          </Card>

        )}


        {/* Errors */}

        {error && (

          <Alert
            variant="danger"
            title="Something went wrong"
          >

            <p>{error}</p>

            <Button
              variant="ghost"
              size="sm"
              onClick={clearError}
            >

              Dismiss

            </Button>

          </Alert>

        )}


        {status === 'cancelled' && (

          <Alert
            variant="info"
            title="Request cancelled"
          >

            Server processing may continue.
            Reload saved analysis before trying again.

          </Alert>

        )}


        {/* STEP 1 — UNDERSTAND */}

        {visibleStep === 1 && (

          <div className="space-y-5">

            <Card className="p-5 sm:p-8">

              <div className="mb-6">

                <div className="mb-4 inline-flex rounded-2xl bg-brand/10 p-4 text-lavender">

                  <BookOpen size={28} />

                </div>

                <h2 className="text-xl font-semibold">

                  Understand your project

                </h2>

                <p className="mt-2 text-sm leading-relaxed text-secondary-text">

                  You don't need to read every file.
                  We'll analyze the project and help you
                  understand the important parts.

                </p>

              </div>


              <div className="grid gap-3 sm:grid-cols-2">

                {ASSESSMENT_FEATURES.map(feature => {

                  const Icon = feature.icon

                  return (

                    <div
                      key={feature.title}
                      className="rounded-xl border border-divider bg-elevated/30 p-4"
                    >

                      <Icon
                        size={23}
                        className="mb-3 text-lavender"
                      />

                      <p className="text-sm font-medium">

                        {feature.title}

                      </p>

                      <p className="mt-2 text-xs leading-relaxed text-muted-text">

                        {feature.description}

                      </p>

                    </div>

                  )

                })}

              </div>


              <div className="mt-6 flex flex-wrap items-center gap-3">

                {assessmentAvailable ? (

                  <>

                    <Button
                      disabled={busy}
                      onClick={() => setStep(2)}
                    >

                      Continue to personalization

                      <ArrowRight size={17} />

                    </Button>

                    <Button
                      variant="outline"
                      disabled={busy}
                      onClick={handleAssessment}
                    >

                      Analyze again

                    </Button>

                  </>

                ) : (

                  <Button
                    disabled={busy}
                    loading={operation === 'repository-assessment'}
                    onClick={handleAssessment}
                  >

                    <Sparkles size={18} />

                    Analyze My Project

                  </Button>

                )}

                <Button
                  variant="ghost"
                  size="sm"
                  disabled={busy}
                  onClick={() => void loadProfiles()}
                >

                  <RefreshCw size={15} />

                  Reload saved analysis

                </Button>

              </div>

              {assessmentAvailable && (

                <p className="mt-4 flex items-center gap-2 text-sm text-success">

                  <Check size={17} />

                  Your project analysis is complete.

                </p>

              )}

            </Card>


            {/* Optional project details */}

            {(technologyProfile ||
              architectureProfile ||
              importantFileProfile) && (

              <Card>

                <details>

                  <summary className="cursor-pointer text-sm font-semibold">

                    View project analysis details

                  </summary>

                  <div className="mt-5 space-y-5">

                    {technologyProfile && (

                      <TechnologyStack
                        profile={technologyProfile}
                      />

                    )}

                    {architectureProfile && (

                      <ArchitectureOverview
                        profile={architectureProfile}
                        onExploreGraph={() => navigate('/dependencies')}
                        onExplainFile={explainFile}
                      />

                    )}

                    {importantFileProfile && (

                      <ImportantFiles
                        profile={importantFileProfile}
                        onExplainFile={explainFile}
                      />

                    )}

                  </div>

                </details>

              </Card>

            )}

          </div>

        )}


        {/* STEP 2 — PERSONALIZE */}

        {visibleStep === 2 && (

          <div className="space-y-5">

            <Card>

              <div className="flex items-start gap-4">

                <div className="rounded-xl bg-brand/10 p-3 text-lavender">

                  <GraduationCap size={25} />

                </div>

                <div>

                  <h2 className="text-xl font-semibold">

                    Make learning personal

                  </h2>

                  <p className="mt-2 text-sm leading-relaxed text-secondary-text">

                    Tell us what you already know and how much
                    time you have. We'll create a learning
                    plan that matches your needs.

                  </p>

                </div>

              </div>

            </Card>


            <DeveloperProfileForm
              profile={developerProfile}
              errors={profileErrors}
              busy={busy}
              onChange={updateDeveloperProfile}
              onReset={resetDeveloperProfile}
              onAnalyzeSkills={analyzeSkillGaps}
              onGeneratePath={handleGeneratePath}
              onGenerateReport={handleGenerateReport}
            />


            {skillGapProfile && (

              <Card>

                <details>

                  <summary className="cursor-pointer text-sm font-semibold">

                    View recommended skills to learn

                  </summary>

                  <div className="mt-5">

                    <SkillGapAnalysis
                      profile={skillGapProfile}
                    />

                  </div>

                </details>

              </Card>

            )}


            <div className="flex flex-wrap justify-between gap-3">

              <Button
                variant="outline"
                disabled={busy}
                onClick={() => setStep(1)}
              >

                <ArrowLeft size={16} />

                Back

              </Button>

              {hasResults && (

                <Button
                  disabled={busy}
                  onClick={() => setStep(3)}
                >

                  View learning plan

                  <ArrowRight size={16} />

                </Button>

              )}

            </div>

          </div>

        )}


        {/* STEP 3 — LEARN */}

        {visibleStep === 3 && (

          <div className="space-y-5">

            <Card className="border-success/20">

              <div className="flex flex-wrap items-start justify-between gap-4">

                <div className="flex items-start gap-4">

                  <div className="rounded-xl bg-success/10 p-3 text-success">

                    <Check size={26} />

                  </div>

                  <div>

                    <h2 className="text-xl font-semibold">

                      Your learning guide is ready!

                    </h2>

                    <p className="mt-2 text-sm text-secondary-text">

                      Follow your personalized roadmap
                      and explore the project step by step.

                    </p>

                  </div>

                </div>

                <Button
                  variant="outline"
                  size="sm"
                  disabled={busy}
                  onClick={() => setStep(2)}
                >

                  Edit preferences

                </Button>

              </div>

            </Card>


            <OnboardingResults
              key={[
                repositoryId,
                learningPath?.generated_at || '',
                report?.generated_at || '',
              ].join(':')}
              repositoryId={repositoryId}
              learningPath={learningPath}
              report={report}
              onExplainFile={explainFile}
            />


       

            <Button
              variant="outline"
              disabled={busy}
              onClick={() => setStep(2)}
            >

              <ArrowLeft size={16} />

              Back to preferences

            </Button>

          </div>

        )}


        {/* Optional technical warnings */}

        {!loadingProfiles && warnings.length > 0 && (

          <Card>

            <details>

              <summary className="cursor-pointer text-xs text-muted-text">

                Additional analysis information ({warnings.length})

              </summary>

              <ul className="mt-4 list-disc space-y-2 pl-5 text-xs leading-relaxed text-secondary-text">

                {warnings.map((warning, index) => (

                  <li key={index}>

                    {warning}

                  </li>

                ))}

              </ul>

            </details>

          </Card>

        )}


        <p className="text-center text-xs text-muted-text">

          Your original project files remain unchanged.

        </p>

      </div>

    </div>

  )

}


export default function OnboardingPage() {

  const {
    activeRepositoryId,
    initialized,
    loading,
  } = useRepository()


  if (!initialized && loading) {

    return (

      <div className="mx-auto max-w-5xl space-y-5 p-6">

        <Skeleton className="h-24 w-full" />

        <Skeleton className="h-20 w-full" />

        <Skeleton className="h-80 w-full" />

      </div>

    )

  }


  return (

    <OnboardingContent
      key={activeRepositoryId || 'no-repository'}
    />

  )

}