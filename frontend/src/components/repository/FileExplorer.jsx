
import {
  useState,
  useMemo,
} from 'react'

import {
  Folder,
  FolderOpen,
  FileCode2,
  FileText,
  FileJson,
  FileSpreadsheet,
  ChevronRight,
  ChevronDown,
  Search,
  Copy,
  ListTree,
  ChevronsDown,
  ChevronsUp,
  X,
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
  buildFileTree,
  getFileLanguage,
  formatBytes,
} from '../../utils/repositoryAnalytics'


function getFileIcon(language) {

  if (
    ['CSV', 'Excel'].includes(language)
  ) {
    return FileSpreadsheet
  }

  if (
    ['JSON', 'YAML'].includes(language)
  ) {
    return FileJson
  }

  if (
    ['Markdown', 'Text', 'Other'].includes(language)
  ) {
    return FileText
  }

  return FileCode2
}


function getLanguageColor(language) {

  const colors = {

    Python: '#60a5fa',

    JavaScript: '#fbbf24',

    TypeScript: '#60a5fa',

    'Jupyter Notebook': '#fb923c',

    HTML: '#fb923c',

    CSS: '#818cf8',

    JSON: '#fbbf24',

    Markdown: '#a2a2b7',

    CSV: '#57d6ad',

    Excel: '#57d6ad',

    SQL: '#22d3ee',

  }

  return colors[language] || '#b6a1ff'
}


function collectDirectoryIds(nodes) {

  const ids = []

  for (const node of nodes) {

    if (node.type === 'directory') {

      ids.push(node.id)

      ids.push(
        ...collectDirectoryIds(node.children)
      )

    }

  }

  return ids
}


// ----------------------------------------
// Recursive tree item
// ----------------------------------------

function TreeItem({

  node,

  depth = 0,

  expanded,

  onToggle,

  selectedPath,

  onSelect,

}) {

  const isDirectory =
    node.type === 'directory'

  const isExpanded =
    expanded.has(node.id)

  const isSelected =
    !isDirectory && selectedPath === node.path


  const Icon = isDirectory

    ? isExpanded
      ? FolderOpen
      : Folder

    : getFileIcon(node.language)


  return (

    <div>

      <button
        type="button"
        onClick={() => {

          if (isDirectory) {

            onToggle(node.id)

          } else {

            onSelect(node)

          }

        }}
        title={node.path || node.name}
        aria-expanded={
          isDirectory
            ? isExpanded
            : undefined
        }
        aria-pressed={
          !isDirectory
            ? isSelected
            : undefined
        }
        className={`flex w-full items-center gap-2 rounded-lg py-2 pr-3 text-left transition-colors ${
          isSelected
            ? 'bg-brand/15 text-lavender'
            : 'text-secondary-text hover:bg-elevated hover:text-primary-text'
        }`}
        style={{
          paddingLeft: `${10 + depth * 16}px`,
        }}
      >

        {isDirectory ? (

          isExpanded ? (

            <ChevronDown
              size={13}
              className="shrink-0"
            />

          ) : (

            <ChevronRight
              size={13}
              className="shrink-0"
            />

          )

        ) : (

          <span className="w-[13px] shrink-0" />

        )}


        <Icon
          size={16}
          className="shrink-0"
          style={{
            color: isDirectory
              ? '#fbbf24'
              : getLanguageColor(node.language),
          }}
        />


        <span className="min-w-0 flex-1 truncate text-xs">

          {node.name}

        </span>


        {isDirectory && (

          <span className="text-[10px] text-muted-text">

            {node.children.length}

          </span>

        )}


        {!isDirectory && (

          <span className="hidden shrink-0 text-[10px] text-muted-text sm:inline">

            {formatBytes(node.size)}

          </span>

        )}

      </button>


      {isDirectory && isExpanded && (

        <div>

          {node.children.map((child) => (

            <TreeItem
              key={child.id}
              node={child}
              depth={depth + 1}
              expanded={expanded}
              onToggle={onToggle}
              selectedPath={selectedPath}
              onSelect={onSelect}
            />

          ))}

        </div>

      )}

    </div>

  )
}


// ----------------------------------------
// File metadata panel
// ----------------------------------------

function FileDetails({ file, onClose }) {

  const Icon = getFileIcon(file.language)


  const handleCopyPath = async () => {

    try {

      await navigator.clipboard.writeText(
        file.path
      )

      toast.success('File path copied.')

    } catch {

      toast.error('Unable to copy file path.')

    }

  }


  return (

    <div className="mt-4 rounded-xl border border-brand/20 bg-brand/5 p-4">

      <div className="flex items-start justify-between gap-3">

        <div className="flex min-w-0 items-start gap-3">

          <div className="rounded-lg bg-brand/10 p-2.5 text-lavender">

            <Icon size={21} />

          </div>


          <div className="min-w-0">

            <p className="break-all text-sm font-medium">

              {file.name}

            </p>

            <p className="mt-1 text-[11px] text-muted-text">

              File information

            </p>

          </div>

        </div>


        <button
          type="button"
          aria-label="Close file details"
          onClick={onClose}
          className="text-muted-text hover:text-primary-text"
        >

          <X size={16} />

        </button>

      </div>


      <div className="mt-4 space-y-3">

        <div className="flex items-center justify-between gap-2">

          <span className="text-xs text-secondary-text">
            Language / type
          </span>

          <Badge variant="brand">
            {file.language}
          </Badge>

        </div>


        <div className="flex items-center justify-between gap-2">

          <span className="text-xs text-secondary-text">
            File size
          </span>

          <span className="text-xs font-medium">
            {formatBytes(file.size)}
          </span>

        </div>


        <div>

          <div className="mb-2 flex items-center justify-between">

            <span className="text-xs text-secondary-text">
              Relative path
            </span>

            <button
              type="button"
              onClick={handleCopyPath}
              aria-label="Copy file path"
              className="text-muted-text hover:text-lavender"
            >

              <Copy size={14} />

            </button>

          </div>


          <p className="break-all rounded-lg border border-divider bg-void p-3 font-mono text-[11px] text-secondary-text">

            {file.path}

          </p>

        </div>

      </div>


      <p className="mt-4 text-[10px] leading-relaxed text-muted-text">

        This explorer displays file metadata.
        Source file contents are not loaded by this endpoint.

      </p>

    </div>

  )
}


// ----------------------------------------
// Main file explorer
// ----------------------------------------

export default function FileExplorer({

  files = [],

  loading = false,

  error = null,

}) {

  const [search, setSearch] =
    useState('')

  const [language, setLanguage] =
    useState('all')

  const [expanded, setExpanded] =
    useState(new Set())

  const [selectedPath, setSelectedPath] =
    useState(null)


  const languages = useMemo(() => (

    [...new Set(
      files.map(getFileLanguage)
    )].sort()

  ), [files])


  const filteredFiles = useMemo(() => {

    const query = search.trim().toLowerCase()

    return files.filter((file) => {

      const fileLanguage = getFileLanguage(file)

      const matchesLanguage =

        language === 'all' ||

        fileLanguage === language


      const matchesSearch =

        !query ||

        String(file.file_path || '')
          .toLowerCase()
          .includes(query) ||

        fileLanguage
          .toLowerCase()
          .includes(query)


      return matchesLanguage && matchesSearch

    })

  }, [files, search, language])


  const tree = useMemo(() => (

    buildFileTree(filteredFiles)

  ), [filteredFiles])


  const allDirectoryIds = useMemo(() => (

    collectDirectoryIds(tree)

  ), [tree])


  const isFiltering =

    Boolean(search.trim()) ||

    language !== 'all'


  const visibleExpanded = useMemo(() => (

    isFiltering

      ? new Set(allDirectoryIds)

      : expanded

  ), [isFiltering, allDirectoryIds, expanded])


  const selectedFile = useMemo(() => {

    const file = filteredFiles.find(
      (item) =>
        String(item.file_path || '')
          .replace(/\\/g, '/') === selectedPath
    )

    if (!file) return null


    const path = String(file.file_path)
      .replace(/\\/g, '/')


    return {

      name: path.split('/').pop(),

      path,

      language: getFileLanguage(file),

      size: file.file_size,

    }

  }, [filteredFiles, selectedPath])


  const toggleDirectory = (directoryId) => {

    // Search results remain expanded while filtering.

    if (isFiltering) return


    setExpanded((previous) => {

      const next = new Set(previous)

      if (next.has(directoryId)) {

        next.delete(directoryId)

      } else {

        next.add(directoryId)

      }

      return next

    })

  }


  const clearFilters = () => {

    setSearch('')

    setLanguage('all')

  }


  return (

    <Card className="min-w-0">

      <div className="flex items-center justify-between gap-3">

        <div>

          <h2 className="text-base font-semibold">
            File explorer
          </h2>

          <p className="mt-1 text-xs text-muted-text">
            Browse repository files and directories
          </p>

        </div>


        <div className="rounded-xl bg-brand/10 p-3 text-lavender">

          <ListTree size={22} />

        </div>

      </div>


      {/* Search and filters */}

      <div className="mt-5 space-y-3">

        <Input
          icon={Search}
          value={search}
          onChange={(event) =>
            setSearch(event.target.value)
          }
          placeholder="Search files or paths..."
          aria-label="Search repository files"
          disabled={loading}
        />


        <Select
          value={language}
          onChange={(event) =>
            setLanguage(event.target.value)
          }
          options={[

            {
              value: 'all',
              label: 'All languages and file types',
            },

            ...languages.map((item) => ({

              value: item,

              label: item,

            })),

          ]}
          aria-label="Filter file types"
          disabled={loading}
        />

      </div>


      {/* Tree toolbar */}

      <div className="my-4 flex flex-wrap items-center justify-between gap-2">

        <span className="text-[11px] text-muted-text">

          {filteredFiles.length} of {files.length} files

        </span>


        <div className="flex items-center gap-1">

          {isFiltering && (

            <Button
              size="sm"
              variant="ghost"
              onClick={clearFilters}
            >

              Clear

            </Button>

          )}


          <Button
            size="icon"
            variant="ghost"
            title="Expand all folders"
            aria-label="Expand all folders"
            disabled={loading || isFiltering}
            onClick={() =>
              setExpanded(
                new Set(allDirectoryIds)
              )
            }
          >

            <ChevronsDown size={16} />

          </Button>


          <Button
            size="icon"
            variant="ghost"
            title="Collapse all folders"
            aria-label="Collapse all folders"
            disabled={loading || isFiltering}
            onClick={() =>
              setExpanded(new Set())
            }
          >

            <ChevronsUp size={16} />

          </Button>

        </div>

      </div>


      {isFiltering && (

        <p className="mb-3 text-[10px] text-muted-text">

          Matching folders are automatically expanded.

        </p>

      )}


      {/* File tree */}

      <div className="max-h-[440px] min-h-48 overflow-auto rounded-xl border border-divider bg-void p-2">

        {loading ? (

          <div className="space-y-3 p-3">

            {Array.from({ length: 7 }).map(
              (_, index) => (

                <div
                  key={index}
                  className="h-5 animate-pulse rounded bg-elevated"
                  style={{
                    width: `${65 + (index % 3) * 10}%`,
                  }}
                />

              )
            )}

          </div>

        ) : error ? (

          <div className="flex min-h-44 items-center justify-center p-4 text-center text-xs text-muted-text">

            Unable to load repository files.

          </div>

        ) : tree.length === 0 ? (

          <div className="flex min-h-44 flex-col items-center justify-center gap-3 p-4">

            <FolderOpen
              size={30}
              className="text-muted-text"
            />

            <p className="text-xs text-secondary-text">

              {isFiltering
                ? 'No matching files'
                : 'No files available'}

            </p>


            {isFiltering && (

              <Button
                size="sm"
                variant="ghost"
                onClick={clearFilters}
              >

                Clear filters

              </Button>

            )}

          </div>

        ) : (

          tree.map((node) => (

            <TreeItem
              key={node.id}
              node={node}
              expanded={visibleExpanded}
              onToggle={toggleDirectory}
              selectedPath={selectedPath}
              onSelect={(file) =>
                setSelectedPath(file.path)
              }
            />

          ))

        )}

      </div>


      {!loading && !error && selectedFile && (

        <FileDetails
          file={selectedFile}
          onClose={() => setSelectedPath(null)}
        />

      )}

    </Card>

  )

}
