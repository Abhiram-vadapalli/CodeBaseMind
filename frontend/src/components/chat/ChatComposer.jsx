
import {
  useState,
  useRef,
  useEffect,
} from 'react'

import { useNavigate } from 'react-router-dom'

import {

  ArrowUp,

  Square,

  Sparkles,

  FolderGit2,

  SlidersHorizontal,

  AlertCircle,

} from 'lucide-react'

import useRepository from '../../hooks/useRepository'

import useChat from '../../hooks/useChat'

import { Button, Badge } from '../ui'


const MAX_QUERY_LENGTH = 2000


export default function ChatComposer({

  query,

  setQuery,

}) {

  const navigate = useNavigate()

  const textareaRef = useRef(null)


  const {

    activeRepository,

    isRepositoryReady,

  } = useRepository()


  const {

    sendMessage,

    stopGeneration,

    isGenerating,

    isGeneratingForActiveRepository,

  } = useChat()


  const [topK, setTopK] = useState(5)

  const [settingsOpen, setSettingsOpen] =
    useState(false)


  useEffect(() => {

    const textarea = textareaRef.current

    if (!textarea) return

    textarea.style.height = 'auto'

    textarea.style.height =

      `${Math.min(
        textarea.scrollHeight,
        180
      )}px`

  }, [query])


  const handleSubmit = (event) => {

    event?.preventDefault()


    if (!activeRepository || !isRepositoryReady) {

      navigate('/repositories')

      return

    }


    const question = query.trim()


    if (
      !question ||
      question.length > MAX_QUERY_LENGTH ||
      isGenerating
    ) {

      return

    }


    setQuery('')

    void sendMessage(question, { topK })

  }


  const handleKeyDown = (event) => {

    if (event.nativeEvent.isComposing) {
      return
    }


    if (
      event.key === 'Enter' &&
      !event.shiftKey
    ) {

      event.preventDefault()

      handleSubmit()

    }

  }


  const placeholder = !activeRepository

    ? 'Select a repository to start exploring...'

    : !isRepositoryReady

      ? 'Process your repository to enable AI...'

      : 'Ask anything about your repository...'


  return (

    <div className="space-y-3">

      {activeRepository && !isRepositoryReady && (

        <div className="flex items-center gap-2 rounded-lg border border-warning/20 bg-warning/5 p-3 text-xs text-warning">

          <AlertCircle size={15} />

          This repository must be processed before asking questions.

        </div>

      )}


      {isGenerating && !isGeneratingForActiveRepository && (

        <div className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-divider bg-panel p-3">

          <span className="text-xs text-secondary-text">

            An answer is being generated for another repository.

          </span>

          <Button
            size="sm"
            variant="ghost"
            onClick={stopGeneration}
          >

            Cancel request

          </Button>

        </div>

      )}


      <form
        onSubmit={handleSubmit}
        className="rounded-2xl border border-brand/40 bg-panel p-3 shadow-glow transition-colors focus-within:border-brand sm:p-4"
      >

        <textarea
          ref={textareaRef}
          aria-label="Ask your repository"
          value={query}
          onChange={(event) =>
            setQuery(event.target.value)
          }
          onKeyDown={handleKeyDown}
          placeholder={placeholder}
          disabled={
            !activeRepository ||
            !isRepositoryReady
          }
          maxLength={MAX_QUERY_LENGTH}
          rows={2}
          className="min-h-16 w-full resize-none overflow-y-auto bg-transparent p-1 text-sm leading-relaxed text-primary-text outline-none placeholder:text-muted-text disabled:cursor-not-allowed"
        />


        {settingsOpen && (

          <div className="mb-3 rounded-xl border border-divider bg-elevated p-3">

            <div className="flex items-center justify-between">

              <label
                htmlFor="chat-top-k"
                className="text-xs font-medium"
              >

                Retrieval depth

              </label>


              <Badge variant="brand">

                Top {topK}

              </Badge>

            </div>


            <input
              id="chat-top-k"
              type="range"
              min={1}
              max={20}
              step={1}
              value={topK}
              onChange={(event) =>
                setTopK(Number(event.target.value))
              }
              className="mt-3 w-full accent-brand"
            />


            <div className="flex justify-between text-[10px] text-muted-text">

              <span>Focused</span>

              <span>Broader retrieval</span>

            </div>


            <p className="mt-2 text-[11px] leading-relaxed text-muted-text">

              Controls the maximum number of code chunks requested from hybrid search. Context limits may reduce the final evidence count.

            </p>

          </div>

        )}


        <div className="flex flex-wrap items-center justify-between gap-3">

          <div className="flex flex-wrap items-center gap-2">

            <Badge variant="brand">

              <Sparkles size={12} />

              Hybrid RAG

            </Badge>


            <button
              type="button"
              aria-label="Retrieval settings"
              aria-expanded={settingsOpen}
              title="Retrieval settings"
              onClick={() =>
                setSettingsOpen(!settingsOpen)
              }
              className="rounded-lg border border-divider p-2 text-secondary-text hover:border-brand/40 hover:text-lavender"
            >

              <SlidersHorizontal size={15} />

            </button>


            <span className="hidden text-[10px] text-muted-text sm:inline">

              {query.length}/{MAX_QUERY_LENGTH}

            </span>

          </div>


          {isGeneratingForActiveRepository ? (

            <Button
              type="button"
              variant="secondary"
              icon={Square}
              onClick={stopGeneration}
            >

              Stop

            </Button>

          ) : !activeRepository || !isRepositoryReady ? (

            <Button
              type="button"
              icon={FolderGit2}
              onClick={() => navigate('/repositories')}
            >

              {activeRepository
                ? 'Process repository'
                : 'Select repository'
              }

            </Button>

          ) : (

            <Button
              type="submit"
              icon={ArrowUp}
              disabled={
                !query.trim() ||
                isGenerating
              }
            >

              Ask AI

            </Button>

          )}

        </div>

      </form>


      <div className="flex flex-wrap justify-between gap-2 px-1 text-[10px] text-muted-text">

        <span>

          Enter to send · Shift + Enter for new line

        </span>

        <span>

          Verify AI responses against source evidence.

        </span>

      </div>

    </div>

  )

}
