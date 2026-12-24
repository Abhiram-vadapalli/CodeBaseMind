import { useState } from 'react'

import {
  Plus,
  Search,
  Copy,
  Sparkles,
  ChevronDown,
  ChevronUp,
  ChevronLeft,
  ChevronRight,
  GitBranch,
  RefreshCw,
} from 'lucide-react'

import { toast } from 'sonner'

import {
  Card,
  Button,
  Badge,
  Input,
  Select,
  Alert,
  Modal,
} from '../ui'

import {
  DECISION_STATUSES,
  DECISION_STATUS_VARIANTS,
  calculateDecisionStatistics,
  getAllowedDecisionStatuses,
  formatMemoryDate,
} from '../../utils/memoryUtils'

import DecisionForm from './DecisionForm'


const PAGE_SIZE = 10


function DecisionCard({
  decision,
  busy,
  onChangeStatus,
  onExplainDecision,
}) {

  const [expanded, setExpanded] = useState(false)

  const allowedStatuses =
    getAllowedDecisionStatuses(decision.status)


  const handleCopy = async () => {

    try {

      await navigator.clipboard.writeText([

        `Decision #${decision.decision_id}`,

        decision.title,

        `Status: ${decision.status}`,

        `Source: ${decision.source_type}`,

        decision.description,

        `Rationale: ${decision.rationale || 'Not documented'}`,

        `Reference: ${decision.source_reference || 'None'}`,

      ].join('\n\n'))

      toast.success('Decision copied.')

    } catch {

      toast.error('Unable to copy decision.')

    }

  }


  return (

    <div className="rounded-xl border border-divider bg-void p-4">

      <div className="flex items-start gap-3">

        <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-brand/10 text-lavender">

          <GitBranch size={19} />

        </div>


        <div className="min-w-0 flex-1">

          <div className="flex flex-wrap items-center gap-2">

            <Badge
              variant={
                DECISION_STATUS_VARIANTS[decision.status] ||
                'default'
              }
            >

              {decision.status}

            </Badge>

            <Badge variant="default">

              {decision.source_type?.replaceAll('_', ' ')}

            </Badge>

            <span className="text-[10px] text-muted-text">

              #{decision.decision_id}

            </span>

          </div>


          <h3 className="mt-3 break-words text-sm font-semibold">

            {decision.title}

          </h3>


          <p className="mt-2 whitespace-pre-wrap break-words text-xs leading-relaxed text-secondary-text">

            {expanded
              ? decision.description
              : decision.description.length > 250
                ? `${decision.description.slice(0, 250)}...`
                : decision.description}

          </p>


          <p className="mt-3 text-[10px] text-muted-text">

            Created: {formatMemoryDate(decision.created_at)}

          </p>

        </div>


        <div className="flex shrink-0 gap-1">

          {onExplainDecision && (

            <Button
              size="icon"
              variant="ghost"
              title="Explain decision with AI"
              aria-label="Explain decision with AI"
              disabled={busy}
              onClick={() => onExplainDecision(decision)}
            >

              <Sparkles size={16} />

            </Button>

          )}


          <Button
            size="icon"
            variant="ghost"
            title="Copy decision"
            aria-label="Copy decision"
            onClick={handleCopy}
          >

            <Copy size={15} />

          </Button>

        </div>

      </div>


      <Button
        size="sm"
        variant="ghost"
        className="mt-3"
        aria-expanded={expanded}
        onClick={() =>
          setExpanded(previous => !previous)
        }
      >

        {expanded
          ? <ChevronUp size={15} />
          : <ChevronDown size={15} />}

        {expanded ? 'Hide details' : 'View details'}

      </Button>


      {expanded && (

        <div className="mt-3 space-y-4 border-t border-divider pt-4">

          <div>

            <h4 className="text-xs font-medium">

              Decision rationale

            </h4>

            <p className="mt-2 whitespace-pre-wrap break-words text-xs leading-relaxed text-secondary-text">

              {decision.rationale || 'No rationale documented.'}

            </p>

          </div>


          <div>

            <h4 className="text-xs font-medium">

              Supporting reference

            </h4>

            <p className="mt-2 break-all font-mono text-[11px] text-secondary-text">

              {decision.source_reference || 'No reference provided.'}

            </p>

          </div>


          <p className="text-[10px] text-muted-text">

            Last updated: {formatMemoryDate(decision.updated_at)}

          </p>

        </div>

      )}


      <div className="mt-4 flex flex-wrap items-center gap-2 border-t border-divider pt-3">

        {allowedStatuses.length > 0 ? (

          <>

            <span className="mr-1 text-[11px] text-muted-text">

              Change status:

            </span>

            {allowedStatuses.map(status => (

              <Button
                key={status}
                size="sm"
                variant={
                  status === 'rejected' ||
                  status === 'deprecated'
                    ? 'danger'
                    : 'outline'
                }
                disabled={busy}
                onClick={() =>
                  onChangeStatus(decision, status)
                }
              >

                {status === 'accepted'
                  ? 'Accept'
                  : status === 'rejected'
                    ? 'Reject'
                    : status === 'superseded'
                      ? 'Supersede'
                      : 'Deprecate'}

              </Button>

            ))}

          </>

        ) : (

          <p className="text-[11px] text-muted-text">

            Final lifecycle state. No further transitions allowed.

          </p>

        )}

      </div>

    </div>

  )

}


export default function DecisionTracker({
  memory,
  onExplainDecision,
}) {

  const {

    decisions,

    busy,

    creatingDecision,

    updatingDecision,

    loadingDecisions,

    decisionQuery,

    decisionStatusFilter,

    decisionResultsLimited,

    createDecision,

    updateDecisionStatus,

    loadDecisions,

    searchDecisions,

  } = memory


  const [showForm, setShowForm] = useState(false)

  const [query, setQuery] = useState(decisionQuery || '')

  const [page, setPage] = useState(0)

  const [pendingTransition, setPendingTransition] =
    useState(null)


  const statistics =
    calculateDecisionStatistics(decisions)


  const totalPages = Math.max(
    1,
    Math.ceil(decisions.length / PAGE_SIZE)
  )

  const currentPage = Math.min(page, totalPages - 1)

  const visibleDecisions = decisions.slice(
    currentPage * PAGE_SIZE,
    (currentPage + 1) * PAGE_SIZE
  )


  const handleSearch = async event => {

    event.preventDefault()

    if (busy) return

    setPage(0)

    await searchDecisions(query)

  }


  const handleFilter = async status => {

    setQuery('')

    setPage(0)

    await loadDecisions(status || null)

  }


  const handleConfirmTransition = async () => {

    if (!pendingTransition || busy) return

    const result = await updateDecisionStatus(

      pendingTransition.decision,

      pendingTransition.status

    )

    if (result?.updatedDecision) {

      setPendingTransition(null)

    }

  }


  return (

    <section className="space-y-5">

      <Card>

        <div className="flex flex-wrap items-center justify-between gap-3">

          <div>

            <h2 className="text-sm font-semibold">

              Development decisions

            </h2>

            <p className="mt-1 text-xs text-secondary-text">

              Preserve technical choices and architectural rationale.

            </p>

          </div>


          <Button
            icon={Plus}
            disabled={busy || showForm}
            onClick={() => setShowForm(true)}
          >

            New decision

          </Button>

        </div>


        <div className="mt-5 grid grid-cols-2 gap-3 sm:grid-cols-3 xl:grid-cols-6">

          {['total', ...DECISION_STATUSES].map(status => (

            <div
              key={status}
              className="rounded-xl border border-divider bg-void p-3"
            >

              <p className="text-xl font-semibold tabular-nums">

                {statistics[status]}

              </p>

              <p className="mt-1 text-[11px] capitalize text-secondary-text">

                {status === 'total' ? 'Returned' : status}

              </p>

            </div>

          ))}

        </div>


        <p className="mt-3 text-[10px] text-muted-text">

          Counts reflect the currently returned decision records.

        </p>

      </Card>


      {showForm && (

        <DecisionForm
          busy={busy}
          creating={creatingDecision}
          onCreate={async input => {

            const result = await createDecision(input)

            if (result?.createdDecision) {

              setPage(0)

              setQuery('')

            }

            return result

          }}
          onCancel={() => setShowForm(false)}
        />

      )}


      <Card>

        <form
          className="flex flex-wrap items-center gap-2"
          onSubmit={handleSearch}
        >

          <div className="min-w-[180px] flex-1">

            <Input
              icon={Search}
              placeholder="Search decisions..."
              value={query}
              maxLength={500}
              disabled={busy}
              onChange={event =>
                setQuery(event.target.value)
              }
            />

          </div>


          <Button
            type="submit"
            variant="outline"
            disabled={busy}
          >

            Search

          </Button>


          <Button
            variant="ghost"
            icon={RefreshCw}
            disabled={busy}
            onClick={() => void handleFilter('')}
          >

            Reset

          </Button>

        </form>


        <div className="mt-3 max-w-[220px]">

          <Select
            label="Filter by status"
            value={decisionStatusFilter || ''}
            disabled={busy}
            options={[

              { value: '', label: 'All statuses' },

              ...DECISION_STATUSES.map(status => ({

                value: status,

                label: status,

              })),

            ]}
            onChange={event =>
              void handleFilter(event.target.value)
            }
          />

        </div>


        {decisionQuery && (

          <p className="mt-3 text-xs text-secondary-text">

            Search results for: {decisionQuery}

          </p>

        )}


        {decisionResultsLimited && (

          <Alert
            className="mt-4"
            variant="warning"
            title="Limited decision results"
          >

            The returned list may not include every stored
            decision. Refresh or use a narrower search.

          </Alert>

        )}


        <div className="mt-5 space-y-3">

          {visibleDecisions.map(decision => (

            <DecisionCard
              key={decision.decision_id}
              decision={decision}
              busy={busy}
              onExplainDecision={onExplainDecision}
              onChangeStatus={(item, status) =>

                setPendingTransition({
                  decision: item,
                  status,
                })

              }
            />

          ))}


          {!visibleDecisions.length && (

            <div className="py-12 text-center">

              <GitBranch
                size={32}
                className="mx-auto text-muted-text"
              />

              <p className="mt-3 text-sm text-secondary-text">

                {loadingDecisions
                  ? 'Loading decisions...'
                  : 'No matching development decisions.'}

              </p>

            </div>

          )}

        </div>


        <div className="mt-5 flex items-center justify-between gap-3">

          <p className="text-[11px] text-muted-text">

            {decisions.length} returned decisions

          </p>


          <div className="flex items-center gap-2">

            <Button
              size="icon"
              variant="outline"
              aria-label="Previous page"
              disabled={currentPage === 0}
              onClick={() =>
                setPage(currentPage - 1)
              }
            >

              <ChevronLeft size={16} />

            </Button>


            <span className="text-xs">

              {currentPage + 1} / {totalPages}

            </span>


            <Button
              size="icon"
              variant="outline"
              aria-label="Next page"
              disabled={currentPage >= totalPages - 1}
              onClick={() =>
                setPage(currentPage + 1)
              }
            >

              <ChevronRight size={16} />

            </Button>

          </div>

        </div>

      </Card>


      <Modal
        open={Boolean(pendingTransition)}
        title="Confirm decision status change"
        onClose={() => {

          if (!busy) setPendingTransition(null)

        }}
        footer={

          <div className="flex justify-end gap-2">

            <Button
              variant="outline"
              disabled={busy}
              onClick={() => setPendingTransition(null)}
            >

              Cancel

            </Button>

            <Button
              loading={updatingDecision}
              disabled={busy}
              onClick={() =>
                void handleConfirmTransition()
              }
            >

              Confirm change

            </Button>

          </div>

        }
      >

        {pendingTransition && (

          <div className="space-y-4">

            <p className="break-words text-sm font-medium">

              {pendingTransition.decision.title}

            </p>


            <div className="flex flex-wrap items-center gap-3">

              <Badge
                variant={
                  DECISION_STATUS_VARIANTS[
                    pendingTransition.decision.status
                  ]
                }
              >

                {pendingTransition.decision.status}

              </Badge>

              <span className="text-secondary-text">→</span>

              <Badge
                variant={
                  DECISION_STATUS_VARIANTS[
                    pendingTransition.status
                  ]
                }
              >

                {pendingTransition.status}

              </Badge>

            </div>


            <Alert
              variant="warning"
              title="Permanent lifecycle transition"
            >

              This status transition cannot be reversed
              through the current decision lifecycle.

            </Alert>

          </div>

        )}

      </Modal>

    </section>

  )

}