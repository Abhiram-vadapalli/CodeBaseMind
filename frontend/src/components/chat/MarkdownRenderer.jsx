
import { useState } from 'react'

import ReactMarkdown from 'react-markdown'

import remarkGfm from 'remark-gfm'

import {
  Prism as SyntaxHighlighter,
} from 'react-syntax-highlighter'

import {
  vscDarkPlus,
} from 'react-syntax-highlighter/dist/esm/styles/prism'

import {
  Copy,
  Check,
} from 'lucide-react'

import { toast } from 'sonner'


function CodeBlock({ language, code }) {

  const [copied, setCopied] = useState(false)

  const handleCopy = async () => {

    try {

      await navigator.clipboard.writeText(code)

      setCopied(true)

      toast.success('Code copied.')

    } catch {

      toast.error('Unable to copy code.')

    }

  }


  return (

    <div className="my-4 overflow-hidden rounded-xl border border-divider">

      <div className="flex items-center justify-between border-b border-divider bg-elevated px-4 py-2.5">

        <span className="text-xs font-medium text-secondary-text">

          {language || 'text'}

        </span>

        <button
          type="button"
          onClick={handleCopy}
          className="flex items-center gap-2 text-xs text-secondary-text hover:text-primary-text"
        >

          {copied
            ? <Check size={14} />
            : <Copy size={14} />
          }

          {copied ? 'Copied' : 'Copy code'}

        </button>

      </div>


      <SyntaxHighlighter
        language={language || 'text'}
        style={vscDarkPlus}
        customStyle={{
          margin: 0,
          padding: '16px',
          background: '#101018',
          fontSize: '12px',
          lineHeight: '1.7',
        }}
        wrapLongLines={false}
        showLineNumbers={code.split('\n').length > 5}
      >

        {code}

      </SyntaxHighlighter>

    </div>

  )

}


const markdownComponents = {

  h1: ({ children }) => (
    <h1 className="mb-4 mt-6 text-xl font-semibold">
      {children}
    </h1>
  ),

  h2: ({ children }) => (
    <h2 className="mb-3 mt-6 text-lg font-semibold">
      {children}
    </h2>
  ),

  h3: ({ children }) => (
    <h3 className="mb-3 mt-5 text-base font-semibold">
      {children}
    </h3>
  ),

  p: ({ children }) => (
    <p className="my-3 leading-7">
      {children}
    </p>
  ),

  ul: ({ children }) => (
    <ul className="my-3 list-disc space-y-2 pl-6">
      {children}
    </ul>
  ),

  ol: ({ children }) => (
    <ol className="my-3 list-decimal space-y-2 pl-6">
      {children}
    </ol>
  ),

  li: ({ children }) => (
    <li className="leading-7">
      {children}
    </li>
  ),

  strong: ({ children }) => (
    <strong className="font-semibold text-primary-text">
      {children}
    </strong>
  ),

  blockquote: ({ children }) => (
    <blockquote className="my-4 border-l-2 border-brand bg-brand/5 py-1 pl-4 text-secondary-text">
      {children}
    </blockquote>
  ),

  hr: () => (
    <hr className="my-6 border-divider" />
  ),

  a: ({ href, children }) => (
    <a
      href={href}
      target="_blank"
      rel="noopener noreferrer"
      className="break-all text-lavender underline underline-offset-4"
    >
      {children}
    </a>
  ),

  img: ({ alt }) => (
    <span className="text-muted-text">
      [Image: {alt || 'External image'}]
    </span>
  ),

  table: ({ children }) => (

    <div className="my-4 overflow-x-auto rounded-xl border border-divider">

      <table className="w-full border-collapse text-left text-xs">

        {children}

      </table>

    </div>

  ),

  th: ({ children }) => (
    <th className="border-b border-divider bg-elevated px-4 py-3 font-semibold">
      {children}
    </th>
  ),

  td: ({ children }) => (
    <td className="border-b border-divider px-4 py-3 leading-relaxed">
      {children}
    </td>
  ),

  pre: ({ children }) => {

    const codeElement = children

    const className =
      codeElement?.props?.className || ''

    const match =
      /language-([\w+-]+)/.exec(className)

    const code = String(
      codeElement?.props?.children || ''
    ).replace(/\n$/, '')

    return (

      <CodeBlock
        key={code}
        language={match?.[1] || 'text'}
        code={code}
      />

    )

  },

code: ({ children, className }) => (

  <code
    className={`break-words rounded bg-elevated px-1.5 py-0.5 font-mono text-xs text-lavender ${className || ''}`}
  >

    {children}

  </code>

),

}


export default function MarkdownRenderer({
  content,
}) {

  return (

    <div className="min-w-0 break-words text-sm leading-relaxed text-secondary-text">

      <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        components={markdownComponents}
        skipHtml
      >

        {content || ''}

      </ReactMarkdown>

    </div>

  )

}
