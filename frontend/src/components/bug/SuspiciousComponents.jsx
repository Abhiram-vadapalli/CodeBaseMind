import {
  useState,
  useMemo,
} from 'react'

import {
  FileCode2,
  Search,
  Copy,
  Sparkles,
  Focus
} from 'lucide-react'

import { toast } from 'sonner'

import {
  Card,
  Badge,
  Button,
  Input,
} from '../ui'


export default function SuspiciousComponents({
  analytics,
  onExplainFile,
  onViewFile,
}) {

  const [search, setSearch] = useState('')

  const [showAll, setShowAll] = useState(false)

  const filteredFiles = useMemo(() => {

    const query = search.trim().toLowerCase()

    return analytics.files.filter(file =>
      file.filePath.toLowerCase().includes(query)
    )

  }, [analytics.files, search])

  const visibleFiles = showAll
    ? filteredFiles
    : filteredFiles.slice(0, 10)


  const handleCopy = async path => {

    try {

      await navigator.clipboard.writeText(path)

      toast.success('File path copied.')

    } catch {

      toast.error('Unable to copy file path.')

    }

  }


  return (

    <Card className="min-w-0">

      <div className="flex flex-wrap items-center justify-between gap-3">

        <div>

          <h2 className="text-sm font-semibold">
            Relevant components
          </h2>

          <p className="mt-1 text-xs text-secondary-text">
            Files identified for further investigation.
          </p>

        </div>

        <Badge variant="brand">
          {analytics.totalFiles} files
        </Badge>

      </div>


      <Input
        icon={Search}
        className="mt-4"
        placeholder="Search relevant files..."
        value={search}
        onChange={event => {
          setSearch(event.target.value)
          setShowAll(false)
        }}
      />


      <div className="mt-4 space-y-2">

        {visibleFiles.map(file => (

          <div
            key={file.filePath}
            className="flex min-w-0 items-start gap-3 rounded-xl border border-divider bg-void p-3"
          >

            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-brand/10 text-lavender">

              <FileCode2 size={19} />

            </div>


            <div className="min-w-0 flex-1">

              <p className="break-all text-xs font-semibold">
                {file.name}
              </p>

              <p className="mt-1 break-all font-mono text-[10px] text-secondary-text">
                {file.filePath}
              </p>

              <div className="mt-3 flex flex-wrap gap-2">

                <Badge variant="default">
                  {file.sourceCount} source references
                </Badge>

                {file.retrievalMethods.map(method => (

                  <Badge
                    key={method}
                    variant="info"
                  >
                    {method}
                  </Badge>

                ))}

              </div>

            </div>


            <div className="flex shrink-0 items-center gap-1">

                {onViewFile && (

  <Button
    size="icon"
    variant="ghost"
    title="Locate file in dependency graph"
    aria-label={`Locate ${file.name} in dependency graph`}
    onClick={() =>
      onViewFile(file.filePath)
    }
  >

    <Focus size={16} />

  </Button>

)}

              {onExplainFile && (

                <Button
                  size="icon"
                  variant="ghost"
                  title="Investigate file with AI"
                  aria-label="Investigate file with AI"
                  onClick={() =>
                    onExplainFile(file.filePath)
                  }
                >
                  <Sparkles size={16} />
                </Button>

              )}

              <Button
                size="icon"
                variant="ghost"
                title="Copy file path"
                aria-label="Copy file path"
                onClick={() =>
                  handleCopy(file.filePath)
                }
              >
                <Copy size={15} />
              </Button>

            </div>

          </div>

        ))}


        {visibleFiles.length === 0 && (

          <p className="py-8 text-center text-xs text-muted-text">
            No matching relevant files.
          </p>

        )}

      </div>


      {filteredFiles.length > 10 && (

        <Button
          size="sm"
          variant="outline"
          className="mt-4"
          onClick={() =>
            setShowAll(previous => !previous)
          }
        >

          {showAll
            ? 'Show fewer files'
            : `Show all ${filteredFiles.length} files`}

        </Button>

      )}


      <p className="mt-4 text-[10px] leading-relaxed text-muted-text">
        Files are ordered by retrieved source count,
        not by probability of containing the root cause.
        Relevance does not establish that a file is faulty.
      </p>

    </Card>

  )

}