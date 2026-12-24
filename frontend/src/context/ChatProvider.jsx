
import {
  useState,
  useEffect,
  useRef,
  useCallback,
  useMemo,
} from 'react'

import { toast } from 'sonner'

import ChatContext from './ChatContext'

import useRepository from '../hooks/useRepository'

import { askRepository } from '../api/chatApi'

import {
  loadChatHistory,
  saveChatHistory,
} from '../utils/chatStorage'

import {
  getErrorMessage,
  isRequestCancelled,
} from '../utils/apiError'

import {
  isValidRepositoryId,
} from '../utils/repositoryNavigation'

const EMPTY_MESSAGES = []


function generateMessageId() {

  if (
    typeof globalThis.crypto?.randomUUID === 'function'
  ) {

    return globalThis.crypto.randomUUID()

  }

  return [
    'msg',
    Date.now().toString(36),
    Math.random().toString(36).slice(2),
    Math.random().toString(36).slice(2),
  ].join('_')

}


function createMessage(role, content, extra = {}) {

  return {

    ...extra,

    id: generateMessageId(),

    role,

    content,

    timestamp: new Date().toISOString(),

  }

}


export default function ChatProvider({ children }) {

  // ----------------------------------------
  // Active repository
  // ----------------------------------------

  const {
    activeRepository,
    activeRepositoryId,
    isRepositoryReady,
  } = useRepository()


  // ----------------------------------------
  // Conversation state
  // ----------------------------------------

  const [history, setHistory] =
    useState(loadChatHistory)

  const [pendingRepositoryId, setPendingRepositoryId] =
    useState(null)

  const [errors, setErrors] =
    useState({})

  const [selectedEvidence, setSelectedEvidence] =
    useState(null)

  const [storageAvailable, setStorageAvailable] =
    useState(true)


  // ----------------------------------------
  // Request management
  // ----------------------------------------

const requestRef = useRef(null)

const mountedRef = useRef(true)

const activeRepositoryRef =
  useRef(activeRepositoryId)


  useEffect(() => {

    mountedRef.current = true

    return () => {

      mountedRef.current = false

      requestRef.current?.controller.abort()

      requestRef.current = null

    }

  }, [])

// ----------------------------------------
// Repository switching protection
// ----------------------------------------

useEffect(() => {

  activeRepositoryRef.current =
    activeRepositoryId

  const request = requestRef.current

  if (
    request &&
    request.repositoryId !== activeRepositoryId
  ) {

    requestRef.current = null

    request.controller.abort()

    setPendingRepositoryId(null)

  }

  setSelectedEvidence(null)

}, [activeRepositoryId])

  // ----------------------------------------
  // Persist conversations
  // ----------------------------------------

  useEffect(() => {

    const saved = saveChatHistory(history)

    setStorageAvailable(saved)

  }, [history])


  // ----------------------------------------
  // Append a message
  // ----------------------------------------

  const appendMessage = useCallback(
    (repositoryId, message) => {

      setHistory((previous) => ({

        ...previous,

        [repositoryId]: [

          ...(previous[repositoryId] || []),

          message,

        ].slice(-100),

      }))

    },
    []
  )


  // ----------------------------------------
  // Send a question
  // ----------------------------------------

  const sendMessage = useCallback(
    async (value, { topK = 5 } = {}) => {

      const question =
  typeof value === 'string'
    ? value.trim()
    : ''

const repositoryId = activeRepositoryId


      if (
  !isValidRepositoryId(repositoryId) ||
  !activeRepository ||
  activeRepository.repository_id !== repositoryId ||
  activeRepositoryRef.current !== repositoryId
) {

        toast.warning(
          'Select a repository first.'
        )

        return false

      }


      if (!isRepositoryReady) {

        toast.warning(
          'Process the repository before asking questions.'
        )

        return false

      }


      if (!question) {

        toast.warning(
          'Enter a question first.'
        )

        return false

      }


      if (question.length > 2000) {

        toast.warning(
          'Questions cannot exceed 2000 characters.'
        )

        return false

      }


      if (requestRef.current) {

        toast.info(
          'An AI response is already being generated.'
        )

        return false

      }


      const controller = new AbortController()

      const request = {
        controller,
        repositoryId,
      }

      requestRef.current = request

      setPendingRepositoryId(repositoryId)

      setSelectedEvidence(null)


      setErrors((previous) => ({

        ...previous,

        [repositoryId]: null,

      }))


      // Store user question

      appendMessage(

        repositoryId,

        createMessage('user', question)

      )


      try {

        // Generate repository-aware answer

        const response = await askRepository(

          repositoryId,

          question,

          {
            topK,
            signal: controller.signal,
          }

        )

if (
  !mountedRef.current ||
  controller.signal.aborted ||
  requestRef.current !== request ||
  activeRepositoryRef.current !== repositoryId
) {

  return false

}


        // Store AI answer and evidence

        appendMessage(

          repositoryId,

          createMessage(

            'assistant',

            response.answer,

            {

              sources: response.sources,

              memorySources:
                response.memory_sources,

              warnings:
                response.warnings,

              retrievalMode:
                response.retrieval_mode,

              searchType:
                response.search_type,

              codeSourcesCount:
                response.code_sources_count,

              gitSourcesCount:
                response.git_sources_count,

              decisionSourcesCount:
                response.decision_sources_count,

              snapshotVerified:
                response.snapshot_verified,

            }

          )

        )


        return true


      } catch (requestError) {

        if (
          !mountedRef.current ||
          controller.signal.aborted ||
          isRequestCancelled(requestError) ||
          requestRef.current !== request
        ) {
          return false
        }


        const message =
          getErrorMessage(requestError)


        setErrors((previous) => ({

          ...previous,

          [repositoryId]: message,

        }))


        toast.error(message)

        return false


      } finally {

        if (requestRef.current === request) {

          requestRef.current = null

          if (mountedRef.current) {

            setPendingRepositoryId(null)

          }

        }

      }

    },
    [
      activeRepositoryId,
      activeRepository,
      isRepositoryReady,
      appendMessage,
    ]
  )


  // ----------------------------------------
  // Stop waiting for AI response
  // ----------------------------------------

  const stopGeneration = useCallback(() => {

    const request = requestRef.current

    if (!request) {
      return
    }

    request.controller.abort()

    requestRef.current = null

    setPendingRepositoryId(null)

    toast.info('Response request cancelled.')

  }, [])


  // ----------------------------------------
  // Clear current repository conversation
  // ----------------------------------------

  const clearConversation = useCallback(() => {

    if (!activeRepositoryId) {
      return
    }


    if (
      requestRef.current?.repositoryId ===
      activeRepositoryId
    ) {

      stopGeneration()

    }


    setHistory((previous) => {

      const updated = { ...previous }

      delete updated[activeRepositoryId]

      return updated

    })


    setErrors((previous) => ({

      ...previous,

      [activeRepositoryId]: null,

    }))


    setSelectedEvidence(null)

  }, [
    activeRepositoryId,
    stopGeneration,
  ])


  // ----------------------------------------
  // Clear current error
  // ----------------------------------------

  const clearError = useCallback(() => {

    if (!activeRepositoryId) {
      return
    }

    setErrors((previous) => ({

      ...previous,

      [activeRepositoryId]: null,

    }))

  }, [activeRepositoryId])


  // ----------------------------------------
  // Current repository messages
  // ----------------------------------------

  const messages =

    history[activeRepositoryId] ||

    EMPTY_MESSAGES


  const error =

    errors[activeRepositoryId] || null


  const isGenerating =

    pendingRepositoryId !== null


  const isGeneratingForActiveRepository =

    pendingRepositoryId !== null &&

    pendingRepositoryId === activeRepositoryId


  // ----------------------------------------
  // Latest assistant response
  // ----------------------------------------

  const latestAssistantMessage = useMemo(() => {

    return [...messages]

      .reverse()

      .find(
        (message) =>
          message.role === 'assistant'
      ) || null

  }, [messages])


  // ----------------------------------------
  // Source evidence
  // ----------------------------------------

  const selectEvidence = useCallback(
    (messageId) => {

      setSelectedEvidence({

        repositoryId: activeRepositoryId,

        messageId,

      })

    },
    [activeRepositoryId]
  )


  const evidenceMessage = useMemo(() => {

    if (
      selectedEvidence?.repositoryId ===
      activeRepositoryId
    ) {

      const selected = messages.find(

        (message) =>

          message.id ===
          selectedEvidence.messageId &&

          message.role === 'assistant'

      )

      if (selected) {
        return selected
      }

    }

    return latestAssistantMessage

  }, [
    messages,
    selectedEvidence,
    activeRepositoryId,
    latestAssistantMessage,
  ])


  const sources =

    evidenceMessage?.sources || EMPTY_MESSAGES


  const memorySources =

    evidenceMessage?.memorySources || EMPTY_MESSAGES


  // ----------------------------------------
  // Shared context
  // ----------------------------------------

  const value = {

    messages,

    history,

    error,

    isGenerating,

    isGeneratingForActiveRepository,

    pendingRepositoryId,

    storageAvailable,

    latestAssistantMessage,

    evidenceMessage,

    sources,

    memorySources,

    sendMessage,

    stopGeneration,

    clearConversation,

    clearError,

    selectEvidence,

  }


  return (

    <ChatContext.Provider value={value}>

      {children}

    </ChatContext.Provider>

  )

}
