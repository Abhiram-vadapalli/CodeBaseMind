import {
  useState,
  useEffect,
  useRef,
} from 'react'

import {
  useNavigate,
  useLocation,
} from 'react-router-dom'

import {
  BrainCircuit,
  Sparkles,
  ArrowUpRight,
  FolderGit2,
  GitBranch,
  Bug,
  History,
  GraduationCap,
  Plus,
  ArrowDown,
  BookOpen,
  Network,
  CheckCircle2,
  AlertTriangle,
  ArrowLeft,
  MessageSquare,
} from 'lucide-react'

import {
  Button,
  Modal,
  Alert,
} from '../components/ui'

import ChatComposer from '../components/chat/ChatComposer'

import ChatMessage, {
  ChatLoading,
} from '../components/chat/ChatMessage'

import useRepository from '../hooks/useRepository'

import useChat from '../hooks/useChat'

import {
  isRepositoryNavigationMatch,
  MAX_NAVIGATION_QUESTION_LENGTH,
} from '../utils/repositoryNavigation'


// ==========================================
// Beginner-friendly feature cards
// ==========================================

const features = [
  {
    title: 'Understand Project',
    description:
      'Discover what your project does and how it works.',
    icon: BookOpen,
    path: '/overview',
    color: 'text-violet-400 bg-violet-500/10',
  },
  {
    title: 'Learn This Project',
    description:
      'Get a personalized, step-by-step learning plan.',
    icon: GraduationCap,
    path: '/onboarding',
    color: 'text-blue-400 bg-blue-500/10',
  },
  {
    title: 'Fix an Error',
    description:
      'Paste an error and understand how to solve it.',
    icon: Bug,
    path: '/bug-investigator',
    color: 'text-orange-400 bg-orange-500/10',
  },
  {
    title: 'Explore File Connections',
    description:
      'See how different files in your project work together.',
    icon: Network,
    path: '/dependencies',
    color: 'text-emerald-400 bg-emerald-500/10',
  },
  {
    title: 'Check Code Changes',
    description:
      'Find out what might break before changing code.',
    icon: GitBranch,
    path: '/impact',
    color: 'text-amber-400 bg-amber-500/10',
  },
  {
    title: 'Project History',
    description:
      'Understand previous changes and why they were made.',
    icon: History,
    path: '/memory',
    color: 'text-pink-400 bg-pink-500/10',
  },
]


const suggestedQuestions = [
  'What does this project do?',
  'Where should I start learning?',
  'Explain the important files in simple words.',
  'What technologies does this project use?',
]


// ==========================================
// Welcome screen
// ==========================================

function WorkspaceWelcome({
  query,
  setQuery,
  hasMessages,
  onContinueChat,
}) {

  const navigate = useNavigate()

  const {
    repositories,
    activeRepository,
    activeRepositoryId,
    isRepositoryReady,
    selectRepository,
    loading,
  } = useRepository()


  return (

<div className="mx-auto w-full max-w-5xl px-4 py-6 sm:px-8 lg:py-8">
      {/* Welcome heading */}

      <section className="mb-8 text-center">

        <div className="mx-auto mb-5 flex h-16 w-16 items-center justify-center rounded-2xl border border-brand/30 bg-brand/15 text-lavender">

          <BrainCircuit size={34} />

        </div>

        <h1 className="text-3xl font-semibold tracking-tight sm:text-4xl">

          Understand any codebase.

        </h1>

        <p className="mx-auto mt-3 max-w-xl text-sm leading-relaxed text-secondary-text sm:text-base">

          Learn how a project works, understand unfamiliar code
          and solve problems with your AI coding companion.

        </p>

        <p className="mt-3 text-xs text-lavender">

          Built for beginners. Useful for every developer.

        </p>

      </section>


      {/* Project selection */}

      <section className="mb-8 rounded-2xl border border-divider bg-panel p-5">

        <div className="mb-4 flex items-center gap-3">

          <div className="rounded-xl bg-brand/10 p-3 text-lavender">

            <FolderGit2 size={22} />

          </div>

          <div>

            <h2 className="font-semibold">
              Your project
            </h2>

            <p className="mt-1 text-xs text-secondary-text">
              Choose the code you want to understand.
            </p>

          </div>

        </div>


        <div className="flex flex-col gap-3 sm:flex-row">

          <select
            aria-label="Choose your project"
            value={activeRepositoryId || ''}
            disabled={loading}
            onChange={event =>
              selectRepository(event.target.value || null)
            }
            className="min-w-0 flex-1 rounded-xl border border-divider bg-workspace px-4 py-3 text-sm outline-none focus:border-brand"
          >

            <option value="">
              {loading
                ? 'Loading projects...'
                : 'Select a project'}
            </option>

            {repositories.map(repository => (

              <option
                key={repository.repository_id}
                value={repository.repository_id}
              >

                {repository.repository_name}

              </option>

            ))}

          </select>

          <Button
            icon={Plus}
            onClick={() => navigate('/repositories')}
          >
            Add project
          </Button>

        </div>


        {isRepositoryReady ? (

          <div className="mt-4 flex items-center gap-2 text-sm text-emerald-400">

            <CheckCircle2 size={16} />

            Your project is ready to explore.

          </div>

        ) : activeRepository ? (

          <div className="mt-4 rounded-xl border border-amber-500/20 bg-amber-500/5 p-3">

            <p className="text-sm text-amber-400">

              Your project needs to be prepared before you
              can ask questions.

            </p>

            <Button
              size="sm"
              variant="outline"
              className="mt-3"
              onClick={() => navigate('/repositories')}
            >
              Prepare project
            </Button>

          </div>

        ) : (

          <p className="mt-3 text-xs text-secondary-text">

            Add a GitHub project or upload a ZIP file to begin.

          </p>

        )}

      </section>

      {/* AI search */}

{isRepositoryReady && (

  <section className="mb-8">

    <div className="mb-3 flex items-center gap-2">

      <BrainCircuit
        size={20}
        className="text-lavender"
      />

      <h2 className="text-lg font-semibold">
        Ask AI about your project
      </h2>

    </div>

    <p className="mb-4 text-sm text-secondary-text">
      Ask questions about your code, architecture,
      functionality or implementation.
    </p>

    <div className="relative w-full min-w-0 rounded-2xl border border-divider bg-panel p-4">
  <ChatComposer
    query={query}
    setQuery={setQuery}
  />
</div>

    {hasMessages && (

  <button
    type="button"
    onClick={onContinueChat}
    className="mt-4 flex w-full items-center gap-3 rounded-xl border border-brand/20 bg-brand/5 p-4 text-left transition-colors hover:border-brand/50 hover:bg-brand/10"
  >

    <div className="rounded-xl bg-brand/15 p-3 text-lavender">
      <MessageSquare size={20} />
    </div>

    <div className="min-w-0 flex-1">

      <h3 className="text-sm font-semibold">
        Continue previous chat
      </h3>

      <p className="mt-1 text-xs text-secondary-text">
        Resume your conversation without losing messages.
      </p>

    </div>

    <ArrowUpRight
      size={18}
      className="shrink-0 text-lavender"
    />

  </button>

)}

    <p className="mt-2 text-center text-[11px] text-muted-text">
      AI can make mistakes. Verify important information.
    </p>

  </section>

)}


      {/* Beginner getting started guide */}

      {!activeRepository && (

        <section className="mb-8">

          <h2 className="mb-4 text-lg font-semibold">

            Getting started is easy

          </h2>

          <div className="grid gap-3 sm:grid-cols-3">

            {[
              {
                title: 'Add your project',
                description:
                  'Use a GitHub link or upload a ZIP file.',
              },
              {
                title: 'Prepare your project',
                description:
                  'Let CodebaseMind read and organize your code.',
              },
              {
                title: 'Start exploring',
                description:
                  'Ask questions, learn code or solve errors.',
              },
            ].map((step, index) => (

              <div
                key={step.title}
                className="rounded-xl border border-divider bg-panel p-4"
              >

                <span className="mb-3 flex h-8 w-8 items-center justify-center rounded-full bg-brand/15 text-sm font-semibold text-lavender">

                  {index + 1}

                </span>

                <h3 className="text-sm font-medium">

                  {step.title}

                </h3>

                <p className="mt-2 text-xs leading-relaxed text-secondary-text">

                  {step.description}

                </p>

              </div>

            ))}

          </div>

        </section>

      )}


      {/* Suggested questions */}

      {isRepositoryReady && (

        <section className="mb-8">

          <div className="mb-3 flex items-center gap-2">

            <Sparkles
              size={18}
              className="text-lavender"
            />

            <h2 className="text-base font-semibold">

              Not sure what to ask?

            </h2>

          </div>

          <div className="grid gap-2 sm:grid-cols-2">

            {suggestedQuestions.map(question => (

              <button
                key={question}
                type="button"
                onClick={() => setQuery(question)}
                className="flex items-center justify-between gap-3 rounded-xl border border-divider bg-panel px-4 py-3 text-left text-sm text-secondary-text transition-colors hover:border-brand/50 hover:text-lavender"
              >

                <span>{question}</span>

                <ArrowUpRight
                  size={15}
                  className="shrink-0"
                />

              </button>

            ))}

          </div>

        </section>

      )}


      {/* Feature cards */}

      <section>

        <h2 className="text-lg font-semibold">

          What would you like to do?

        </h2>

        <p className="mb-4 mt-1 text-sm text-secondary-text">

          Choose a tool based on what you want to accomplish.

        </p>

        <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">

          {features.map(feature => {

            const Icon = feature.icon

            return (

              <button
                key={feature.path}
                type="button"
                onClick={() => {

                  if (!activeRepository) {

                    navigate('/repositories')

                    return

                  }

                  navigate(feature.path)

                }}
                className="group flex h-full flex-col rounded-2xl border border-divider bg-panel p-5 text-left transition-all hover:border-brand/50 hover:bg-brand/5"
              >

                <div className="mb-4 flex w-full items-center justify-between">

                  <div className={`rounded-xl p-3 ${feature.color}`}>

                    <Icon size={22} />

                  </div>

                  <ArrowUpRight
                    size={17}
                    className="text-muted-text group-hover:text-lavender"
                  />

                </div>

                <h3 className="text-sm font-semibold">

                  {feature.title}

                </h3>

                <p className="mt-2 text-xs leading-relaxed text-secondary-text">

                  {feature.description}

                </p>

              </button>

            )

          })}

        </div>

      </section>

    </div>

  )

}


// ==========================================
// Repository conversation
// ==========================================

function RepositoryConversation() {

  const navigate = useNavigate()

  const location = useLocation()

  const {
    activeRepository,
    isRepositoryReady,
  } = useRepository()

  const {
    messages,
    error,
    isGeneratingForActiveRepository,
    storageAvailable,
    clearConversation,
    clearError,
  } = useChat()


  const [query, setQuery] = useState('')

  const [navigationWarning, setNavigationWarning] =
    useState('')

  const [clearModalOpen, setClearModalOpen] =
    useState(false)

  const [showScrollButton, setShowScrollButton] =
    useState(false)


  const consumedNavigation = useRef(null)

  const scrollContainerRef = useRef(null)

  const bottomRef = useRef(null)

  const followBottomRef = useRef(true)


  const hasMessages = messages.length > 0

  const [showChat, setShowChat] = useState(false)

  const previousUserMessage = useRef(
    [...messages].reverse().find(message => message.role === 'user')?.id
  )
  const wasGenerating = useRef(false)

  useEffect(() => {
    const latestUserId = [...messages].reverse()
      .find(message => message.role === 'user')?.id

    if ((latestUserId && latestUserId !== previousUserMessage.current) ||
        (isGeneratingForActiveRepository && !wasGenerating.current)) {
      followBottomRef.current = true
      setShowChat(true)
    }
    previousUserMessage.current = latestUserId
    wasGenerating.current = isGeneratingForActiveRepository
  }, [messages, isGeneratingForActiveRepository])

  // Preserve questions transferred from other tools.

  useEffect(() => {

    const state = location.state

    if (
      typeof state?.suggestedQuestion !== 'string' ||
      consumedNavigation.current === location.key ||
      !activeRepository
    ) {
      return
    }

    consumedNavigation.current = location.key

    if (
      !isRepositoryNavigationMatch(
        state,
        activeRepository.repository_id
      )
    ) {

      setNavigationWarning(
        'This question belongs to another project.'
      )

    } else {

      setNavigationWarning('')

      setQuery(
        state.suggestedQuestion
          .trim()
          .slice(0, MAX_NAVIGATION_QUESTION_LENGTH)
      )

    }

    navigate(
      {
        pathname: location.pathname,
        search: location.search,
        hash: location.hash,
      },
      {
        replace: true,
        state: null,
      }
    )

  }, [
    location.key,
    location.state,
    location.pathname,
    location.search,
    location.hash,
    activeRepository,
    navigate,
  ])


  // Conversation scrolling.

  const scrollToBottom = (behavior = 'smooth') => {

    bottomRef.current?.scrollIntoView({
      behavior,
      block: 'end',
    })

  }


  const handleScroll = () => {
    if (!showChat) return

    const container = scrollContainerRef.current

    if (!container) return

    const distanceFromBottom =
      container.scrollHeight -
      container.scrollTop -
      container.clientHeight

    const nearBottom = distanceFromBottom < 160

    followBottomRef.current = nearBottom

    setShowScrollButton(!nearBottom)

  }


  useEffect(() => {
    const container = scrollContainerRef.current
    if (showChat && container && followBottomRef.current) {
      container.scrollTop = container.scrollHeight
    }
  }, [showChat, messages, isGeneratingForActiveRepository, error])

  useEffect(() => {
    if (!showChat && scrollContainerRef.current) {
      scrollContainerRef.current.scrollTop = 0
    }
  }, [showChat])

  const handleClearConversation = () => {

    clearConversation()

    setQuery('')

    setClearModalOpen(false)

    setShowScrollButton(false)
    setShowChat(false)

    followBottomRef.current = true

  }


  const handleRestoreQuestion = () => {

    const lastQuestion = [...messages]
      .reverse()
      .find(message => message.role === 'user')

    if (lastQuestion) {

      setQuery(lastQuestion.content)

    }

    clearError()

  }


  return (

    <div className="ambient-background flex h-full min-h-0 min-w-0 flex-col overflow-hidden">


      {/* Simple conversation header */}

      {showChat && (

        <header className="flex shrink-0 items-center justify-between gap-3 border-b border-divider bg-workspace/80 px-4 py-3 sm:px-6">

          <div className="flex min-w-0 items-center gap-3">
            <Button
  size="sm"
  variant="ghost"
  aria-label="Back to Workspace"
  title="Back to Workspace"
  onClick={() => {
    setShowChat(false)
    setShowScrollButton(false)
  }}
>
  <ArrowLeft size={20} />
</Button>

            <div className="shrink-0 rounded-xl bg-brand/10 p-2.5 text-lavender">

              <FolderGit2 size={20} />

            </div>

            <div className="min-w-0">

              <h2 className="truncate text-sm font-semibold">

                {activeRepository?.repository_name ||
                  'Ask AI'}

              </h2>

              <p className="mt-1 text-xs text-secondary-text">

                {isRepositoryReady
                  ? 'Ready to help'
                  : 'Project needs preparation'}

              </p>

            </div>

          </div>

          <Button
            size="sm"
            variant="outline"
            icon={Plus}
            onClick={() => setClearModalOpen(true)}
          >

            New chat

          </Button>

        </header>

      )}


      {/* Navigation warning */}

      {navigationWarning && (

        <div className="shrink-0 px-4 pt-3">

          <Alert
            variant="warning"
            title="Different project selected"
          >

            <p>{navigationWarning}</p>

            <Button
              size="sm"
              variant="ghost"
              className="mt-2"
              onClick={() => setNavigationWarning('')}
            >

              Dismiss

            </Button>

          </Alert>

        </div>

      )}


      {/* Main scrollable content */}

      <div className="relative flex min-h-0 min-w-0 flex-1 flex-col overflow-hidden">

  <div
    ref={scrollContainerRef}
    onScroll={handleScroll}
    className="min-h-0 min-w-0 flex-1 overflow-y-auto overflow-x-hidden overscroll-y-contain"
  >

          {!showChat ? (
            <WorkspaceWelcome
              query={query}
              setQuery={setQuery}
              hasMessages={hasMessages}
              onContinueChat={() => {
                followBottomRef.current = true
                setShowChat(true)
              }}
            />

          ) : (

            <div
              className="mx-auto w-full max-w-4xl px-4 py-6 sm:px-6"
              role="log"
              aria-label="Project conversation"
            >

              {messages.map(message => (

                <ChatMessage
                  key={message.id}
                  message={message}
                />

              ))}

              {isGeneratingForActiveRepository && (

                <ChatLoading />

              )}

            </div>

          )}


          {error && (

            <div className="mx-auto max-w-4xl px-4 pb-4">

              <Alert
                variant="danger"
                title="Couldn't answer your question"
              >

                <p>{error}</p>

                <div className="mt-3 flex flex-wrap gap-2">

                  <Button
                    size="sm"
                    variant="outline"
                    onClick={handleRestoreQuestion}
                  >

                    Try again

                  </Button>

                  <Button
                    size="sm"
                    variant="ghost"
                    onClick={clearError}
                  >

                    Dismiss

                  </Button>

                </div>

              </Alert>

            </div>

          )}


          <div ref={bottomRef} />

        </div>


        {showScrollButton && showChat && (

          <button
            type="button"
            aria-label="Scroll to latest message"
            onClick={() => {

              followBottomRef.current = true

              scrollToBottom()

            }}
            className="absolute bottom-4 left-1/2 flex h-10 w-10 -translate-x-1/2 items-center justify-center rounded-full border border-divider bg-panel text-secondary-text shadow-panel hover:text-lavender"
          >

            <ArrowDown size={18} />

          </button>

        )}

      </div>


     {/* Conversation input */}

{isRepositoryReady && showChat && (

  <footer className="shrink-0 border-t border-divider bg-workspace/95">

          <div className="mx-auto w-full max-w-4xl px-4 py-4 sm:px-6">

            {!storageAvailable && (

              <div className="mb-3 flex items-center gap-2 rounded-xl bg-amber-500/10 p-3 text-xs text-amber-400">

                <AlertTriangle
                  size={16}
                  className="shrink-0"
                />

                Your conversation could not be saved.
                It may be lost when you refresh.

              </div>

            )}

            <ChatComposer
              query={query}
              setQuery={setQuery}
            />

            <p className="mt-2 text-center text-[11px] text-muted-text">

              AI can make mistakes. Each question is answered independently.

            </p>

          </div>

        </footer>

      )}


      {/* Clear conversation confirmation */}

      <Modal
        open={clearModalOpen}
        onClose={() => setClearModalOpen(false)}
        title="Start a new chat?"
        footer={

          <div className="flex justify-end gap-2">

            <Button
              variant="secondary"
              onClick={() => setClearModalOpen(false)}
            >

              Cancel

            </Button>

            <Button
              variant="danger"
              onClick={handleClearConversation}
            >

              Start new chat

            </Button>

          </div>

        }
      >

        <p className="text-sm leading-relaxed text-secondary-text">

          This will clear your current conversation.
          Your project files and saved project information
          will not be affected.

        </p>

      </Modal>

    </div>

  )

}


// ==========================================
// Main workspace
// ==========================================

export default function WorkspacePage() {

  const { activeRepositoryId } = useRepository()

  return (

    <RepositoryConversation
      key={activeRepositoryId || 'no-repository'}
    />

  )

}