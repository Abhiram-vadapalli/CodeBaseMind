
export const REPORT_SECTIONS = [

  'Change Impact Summary',

  'Directly Affected Components',

  'Indirectly Affected Components',

  'Potential Risks and Breaking Changes',

  'Estimated Risk Level',

  'Recommended Testing Strategy',

  'Limitations of the Analysis',

]


// ----------------------------------------
// Normalize Markdown headings
// ----------------------------------------

function normalizeHeading(value) {

  return value

    .trim()

    .replace(/^#{1,6}\s*/, '')

    .replace(/\*\*/g, '')

    .replace(/__/g, '')

    .replace(/^\d+[.)]\s*/, '')

    .replace(/:$/, '')

    .trim()

    .toLowerCase()

}


// ----------------------------------------
// Extract report sections
// ----------------------------------------

export function parseImpactReport(report) {

  if (typeof report !== 'string') {

    return []

  }


  const sections = []

  const lines = report.split(/\r?\n/)

  let currentSection = null

  let insideCodeBlock = false


  for (const line of lines) {

    if (/^\s*(```|~~~)/.test(line)) {

      insideCodeBlock = !insideCodeBlock

    }


    const normalized = normalizeHeading(line)


    const heading = !insideCodeBlock

      ? REPORT_SECTIONS.find(

          title =>
            title.toLowerCase() === normalized

        )

      : null


    if (heading) {

      currentSection = {

        title: heading,

        lines: [],

      }


      sections.push(currentSection)

    } else if (currentSection) {

      currentSection.lines.push(line)

    }

  }


  return sections.map(section => ({

    title: section.title,

    content: section.lines.join('\n').trim(),

  }))

}


// ----------------------------------------
// Extract AI-estimated risk level
// ----------------------------------------

export function extractEstimatedRisk(report) {

  const sections = parseImpactReport(report)


  const riskSections = sections.filter(

    section =>
      section.title === 'Estimated Risk Level'

  )


  if (riskSections.length !== 1) {

    return {

      level: 'Unspecified',

      variant: 'default',

      description: '',

    }

  }


  const content = riskSections[0].content


  const firstLine = content

    .split('\n')

    .find(line => line.trim())


  const normalized = (firstLine || '')

    .replace(/[*_`]/g, '')

    .replace(/^\s*[-+]\s*/, '')

    .replace(/^\s*risk level\s*:\s*/i, '')

    .trim()


  const match = normalized.match(

    /^(very high|critical|high|moderate|medium|low)\b(?=\s*(?:$|[.:\-–—]))/i

  )


  if (!match) {

    return {

      level: 'Unspecified',

      variant: 'default',

      description: content,

    }

  }


  const detectedLevel = match[1].toLowerCase()


  const levels = {

    low: {

      level: 'Low',

      variant: 'success',

    },

    moderate: {

      level: 'Moderate',

      variant: 'warning',

    },

    medium: {

      level: 'Medium',

      variant: 'warning',

    },

    high: {

      level: 'High',

      variant: 'danger',

    },

    'very high': {

      level: 'Very High',

      variant: 'danger',

    },

    critical: {

      level: 'Critical',

      variant: 'danger',

    },

  }


  return {

    ...levels[detectedLevel],

    description: content,

  }

}


// ----------------------------------------
// Format complete export report
// ----------------------------------------

export function formatImpactReport(result) {

  if (!result) return ''


  const direct = Array.isArray(result.direct_impact)

    ? result.direct_impact

    : []


  const indirect = Array.isArray(result.indirect_impact)

    ? result.indirect_impact

    : []


  return [

    '# CodebaseMind — Change Impact Report',

    '',

    `Exported at: ${new Date().toISOString()}`,

    '',

    '## Analyzed Target',

    '',

    result.target_node || 'Unknown',

    '',

    '## Proposed Change',

    '',

    result.proposed_change ||
      'No specific change provided.',

    '',

    '## Static Dependency Analysis',

    '',

    `- Total affected nodes: ${direct.length + indirect.length}`,

    `- Direct impact: ${direct.length}`,

    `- Indirect impact: ${indirect.length}`,

    '',

    '### Directly Affected Nodes',

    '',

    ...(direct.length

      ? direct.map(node => `- ${node}`)

      : ['No directly affected nodes detected.']),

    '',

    '### Indirectly Affected Nodes',

    '',

    ...(indirect.length

      ? indirect.map(node => `- ${node}`)

      : ['No indirectly affected nodes detected.']),

    '',

    '## AI Impact Report',

    '',

    result.ai_report?.trim() ||
      'AI report unavailable.',

    '',

    '---',

    '',

    'Disclaimer: This report is based on detected static dependencies and AI reasoning. It does not guarantee runtime behavior or confirm that tests have been executed.',

  ].join('\n')

}


// ----------------------------------------
// Generate safe export filename
// ----------------------------------------

export function getImpactReportFilename(

  targetNode,

  extension = 'md'

) {

  const target = String(

    targetNode || 'repository'

  )

    .split(/[\\/]/)

    .pop()

    .replace(/[^a-zA-Z0-9_-]/g, '_')

    .slice(0, 80)


  const date = new Date()

    .toISOString()

    .slice(0, 10)


  const format = extension === 'txt'

    ? 'txt'

    : 'md'


  return `codebasemind-impact-${target}-${date}.${format}`

}


// ----------------------------------------
// Download report locally
// ----------------------------------------

export function downloadImpactReport(

  result,

  extension = 'md'

) {

  const content = formatImpactReport(result)


  if (!content) {

    throw new Error('No report available.')

  }


  const mimeType = extension === 'txt'

    ? 'text/plain;charset=utf-8'

    : 'text/markdown;charset=utf-8'


  const blob = new Blob(

    [content],

    { type: mimeType }

  )


  const url = URL.createObjectURL(blob)


  const anchor = document.createElement('a')


  anchor.href = url

  anchor.download = getImpactReportFilename(

    result.target_node,

    extension

  )


  try {

    document.body.appendChild(anchor)

    anchor.click()

  } finally {

    anchor.remove()

    setTimeout(() => URL.revokeObjectURL(url), 1000)

  }

}
