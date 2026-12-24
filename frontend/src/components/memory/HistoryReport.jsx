import {
  Sparkles,
  FileText,
  Download,
  Copy,
  GitCommit,
  GitBranch,
  RefreshCw,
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
  formatHistoryReport,
  downloadHistoryReport,
  formatMemoryDate,
  formatMemoryNumber,
} from '../../utils/memoryUtils'


function HistorySource({ source }) {

  const isCommit = source.source_type === 'git_commit'

  const isDecision =
    source.source_type === 'development_decision'


  const reference = isCommit
    ? source.commit_hash
    : isDecision
      ? String(source.decision_id)
      : ''


  const handleCopy = async () => {

    try {

      await navigator.clipboard.writeText(reference)

      toast.success('Reference copied.')

    } catch {

      toast.error('Unable to copy reference.')

    }

  }


  return (

    <div className="flex items-start gap-3 rounded-xl border border-divider bg-void p-3">

      {isCommit ? (

        <GitCommit
          size={18}
          className="shrink-0 text-info"
        />

      ) : (

        <GitBranch
          size={18}
          className="shrink-0 text-lavender"
        />

      )}


      <div className="min-w-0 flex-1">

        <div className="flex flex-wrap items-center gap-2">

          <Badge variant={isCommit ? 'info' : 'brand'}>

            {isCommit
              ? 'Git commit'
              : isDecision
                ? 'Development decision'
                : 'Unknown source'}

          </Badge>


          {isDecision && (

            <Badge variant="default">

              {source.status}

            </Badge>

          )}

        </div>


        <p className="mt-2 break-all font-mono text-[11px] text-lavender">

          {isCommit
            ? source.commit_hash
            : isDecision
              ? `Decision #${source.decision_id}`
              : 'Unknown reference'}

        </p>


        <p className="mt-2 whitespace-pre-wrap break-words text-xs leading-relaxed">

          {isCommit
            ? source.message
            : source.title}

        </p>


        {isCommit && (

          <p className="mt-2 text-[10px] text-muted-text">

            {source.author || 'Unknown author'}

            {' · '}

            {formatMemoryDate(source.date)}

          </p>

        )}


        {isDecision && (

          <p className="mt-2 text-[10px] text-muted-text">

            Source: {source.decision_source_type}

          </p>

        )}

      </div>


      {reference && (

        <Button
          size="icon"
          variant="ghost"
          title="Copy evidence reference"
          aria-label="Copy evidence reference"
          onClick={handleCopy}
        >

          <Copy size={14} />

        </Button>

      )}

    </div>

  )

}


export default function HistoryReport({
  memory,
}) {

  const {

    report,

    busy,

    generatingReport,

    historyLimit,

    generateReport,

  } = memory


  const handleCopy = async () => {

    if (!report) return

    try {

      await navigator.clipboard.writeText(
        formatHistoryReport(report)
      )

      toast.success('History report copied.')

    } catch {

      toast.error('Unable to copy history report.')

    }

  }


  const handleDownload = extension => {

    if (!report) return

    try {

      downloadHistoryReport(report, extension)

      toast.success('Report export started.')

    } catch {

      toast.error('Unable to export report.')

    }

  }


  const statistics = report ? [

    {
      label: 'Analyzed commits',
      value: report.total_analyzed_commits,
    },

    {
      label: 'Contributors',
      value: report.total_contributors,
    },

    {
      label: 'Changed files',
      value: report.total_unique_changed_files,
    },

    {
      label: 'Decisions retrieved',
      value: report.total_decisions_retrieved,
    },

  ] : []


  return (

    <section className="space-y-5">

      <Card>

        <div className="flex flex-wrap items-start justify-between gap-4">

          <div className="flex min-w-0 items-start gap-3">

            <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-brand/10 text-lavender">

              <Sparkles size={23} />

            </div>


            <div>

              <h2 className="text-sm font-semibold">

                AI Repository History Report

              </h2>

              <p className="mt-2 text-xs leading-relaxed text-secondary-text">

                Understand repository evolution, historical
                changes and documented development decisions.

              </p>


              <div className="mt-3 flex flex-wrap gap-2">

                <Badge variant="brand">

                  Groq

                </Badge>

                <Badge variant="default">

                  GPT-OSS 120B

                </Badge>

                <Badge variant="default">

                  Up to {historyLimit} commits

                </Badge>

              </div>

            </div>

          </div>


          <Button
            icon={report ? RefreshCw : Sparkles}
            loading={generatingReport}
            disabled={busy}
            onClick={() => void generateReport()}
          >

            {report ? 'Regenerate report' : 'Generate report'}

          </Button>

        </div>

      </Card>


      {!report && (

        <Card className="py-12 text-center">

          <FileText
            size={36}
            className="mx-auto text-muted-text"
          />

          <h3 className="mt-4 text-sm font-medium">

            {generatingReport
              ? 'Analyzing repository history...'
              : 'No history report generated'}

          </h3>

          <p className="mx-auto mt-2 max-w-md text-xs leading-relaxed text-secondary-text">

            Generate a report using stored Git history
            and available development decisions.

          </p>

        </Card>

      )}


      {report && (

        <>

          {report.status === 'no_evidence' && (

            <Alert
              variant="warning"
              title="Insufficient historical evidence"
            >

              {report.report}

            </Alert>

          )}


          <div className="grid grid-cols-2 gap-3 xl:grid-cols-4">

            {statistics.map(stat => (

              <Card key={stat.label} className="p-4">

                <p className="text-xl font-semibold tabular-nums">

                  {formatMemoryNumber(stat.value)}

                </p>

                <p className="mt-1 text-[11px] text-secondary-text">

                  {stat.label}

                </p>

              </Card>

            ))}

          </div>


          {(report.warnings || []).map((warning, index) => (

            <Alert
              key={index}
              variant="warning"
              title="Report limitation"
            >

              {warning}

            </Alert>

          ))}


          <Card className="min-w-0">

            <div className="flex flex-wrap items-center justify-between gap-3">

              <div className="flex items-center gap-2">

                <FileText
                  size={19}
                  className="text-lavender"
                />

                <h3 className="text-sm font-semibold">

                  Generated history report

                </h3>

              </div>


              <div className="flex flex-wrap gap-2">

                <Button
                  size="sm"
                  variant="outline"
                  icon={Copy}
                  onClick={handleCopy}
                >

                  Copy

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

            </div>


            <div className="mt-5 min-w-0 border-t border-divider pt-5">

              <MarkdownRenderer content={report.report} />

            </div>

          </Card>


          <Card>

            <div className="flex flex-wrap items-center justify-between gap-3">

              <h3 className="text-sm font-semibold">

                Historical evidence references

              </h3>

              <Badge variant="brand">

                {report.sources?.length || 0} references

              </Badge>

            </div>


            <div className="mt-3 flex flex-wrap gap-2">

              <Badge variant="info">

                {report.commit_sources_count ?? 0} commits

              </Badge>

              <Badge variant="default">

                {report.decision_sources_count ?? 0} decisions

              </Badge>

            </div>


            <div className="mt-4 space-y-3">

              {(report.sources || []).map((source, index) => (

                <HistorySource
                  key={
                    source.commit_hash ||
                    `decision-${source.decision_id ?? index}`
                  }
                  source={source}
                />

              ))}


              {!report.sources?.length && (

                <p className="py-5 text-center text-xs text-muted-text">

                  No historical evidence references returned.

                </p>

              )}

            </div>


            <p className="mt-4 text-[11px] leading-relaxed text-muted-text">

              These references were returned by the backend.
              Their presence does not independently verify
              every claim in the generated report.

            </p>

          </Card>

        </>

      )}

    </section>

  )

}