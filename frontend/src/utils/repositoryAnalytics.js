
const LANGUAGE_MAP = {
  py: 'Python',
  ipynb: 'Jupyter Notebook',

  js: 'JavaScript',
  jsx: 'JavaScript',

  ts: 'TypeScript',
  tsx: 'TypeScript',

  java: 'Java',
  c: 'C',
  cpp: 'C++',
  cs: 'C#',

  html: 'HTML',
  css: 'CSS',
  scss: 'SCSS',

  sql: 'SQL',
  go: 'Go',
  rs: 'Rust',
  php: 'PHP',

  json: 'JSON',
  yaml: 'YAML',
  yml: 'YAML',

  md: 'Markdown',
  txt: 'Text',

  csv: 'CSV',
  xlsx: 'Excel',

  sh: 'Shell',
  ps1: 'PowerShell',
}


// ----------------------------------------
// File language detection
// ----------------------------------------

export function getFileLanguage(file) {

  const path = String(file.file_path || '')

  const filename = path.split(/[\\/]/).pop()

  const extension = filename.includes('.')
    ? filename.split('.').pop().toLowerCase()
    : ''

  if (LANGUAGE_MAP[extension]) {
    return LANGUAGE_MAP[extension]
  }

  if (filename.toLowerCase() === 'dockerfile') {
    return 'Dockerfile'
  }

  const language = String(
    file.language || ''
  ).trim()

  if (
    language &&
    !['unknown', 'other', 'unsupported'].includes(
      language.toLowerCase()
    )
  ) {
    return language.charAt(0).toUpperCase()
      + language.slice(1)
  }

  return 'Other'
}


// ----------------------------------------
// File size formatting
// ----------------------------------------

export function formatBytes(bytes) {

  if (
    bytes === null ||
    bytes === undefined ||
    bytes === ''
  ) {
    return 'Unknown'
  }

  const value = Number(bytes)

  if (!Number.isFinite(value) || value < 0) {
    return 'Unknown'
  }

  if (value === 0) {
    return '0 B'
  }

  const units = [
    'B',
    'KB',
    'MB',
    'GB',
    'TB',
  ]

  const index = Math.min(
    Math.max(
      0,
      Math.floor(
        Math.log(value) / Math.log(1024)
      )
    ),
    units.length - 1
  )

  return `${Number(
    (value / 1024 ** index).toFixed(2)
  )} ${units[index]}`
}


// ----------------------------------------
// Language distribution
// ----------------------------------------

export function getLanguageDistribution(files = []) {

  const counts = new Map()

  for (const file of files) {

    const language = getFileLanguage(file)

    const previous = counts.get(language) || 0

    counts.set(language, previous + 1)
  }

  return Array.from(counts.entries())

    .map(([language, count]) => ({

      language,

      count,

      percentage: files.length
        ? Number(
            ((count / files.length) * 100)
              .toFixed(1)
          )
        : 0,

    }))

    .sort((a, b) => b.count - a.count)
}


// ----------------------------------------
// Build repository file tree
// ----------------------------------------

export function buildFileTree(files = []) {

  const root = {
    id: 'root',
    name: 'Repository',
    type: 'directory',
    children: [],
  }

  const directories = new Map([
    ['', root],
  ])

  for (const file of files) {

    const normalizedPath = String(
      file.file_path || ''
    ).replace(/\\/g, '/')

    const parts = normalizedPath
      .split('/')
      .filter(Boolean)

    if (!parts.length) continue

    let parent = root

    let currentPath = ''

    for (
      let index = 0;
      index < parts.length;
      index++
    ) {

      const part = parts[index]

      currentPath = currentPath
        ? `${currentPath}/${part}`
        : part

      const isFile = index === parts.length - 1

      if (isFile) {

        parent.children.push({
          id: currentPath,
          name: part,
          path: normalizedPath,
          type: 'file',
          language: getFileLanguage(file),
          size: file.file_size,
        })

        continue
      }

      if (!directories.has(currentPath)) {

        const directory = {
          id: currentPath,
          name: part,
          path: currentPath,
          type: 'directory',
          children: [],
        }

        directories.set(
          currentPath,
          directory
        )

        parent.children.push(directory)
      }

      parent = directories.get(currentPath)
    }
  }

  function sortTree(node) {

    if (!node.children) return

    node.children.sort((a, b) => {

      if (a.type !== b.type) {

        return a.type === 'directory'
          ? -1
          : 1
      }

      return a.name.localeCompare(b.name)
    })

    node.children.forEach(sortTree)
  }

  sortTree(root)

  return root.children
}


// ----------------------------------------
// Repository statistics
// ----------------------------------------

export function calculateRepositoryAnalytics(
  repository,
  files = []
) {

  const totalChunks = Number(
    repository?.total_chunks || 0
  )

  const indexedChunks = Number(
    repository?.indexed_chunks || 0
  )

  const matchedChunks = Number(
    repository?.matched_chunks || 0
  )

  const totalSize = files.reduce(
    (sum, file) => {

      const size = Number(file.file_size)

      return sum + (
        Number.isFinite(size) && size >= 0
          ? size
          : 0
      )
    },
    0
  )

  const languageDistribution =
    getLanguageDistribution(files)

  return {

    totalFiles:
      repository?.total_files ??
      repository?.file_count ??
      files.length,

    listedFiles: files.length,

    totalChunks,

    indexedChunks,

    matchedChunks,

    indexingCoverage: totalChunks > 0
      ? Math.min(
          100,
          Number(
            ((matchedChunks / totalChunks) * 100)
              .toFixed(1)
          )
        )
      : 0,

    totalSize,

    formattedSize: formatBytes(totalSize),

    languageDistribution,

    dominantLanguage:
      languageDistribution[0]?.language ||
      'Unknown',

    fileTree: buildFileTree(files),

    readyForRag:
      repository?.ready_for_rag === true,
  }
}
