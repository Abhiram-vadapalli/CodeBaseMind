import {
  Sparkles,
  Copy,
  Download,
  FileText,
  ShieldCheck,
} from 'lucide-react'

import { toast } from 'sonner'

import MarkdownRenderer from '../chat/MarkdownRenderer'

import {
  Card,
  Button,
  Badge,
  Alert,
} from '../ui'

import {
  formatOnboardingLabel,
} from '../../utils/onboardingUtils'


function buildExport(report) {

  const lines = [

    '# CodebaseMind — AI Developer Onboarding',

    '',

    `Repository: ${report.repository_id || 'Unknown'}`,

    `Generated: ${report.generated_at || 'Unknown'}`,

    `Status: ${report.status || 'Unknown'}`,

    `Developer: ${report.developer_profile?.developer_name || 'Developer'}`,

    `Target role: ${report.developer_profile?.target_role || 'Unknown'}`,

    '',

    report.report || 'No report text returned.',

    '',

    '## Repository evidence',

    '',

    JSON.stringify(report.sources ?? [], null, 2),

    '',

    '## Validation',

    '',

    JSON.stringify(report.validation ?? {}, null, 2),

    '',

    '## Warnings',

    '',

    ...(Array.isArray(report.warnings)
      ? report.warnings.map(item => `- ${item}`)
      : []),

    '',

    '## Limitations',

    '',

    ...(Array.isArray(report.limitations)
      ? report.limitations.map(item => `- ${item}`)
      : []),

    '',

    'AI-generated explanations require developer verification.',

  ]

  return lines.join('\n')

}


function downloadReport(report, extension) {

  const content = buildExport(report)

  const blob = new Blob(
    [content],
    {
      type: extension === 'md'
        ? 'text/markdown;charset=utf-8'
        : 'text/plain;charset=utf-8',
    }
  )

  const url = URL.createObjectURL(blob)

  const anchor = document.createElement('a')

  const date = new Date().toISOString().slice(0, 10)

  anchor.href = url

  anchor.download =
    `codebasemind-onboarding-${date}.${extension}`

  document.body.appendChild(anchor)

  anchor.click()

  anchor.remove()

  setTimeout(() => URL.revokeObjectURL(url), 1000)

}


export default function OnboardingReport({ report }) {

  if (!report) return null

  const content = typeof report.report === 'string'
    ? report.report
    : ''

  const requiresReview =
    report.status === 'onboarding_report_requires_review' ||
    report.validation?.is_valid === false ||
    report.report_validation?.is_valid === false ||
    report.citation_validation?.is_valid === false

  const configuration = report.llm_configuration || {}


  async function copyReport() {

    try {

      await navigator.clipboard.writeText(
        buildExport(report)
      )

      toast.success('Onboarding report copied.')

    } catch {

      toast.error('Unable to copy the onboarding report.')

    }

  }


  return (

    <Card className="space-y-6">

      <div className="flex flex-wrap items-start justify-between gap-3">

        <div className="flex items-center gap-3">

          <div className="rounded-xl bg-brand/15 p-3 text-lavender">

            <Sparkles size={24} />

          </div>

          <div>

            <h2 className="font-semibold text-primary-text">
              AI Personalized Onboarding Report
            </h2>

            <p className="mt-1 text-sm text-muted-text">
              Repository-specific explanations and learning guidance.
            </p>

          </div>

        </div>

        <Badge
          variant={requiresReview ? 'warning' : 'brand'}
        >
          {requiresReview ? 'Requires review' : 'AI report'}
        </Badge>

      </div>


      <div className="flex flex-wrap gap-2">

        {configuration.provider && (

          <Badge variant="brand">
            {configuration.provider}
          </Badge>

        )}

        {configuration.model && (

          <Badge>
            {configuration.model}
          </Badge>

        )}

        {report.status && (

          <Badge>
            {formatOnboardingLabel(report.status)}
          </Badge>

        )}

      </div>


      {requiresReview && (

        <Alert
          variant="warning"
          title="Report requires verification"
        >

          The backend identified report or citation validation issues.
          Review the explanations against repository evidence
          before relying on them.

        </Alert>

      )}


      <div className="flex flex-wrap gap-2 border-b border-divider pb-4">

        <Button
          variant="outline"
          size="sm"
          disabled={!content.trim()}
          onClick={copyReport}
        >
          <Copy size={15} />
          Copy report
        </Button>

        <Button
          variant="outline"
          size="sm"
          disabled={!content.trim()}
          onClick={() => downloadReport(report, 'md')}
        >
          <Download size={15} />
          Markdown
        </Button>

        <Button
          variant="outline"
          size="sm"
          disabled={!content.trim()}
          onClick={() => downloadReport(report, 'txt')}
        >
          <FileText size={15} />
          Text
        </Button>

      </div>


      {content.trim() ? (

        <div className="min-w-0 overflow-hidden">

          <MarkdownRenderer content={content} />

        </div>

      ) : (

        <Alert variant="warning" title="Empty AI report">

          No report text was returned. Regenerate the report.

        </Alert>

      )}


      <details className="rounded-xl border border-divider p-4">

        <summary className="cursor-pointer text-sm text-secondary-text">

          <ShieldCheck
            size={17}
            className="mr-2 inline text-lavender"
          />

          Report validation details

        </summary>

        <pre className="mt-4 max-h-80 overflow-auto whitespace-pre-wrap break-words rounded-lg bg-workspace p-3 text-xs text-secondary-text">

          {JSON.stringify(
            {
              validation: report.validation,
              report_validation: report.report_validation,
              citation_validation: report.citation_validation,
            },
            null,
            2
          )}

        </pre>

      </details>


      {Boolean(report.warnings?.length) && (

        <Alert variant="warning" title="Report warnings">

          <ul className="list-disc space-y-2 pl-4">

            {report.warnings.map((warning, index) => (

              <li key={index}>{warning}</li>

            ))}

          </ul>

        </Alert>

      )}


      {Boolean(report.limitations?.length) && (

        <details className="rounded-xl border border-divider p-4">

          <summary className="cursor-pointer text-sm text-muted-text">

            Analysis limitations

          </summary>

          <ul className="mt-3 list-disc space-y-2 pl-4 text-xs text-secondary-text">

            {report.limitations.map((limitation, index) => (

              <li key={index}>{limitation}</li>

            ))}

          </ul>

        </details>

      )}


      <p className="text-xs text-muted-text">

        This report is AI-generated guidance. It does not establish
        actual developer proficiency, runtime behavior or complete
        repository understanding.

      </p>

    </Card>

  )

}