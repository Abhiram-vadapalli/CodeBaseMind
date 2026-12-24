export const BUG_REPORT_SECTIONS = [

  'Error Summary',

  'Potential Root Causes',

  'Affected Files and Code Locations',

  'Supporting Evidence',

  'Suggested Code Fix',

  'Debugging Steps',

  'Recommended Tests',

  'Analysis Limitations',

]


export function formatBugReport(
  result,
  errorText = ''
) {

  const sources = (result.sources || [])
    .map((source, index) => {

      const lines =
        source.start_line != null
          ? ` | Lines: ${source.start_line}-${source.end_line ?? source.start_line}`
          : ''

      return `${index + 1}. ${source.file_path || 'Unknown file'}${lines}`

    })
    .join('\n')

  return [

    '# CodebaseMind — Bug Investigation Report',

    `Exported: ${new Date().toISOString()}`,

    `Repository ID: ${result.repository_id}`,

    '## Reported Error',

    errorText || 'Not included',

    '## Investigation Metrics',

    `Relevant chunks: ${result.total_relevant_chunks ?? 'Unknown'}`,

    `Related dependencies: ${result.total_related_dependencies ?? 'Unknown'}`,

    `Dependency graph: ${
      result.dependency_graph_available === true
        ? 'Available'
        : result.dependency_graph_available === false
          ? 'Unavailable'
          : 'Unknown'
    }`,

    '## AI Investigation',

    result.ai_report || 'AI report unavailable.',

    '## Retrieved Source References',

    sources || 'No source references returned.',

    '## Disclaimer',

    'This report contains AI-generated hypotheses based on indexed repository evidence. Code has not been executed and suggested fixes require verification.',

  ].join('\n\n')

}


export function downloadBugReport(
  result,
  errorText = '',
  extension = 'md'
) {

  const format = extension === 'txt'
    ? 'txt'
    : 'md'

  const content = formatBugReport(
    result,
    errorText
  )

  const blob = new Blob(
    [content],
    {
      type: format === 'md'
        ? 'text/markdown;charset=utf-8'
        : 'text/plain;charset=utf-8',
    }
  )

  const url = URL.createObjectURL(blob)

  const anchor = document.createElement('a')

  const date = new Date()
    .toISOString()
    .slice(0, 10)

  anchor.href = url

  anchor.download =
    `CodebaseMind-Bug-Report-${date}.${format}`

  document.body.appendChild(anchor)

  anchor.click()

  anchor.remove()

  setTimeout(() => {
    URL.revokeObjectURL(url)
  }, 1000)

}