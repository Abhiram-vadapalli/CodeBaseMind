
import {
  Search,
  ListFilter,
} from 'lucide-react'

import {
  Input,
  Select,
  Button,
} from '../ui'


export default function RepositoryFilters({
  search,
  setSearch,
  source,
  setSource,
  status,
  setStatus,
  resultCount,
}) {

  const hasFilters =
    Boolean(search) ||
    source !== 'all' ||
    status !== 'all'


  const clearFilters = () => {

    setSearch('')
    setSource('all')
    setStatus('all')

  }


  return (

    <div className="space-y-3">

      <div className="grid gap-3 md:grid-cols-[minmax(0,1fr)_150px_160px]">

        <Input
          icon={Search}
          placeholder="Search repositories..."
          aria-label="Search repositories"
          value={search}
          onChange={(event) =>
            setSearch(event.target.value)
          }
        />


        <Select
          aria-label="Repository source"
          value={source}
          onChange={(event) =>
            setSource(event.target.value)
          }
          options={[
            {
              value: 'all',
              label: 'All sources',
            },
            {
              value: 'github',
              label: 'GitHub',
            },
            {
              value: 'zip',
              label: 'ZIP archive',
            },
          ]}
        />


        <Select
          aria-label="Repository status"
          value={status}
          onChange={(event) =>
            setStatus(event.target.value)
          }
          options={[
            {
              value: 'all',
              label: 'All statuses',
            },
            {
              value: 'ready',
              label: 'RAG ready',
            },
            {
              value: 'pending',
              label: 'Pending',
            },
            {
              value: 'error',
              label: 'Errors',
            },
          ]}
        />

      </div>


      <div className="flex items-center justify-between gap-3">

        <div className="flex items-center gap-2 text-xs text-muted-text">

          <ListFilter size={14} />

          {resultCount} repositories found

        </div>

        {hasFilters && (

          <Button
            variant="ghost"
            size="sm"
            onClick={clearFilters}
          >
            Clear filters
          </Button>

        )}

      </div>

    </div>

  )

}
