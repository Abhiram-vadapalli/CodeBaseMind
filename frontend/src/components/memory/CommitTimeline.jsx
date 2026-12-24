import {
  useState,
  useMemo,
} from 'react'

import {
  GitCommit,
  User,
  CalendarDays,
  ChevronDown,
  ChevronUp,
  ChevronLeft,
  ChevronRight,
  Search,
  Copy,
  FileCode2,
  Sparkles,
} from 'lucide-react'

import { toast } from 'sonner'

import {
  Card,
  Badge,
  Button,
  Input,
  Select,
} from '../ui'

import {
  formatMemoryDate,
} from '../../utils/memoryUtils'


const PAGE_SIZE = 15


function getChangeVariant(changeType) {

  const type = String(changeType || '').toLowerCase()

  if (['a', 'added', 'add'].includes(type)) {

    return 'success'

  }

  if (['d', 'deleted', 'delete'].includes(type)) {

    return 'danger'

  }

  if (['m', 'modified', 'modify'].includes(type)) {

    return 'info'

  }

  return 'default'

}


function CommitCard({
  commit,
  onExplainCommit,
}) {

  const [expanded, setExpanded] = useState(false)

  const changes = Array.isArray(commit.file_changes)
    ? commit.file_changes
    : []


  const handleCopy = async () => {

    try {

      await navigator.clipboard.writeText(
        commit.commit_hash
      )

      toast.success('Commit hash copied.')

    } catch {

      toast.error('Unable to copy commit hash.')

    }

  }


  return (

    <div className="relative min-w-0 rounded-xl border border-divider bg-void p-4">

      <div className="flex items-start gap-3">

        <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-brand/10 text-lavender">

          <GitCommit size={20} />

        </div>


        <div className="min-w-0 flex-1">

          <div className="flex flex-wrap items-center gap-2">

            <Badge variant="brand">

              {commit.short_hash ||
                commit.commit_hash?.slice(0, 7)}

            </Badge>

            <Badge variant="default">

              {commit.total_changed_files ?? changes.length} files

            </Badge>

          </div>


          <p className="mt-3 whitespace-pre-wrap break-words text-sm font-medium">

            {commit.message || 'No commit message'}

          </p>


          <div className="mt-3 flex flex-wrap items-center gap-x-4 gap-y-2 text-[11px] text-secondary-text">

            <span className="flex items-center gap-1.5">

              <User size={13} />

              {commit.author_name || 'Unknown author'}

            </span>

            <span className="flex items-center gap-1.5">

              <CalendarDays size={13} />

              {formatMemoryDate(commit.commit_date)}

            </span>

          </div>


          <div className="mt-3 flex flex-wrap gap-3 font-mono text-xs">

            <span className="text-success">

              +{commit.total_insertions ?? '—'}

            </span>

            <span className="text-danger">

              -{commit.total_deletions ?? '—'}

            </span>

          </div>

        </div>


        <div className="flex shrink-0 items-center gap-1">

          {onExplainCommit && (

            <Button
              size="icon"
              variant="ghost"
              title="Explain commit with AI"
              aria-label="Explain commit with AI"
              onClick={() => onExplainCommit(commit)}
            >

              <Sparkles size={16} />

            </Button>

          )}

          <Button
            size="icon"
            variant="ghost"
            title="Copy commit hash"
            aria-label="Copy commit hash"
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

        {expanded
          ? 'Hide changed files'
          : 'View changed files'}

      </Button>


      {expanded && (

        <div className="mt-3 space-y-2 border-t border-divider pt-3">

          {changes.map((change, index) => (

            <div
              key={`${change.file_path}-${index}`}
              className="flex min-w-0 items-start gap-2 rounded-lg border border-divider bg-panel p-3"
            >

              <FileCode2
                size={15}
                className="shrink-0 text-lavender"
              />


              <div className="min-w-0 flex-1">

                <p className="break-all font-mono text-[11px]">

                  {change.file_path}

                </p>

                {change.old_path &&
                  change.old_path !== change.file_path && (

                    <p className="mt-1 break-all text-[10px] text-muted-text">

                      Previous: {change.old_path}

                    </p>

                  )}

                <div className="mt-2 flex gap-3 font-mono text-[10px]">

                  <span className="text-success">

                    +{change.insertions ?? '—'}

                  </span>

                  <span className="text-danger">

                    -{change.deletions ?? '—'}

                  </span>

                </div>

              </div>


              <Badge
                variant={getChangeVariant(change.change_type)}
              >

                {change.change_type || 'Unknown'}

              </Badge>

            </div>

          ))}


          {changes.length === 0 && (

            <p className="py-4 text-center text-xs text-muted-text">

              No file change details were returned.

            </p>

          )}

        </div>

      )}

    </div>

  )

}


export default function CommitTimeline({
  history,
  onExplainCommit,
}) {

  const [search, setSearch] = useState('')

  const [author, setAuthor] = useState('')

  const [page, setPage] = useState(0)

  const commits = history?.commits || []


  const authors = useMemo(() => {

    return [...new Set(

      commits
        .map(commit => commit.author_name)
        .filter(Boolean)

    )].sort()

  }, [commits])


  const filteredCommits = useMemo(() => {

    const query = search.trim().toLowerCase()

    return commits.filter(commit => {

      if (
        author &&
        commit.author_name !== author
      ) {

        return false

      }

      const searchableText = [

        commit.commit_hash,

        commit.short_hash,

        commit.message,

        commit.author_name,

        ...(commit.file_changes || []).map(
          change => change.file_path
        ),

      ]

        .filter(Boolean)

        .join(' ')

        .toLowerCase()

      return searchableText.includes(query)

    })

  }, [commits, search, author])


  const totalPages = Math.max(

    1,

    Math.ceil(filteredCommits.length / PAGE_SIZE)

  )

  const currentPage = Math.min(page, totalPages - 1)

  const visibleCommits = filteredCommits.slice(

    currentPage * PAGE_SIZE,

    (currentPage + 1) * PAGE_SIZE

  )


  return (

    <Card className="min-w-0">

      <div className="flex flex-wrap items-center justify-between gap-3">

        <div>

          <h2 className="text-sm font-semibold">

            Commit timeline

          </h2>

          <p className="mt-1 text-xs text-secondary-text">

            Explore stored repository changes.

          </p>

        </div>

        <Badge variant="brand">

          {commits.length} commits

        </Badge>

      </div>


      <div className="mt-5 grid gap-3 sm:grid-cols-[minmax(0,1fr)_200px]">

        <Input
          icon={Search}
          placeholder="Search commits, messages or files..."
          value={search}
          onChange={event => {

            setSearch(event.target.value)

            setPage(0)

          }}
        />


        <Select
          value={author}
          options={[

            { value: '', label: 'All contributors' },

            ...authors.map(name => ({

              value: name,

              label: name,

            })),

          ]}
          onChange={event => {

            setAuthor(event.target.value)

            setPage(0)

          }}
        />

      </div>


      <div className="mt-5 space-y-3">

        {visibleCommits.map(commit => (

          <CommitCard
            key={commit.commit_hash}
            commit={commit}
            onExplainCommit={onExplainCommit}
          />

        ))}


        {visibleCommits.length === 0 && (

          <div className="py-12 text-center">

            <GitCommit
              size={32}
              className="mx-auto text-muted-text"
            />

            <p className="mt-3 text-xs text-secondary-text">

              No matching commits found.

            </p>

          </div>

        )}

      </div>


      <div className="mt-5 flex flex-wrap items-center justify-between gap-3">

        <p className="text-[11px] text-muted-text">

          {filteredCommits.length} matching commits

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


          <span className="text-xs tabular-nums">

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

  )

}