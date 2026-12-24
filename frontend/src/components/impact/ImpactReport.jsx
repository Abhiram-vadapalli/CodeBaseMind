
import { useMemo, useState } from 'react'

import {
  Sparkles,
  Copy,
  Download,
  ChevronDown,
  ChevronUp,
  ShieldAlert,
  FileText,
  Info,
  ListChecks,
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
  REPORT_SECTIONS,
  parseImpactReport,
  extractEstimatedRisk,
  formatImpactReport,
  downloadImpactReport,
} from '../../utils/impactReport'


function EstimatedRiskCard({ risk }) {
  const colors = {
    success: 'text-success',
    warning: 'text-warning',
    danger: 'text-danger',
    default: 'text-secondary-text',
  }

  const riskColor =
    colors[risk.variant] || colors.default

  return (
    <div className="rounded-xl border border-divider bg-void p-4">

      <div className="flex flex-wrap items-start justify-between gap-3">

        <div className="flex items-start gap-3">

          <div className="rounded-xl border border-brand/20 bg-brand/10 p-3">
            <ShieldAlert
              size={23}
              className={riskColor}
            />
          </div>

          <div>
            <p className="text-[11px] font-medium text-secondary-text">
              AI-estimated risk level
            </p>

            <h3 className={`mt-2 text-2xl font-semibold ${riskColor}`}>
              {risk.level}
            </h3>
          </div>

        </div>

        <Badge variant={risk.variant}>
          AI assessment
        </Badge>

      </div>

      <p className="mt-4 text-[11px] leading-relaxed text-muted-text">
        This is a qualitative AI estimate, not a
        measured probability of failure or a
        verified safety classification.
      </p>

      {risk.level === 'Unspecified' && (
        <p className="mt-2 text-[11px] leading-relaxed text-secondary-text">
          A clear risk classification could not be
          extracted. Review the complete report below.
        </p>
      )}

    </div>
  )
}


// ----------------------------------------
// Main AI report component
// ----------------------------------------

export default function ImpactReport({ result }) {
  const [expanded, setExpanded] = useState(true)

  const report =
    typeof result?.ai_report === 'string'
      ? result.ai_report.trim()
      : ''

  const sections = useMemo(
    () => parseImpactReport(report),
    [report]
  )

  const risk = useMemo(
    () => extractEstimatedRisk(report),
    [report]
  )

  const recognizedSections = new Set(
    sections
      .filter(section => section.content.trim())
      .map(section => section.title)
  )

  const sectionCount = recognizedSections.size

  const missingSections = REPORT_SECTIONS.filter(
    title => !recognizedSections.has(title)
  )

  const sectionPercentage =
    (sectionCount / REPORT_SECTIONS.length) * 100


  // ----------------------------------------
  // Copy report
  // ----------------------------------------

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(
        formatImpactReport(result)
      )

      toast.success('Impact report copied.')
    } catch {
      toast.error('Unable to copy impact report.')
    }
  }


  // ----------------------------------------
  // Export report
  // ----------------------------------------

  const handleExport = extension => {
    try {
      downloadImpactReport(result, extension)
    } catch {
      toast.error('Unable to export impact report.')
    }
  }


  if (!result) return null


  return (
    <Card className="min-w-0">

      {/* Report header */}

      <div className="flex flex-wrap items-start justify-between gap-4">

        <div className="flex min-w-0 items-start gap-3">

          <div className="shrink-0 rounded-xl border border-brand/25 bg-brand/10 p-3 text-lavender">
            <Sparkles size={24} />
          </div>

          <div className="min-w-0">

            <div className="flex flex-wrap items-center gap-2">

              <h2 className="text-base font-semibold">
                AI Impact Report
              </h2>

              <Badge variant="brand">
                AI generated
              </Badge>

            </div>

            <p className="mt-2 text-xs leading-relaxed text-secondary-text">
              Potential consequences, breaking changes
              and recommended testing strategies.
            </p>

            <p className="mt-2 text-[10px] text-muted-text">
              Powered by Groq · GPT-OSS 120B
            </p>

          </div>

        </div>

        <Button
          size="icon"
          variant="ghost"
          aria-label={
            expanded
              ? 'Collapse AI report'
              : 'Expand AI report'
          }
          aria-expanded={expanded}
          onClick={() =>
            setExpanded(previous => !previous)
          }
        >
          {expanded ? (
            <ChevronUp size={19} />
          ) : (
            <ChevronDown size={19} />
          )}
        </Button>

      </div>


      {/* Report actions */}

      <div className="mt-5 flex flex-wrap gap-2">

        <Button
          size="sm"
          variant="outline"
          icon={Copy}
          disabled={!report}
          onClick={handleCopy}
        >
          Copy report
        </Button>

        <Button
          size="sm"
          variant="outline"
          icon={Download}
          disabled={!report}
          onClick={() => handleExport('md')}
        >
          Export Markdown
        </Button>

        <Button
          size="sm"
          variant="outline"
          icon={FileText}
          disabled={!report}
          onClick={() => handleExport('txt')}
        >
          Export Text
        </Button>

      </div>


      {/* Expanded report content */}

      {expanded && (

        <div className="mt-6 space-y-5 border-t border-divider pt-6">

          {!report ? (

            <Alert
              variant="warning"
              title="AI report unavailable"
            >
              The dependency analysis completed,
              but no AI explanation was returned.

              You can review the structural impact
              results or run the analysis again.
            </Alert>

          ) : (

            <>

              {/* Estimated risk */}

              <EstimatedRiskCard risk={risk} />


              {/* Report section recognition */}

              <div className="rounded-xl border border-divider bg-void p-4">

                <div className="flex flex-wrap items-center justify-between gap-3">

                  <div className="flex items-center gap-2">

                    <ListChecks
                      size={19}
                      className="text-lavender"
                    />

                    <span className="text-xs font-medium">
                      Recognized report sections
                    </span>

                  </div>

                  <Badge
                    variant={
                      sectionCount === REPORT_SECTIONS.length
                        ? 'success'
                        : 'warning'
                    }
                  >
                    {sectionCount} / {REPORT_SECTIONS.length}
                  </Badge>

                </div>


                {/* Section recognition progress */}

                <div className="mt-4 h-2 overflow-hidden rounded-full bg-elevated">

                  <div
                    className="h-full rounded-full bg-brand"
                    style={{
                      width: `${sectionPercentage}%`,
                    }}
                  />

                </div>

                <p className="mt-3 text-[10px] leading-relaxed text-muted-text">
                  Section recognition checks report
                  formatting, not factual accuracy.
                </p>


                {/* Missing sections */}

                {missingSections.length > 0 && (

                  <div className="mt-3">

                    <p className="text-[11px] text-warning">
                      Sections not recognized or empty:
                    </p>

                    <ul className="mt-2 list-disc space-y-1 pl-4 text-[11px] text-secondary-text">

                      {missingSections.map(title => (
                        <li key={title}>
                          {title}
                        </li>
                      ))}

                    </ul>

                  </div>

                )}

              </div>


              {/* Full original Markdown report */}

              <div className="min-w-0 rounded-xl border border-divider bg-void p-4 sm:p-6">

                <MarkdownRenderer
                  content={report}
                />

              </div>


              {/* Report limitations */}

              <div className="flex items-start gap-3 rounded-xl border border-brand/20 bg-brand/5 p-4">

                <Info
                  size={19}
                  className="shrink-0 text-lavender"
                />

                <div>

                  <p className="text-xs font-medium">
                    Review before implementing changes
                  </p>

                  <p className="mt-2 text-[11px] leading-relaxed text-secondary-text">
                    AI-generated recommendations should
                    be validated against the actual
                    repository code. No source files
                    have been modified and no tests
                    have been executed by this simulator.
                  </p>

                </div>

              </div>

            </>

          )}

        </div>

      )}

    </Card>
  )
}
