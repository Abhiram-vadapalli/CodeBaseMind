
import { motion } from 'framer-motion'

import {

  BrainCircuit,

  UserRound,

  Copy,

  Files,

  LoaderCircle,

} from 'lucide-react'

import { toast } from 'sonner'

import MarkdownRenderer from './MarkdownRenderer'

import SourceEvidence from './SourceEvidence'

import useChat from '../../hooks/useChat'

import useWorkspace from '../../hooks/useWorkspace'


function formatMessageTime(timestamp) {

  const date = new Date(timestamp)

  if (Number.isNaN(date.getTime())) {
    return ''
  }

  return date.toLocaleTimeString([], {

    hour: '2-digit',

    minute: '2-digit',

  })

}


export function ChatLoading() {

  return (

    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      className="flex items-start gap-3 py-5"
      role="status"
    >

      <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-brand/15 text-lavender">

        <BrainCircuit size={21} />

      </div>


      <div className="min-w-0 flex-1">

        <div className="flex items-center gap-2">

          <span className="text-sm font-medium">

            CodebaseMind AI

          </span>

          <LoaderCircle
            size={14}
            className="animate-spin text-lavender"
          />

        </div>


        <p className="mt-2 text-xs text-secondary-text">

          Retrieving evidence and generating your answer...

        </p>


        <div className="mt-4 space-y-2">

          <div className="h-2 w-4/5 animate-pulse rounded-full bg-elevated" />

          <div className="h-2 w-3/5 animate-pulse rounded-full bg-elevated" />

          <div className="h-2 w-2/5 animate-pulse rounded-full bg-elevated" />

        </div>

      </div>

    </motion.div>

  )

}


export default function ChatMessage({ message }) {

  const { selectEvidence } = useChat()

  const {
    contextOpen,
    toggleContext,
  } = useWorkspace()


  const isUser = message.role === 'user'


  const handleCopy = async () => {

    try {

      await navigator.clipboard.writeText(
        message.content
      )

      toast.success('Message copied.')

    } catch {

      toast.error('Unable to copy message.')

    }

  }


  const handleViewEvidence = () => {

    selectEvidence(message.id)

    if (!contextOpen) {

      toggleContext()

    }

  }


  if (isUser) {

    return (

      <motion.div
        initial={{ opacity: 0, y: 8 }}
        animate={{ opacity: 1, y: 0 }}
        className="flex items-start justify-end gap-3 py-5"
      >

        <div className="min-w-0 max-w-[85%]">

          <div className="mb-2 flex items-center justify-end gap-2">

            <span className="text-[10px] text-muted-text">

              {formatMessageTime(message.timestamp)}

            </span>

            <span className="text-xs font-medium">

              You

            </span>

          </div>


          <div className="whitespace-pre-wrap break-words rounded-2xl rounded-tr-md border border-brand/20 bg-brand/10 px-4 py-3 text-sm leading-relaxed">

            {message.content}

          </div>

        </div>


        <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border border-divider bg-elevated text-secondary-text">

          <UserRound size={19} />

        </div>

      </motion.div>

    )

  }


  return (

    <motion.article
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      className="flex items-start gap-3 py-5"
    >

      <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border border-brand/20 bg-brand/15 text-lavender">

        <BrainCircuit size={21} />

      </div>


      <div className="min-w-0 flex-1">

        <div className="mb-2 flex flex-wrap items-center gap-2">

          <span className="text-sm font-medium">

            CodebaseMind AI

          </span>


          <span className="text-[10px] text-muted-text">

            {formatMessageTime(message.timestamp)}

          </span>

        </div>


        <MarkdownRenderer
          content={message.content}
        />


        <SourceEvidence
          message={message}
        />


        <div className="mt-4 flex flex-wrap items-center gap-3">

          <button
            type="button"
            onClick={handleCopy}
            className="flex items-center gap-1.5 rounded-lg px-2 py-1.5 text-[11px] text-muted-text transition-colors hover:bg-elevated hover:text-primary-text"
          >

            <Copy size={14} />

            Copy

          </button>


          <button
            type="button"
            onClick={handleViewEvidence}
            className="hidden items-center gap-1.5 rounded-lg px-2 py-1.5 text-[11px] text-muted-text transition-colors hover:bg-elevated hover:text-lavender xl:flex"
          >

            <Files size={14} />

            View evidence

          </button>

        </div>

      </div>

    </motion.article>

  )

}
