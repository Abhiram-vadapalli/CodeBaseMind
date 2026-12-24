export function calculateBugAnalytics(result) {

  if (!result) return null

  const sources = Array.isArray(result.sources)
    ? result.sources
    : []

  const relevantFiles = Array.isArray(result.relevant_files)
    ? result.relevant_files
    : []

  const fileMap = new Map()

  const addFile = filePath => {

    if (
      typeof filePath !== 'string' ||
      !filePath.trim()
    ) return

    if (!fileMap.has(filePath)) {

      fileMap.set(filePath, {
        filePath,
        name: filePath.split(/[\\/]/).pop(),
        sources: [],
        retrievalMethods: new Set(),
      })

    }

  }

  for (const file of relevantFiles) {

    const path = typeof file === 'string'
      ? file
      : file?.file_path

    addFile(path)

  }

  for (const source of sources) {

    const path = source.file_path

    addFile(path)

    const file = fileMap.get(path)

    if (!file) continue

    file.sources.push(source)

    for (const method of source.matched_by || []) {

      if (typeof method === 'string') {
        file.retrievalMethods.add(method)
      }

    }

  }

  const files = [...fileMap.values()]
    .map(file => ({
      ...file,
      sourceCount: file.sources.length,
      retrievalMethods: [...file.retrievalMethods],
    }))
    .sort((a, b) =>
      b.sourceCount - a.sourceCount ||
      a.filePath.localeCompare(b.filePath)
    )

  const parsedError = result.parsed_error || {}

  const errorDetails = Object.entries(parsedError)
    .filter(([, value]) =>
      value !== null &&
      value !== undefined &&
      value !== ''
    )
    .map(([key, value]) => ({

      label: key
        .replace(/_/g, ' ')
        .replace(/^\w/, char => char.toUpperCase()),

      value: typeof value === 'object'
        ? JSON.stringify(value, null, 2)
        : String(value),

    }))

  return {

    files,

    sources,

    errorDetails,

    totalFiles: files.length,

    totalChunks:
      result.total_relevant_chunks ?? null,

    totalDependencies:
      result.total_related_dependencies ?? null,

    graphAvailable:
      result.dependency_graph_available ?? null,

    semanticMatches: sources.filter(source =>
      source.matched_by?.includes('semantic')
    ).length,

    keywordMatches: sources.filter(source =>
      source.matched_by?.includes('keyword')
    ).length,

    hybridMatches: sources.filter(source =>
      source.matched_by?.includes('semantic') &&
      source.matched_by?.includes('keyword')
    ).length,

    searchQuery: result.search_query || '',

    reportAvailable:
      Boolean(result.ai_report?.trim()),

  }

}