import { useState } from 'react'

import {
  Sparkles,
  Copy,
  Download,
  ChevronDown,
  ChevronUp,
  ShieldAlert,
} from 'lucide-react'

import { toast } from 'sonner'

import {
  Card,
  Button,
  Badge,
  Alert,
} from '../ui'

import MarkdownRenderer from '../chat/MarkdownRenderer'

import {
  formatBugReport,
  downloadBugReport,
} from '../../utils/bugReport'


export default function BugReport({
  result,
  errorText,
}) {

  const [expanded, setExpanded] = useState(true)

  const report = result.ai_report || ''

  const reportAvailable = Boolean(report.trim())


  const handleCopy = async () => {

    try {

      await navigator.clipboard.writeText(
        formatBugReport(result, errorText)
      )

      toast.success('Investigation report copied.')

    } catch {

      toast.error('Unable to copy report.')

    }

  }


  const handleDownload = extension => {

    try {

      downloadBugReport(
        result,
        errorText,
        extension
      )

      toast.success('Report download started.')

    } catch {

      toast.error('Unable to export report.')

    }

  }


  return (

    <Card className="min-w-0">

      <div className="flex flex-wrap items-start justify-between gap-3">

        <div className="flex items-start gap-3">

          <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-brand/10 text-lavender">

            <Sparkles size={21} />

          </div>

          <div>

            <h2 className="text-sm font-semibold">
              AI debugging report
            </h2>

            <p className="mt-1 text-[11px] text-secondary-text">
              Root-cause hypotheses, suggested fixes and tests.
            </p>

            <div className="mt-2 flex flex-wrap gap-2">

              <Badge variant="brand">
                Groq
              </Badge>

              <Badge variant="default">
                GPT-OSS 120B
              </Badge>

            </div>

          </div>

        </div>


        <Button
          size="icon"
          variant="ghost"
          aria-label="Toggle debugging report"
          aria-expanded={expanded}
          onClick={() =>
            setExpanded(previous => !previous)
          }
        >

          {expanded
            ? <ChevronUp size={18} />
            : <ChevronDown size={18} />}

        </Button>

      </div>


      <div className="mt-5 flex flex-wrap gap-2">

        <Button
          size="sm"
          variant="outline"
          icon={Copy}
          onClick={handleCopy}
        >
          Copy report
        </Button>

        <Button
          size="sm"
          variant="outline"
          icon={Download}
          onClick={() => handleDownload('md')}
        >
          Markdown
        </Button>

        <Button
          size="sm"
          variant="outline"
          icon={Download}
          onClick={() => handleDownload('txt')}
        >
          Text
        </Button>

      </div>


      {expanded && (

        <div className="mt-5 border-t border-divider pt-5">

          {reportAvailable ? (

            <MarkdownRenderer
              content={report}
            />

          ) : (

            <Alert
              variant="warning"
              title="AI report unavailable"
            >

              Repository evidence was returned,
              but no AI report was generated.
              You can still review and export
              the available evidence.

            </Alert>

          )}

        </div>

      )}


      <div className="mt-5 flex items-start gap-3 rounded-xl border border-warning/20 bg-warning/5 p-3">

        <ShieldAlert
          size={18}
          className="shrink-0 text-warning"
        />

        <div>

          <p className="text-xs font-medium">
            Developer verification required
          </p>

          <p className="mt-1 text-[11px] leading-relaxed text-secondary-text">
            Review suggested code changes before applying
            them. The investigation has not reproduced
            the runtime error or executed the recommended tests.
          </p>

          <p className="mt-2 text-[10px] text-muted-text">
            Exported reports include the submitted error
            and repository references. Review them for
            sensitive information before sharing.
          </p>

        </div>

      </div>

    </Card>

  )

}