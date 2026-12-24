import {
  openRepositoryWorkspace,
  isValidNavigationTarget,
} from './repositoryNavigation'


export const IMPACT_COLORS = {
  target: '#b6a1ff',
  direct: '#60a5fa',
  indirect: '#fbbf24',
}


export const IMPACT_LABELS = {
  target: 'Selected target',
  direct: 'Direct impact',
  indirect: 'Indirect impact',
}


export function openImpactGraph(
  navigate,
  repositoryId,
  result,
  focusNode = result?.target_node
) {

  if (
    !isValidNavigationTarget(result?.target_node) ||
    !Array.isArray(result.direct_impact) ||
    !Array.isArray(result.indirect_impact)
  ) {
    return false
  }

  if (
    result.repository_id &&
    result.repository_id !== repositoryId
  ) {
    return false
  }

  if (
    !result.direct_impact.every(isValidNavigationTarget) ||
    !result.indirect_impact.every(isValidNavigationTarget)
  ) {
    return false
  }

  const targetNode = result.target_node

  const directImpact = [
    ...new Set(result.direct_impact),
  ]

  const indirectImpact = [
    ...new Set(result.indirect_impact),
  ]

  const directSet = new Set(directImpact)

  if (
    directSet.has(targetNode) ||
    indirectImpact.includes(targetNode) ||
    indirectImpact.some(id => directSet.has(id))
  ) {
    return false
  }

  const availableNodes = new Set([
    targetNode,
    ...directImpact,
    ...indirectImpact,
  ])

  const selectedFocus = availableNodes.has(focusNode)
    ? focusNode
    : targetNode

  return openRepositoryWorkspace(
    navigate,
    repositoryId,
    '/dependencies',
    {
      source: 'impact-analysis',

      impact: {
        targetNode,
        directImpact,
        indirectImpact,
        focusNode: selectedFocus,
      },
    }
  )

}


export function createImpactNodeMap(impact) {

  const map = new Map()

  if (!impact) return map

  const indirect = Array.isArray(impact.indirectImpact)
    ? impact.indirectImpact
    : []

  const direct = Array.isArray(impact.directImpact)
    ? impact.directImpact
    : []

  for (const id of indirect) {

    if (isValidNavigationTarget(id)) {
      map.set(id, 'indirect')
    }

  }

  for (const id of direct) {

    if (isValidNavigationTarget(id)) {
      map.set(id, 'direct')
    }

  }

  if (isValidNavigationTarget(impact.targetNode)) {
    map.set(impact.targetNode, 'target')
  }

  return map

}


export function buildImpactFollowUp(result) {

  if (!isValidNavigationTarget(result?.target_node)) {
    return ''
  }

  const target = result.target_node.slice(0, 500)

  const change = (
    typeof result.proposed_change === 'string'
      ? result.proposed_change
      : 'No specific change provided.'
  ).slice(0, 650)

  return [
    `Review a proposed change to "${target}".`,
    `Proposed change: ${change}`,
    'Explain the potential breaking changes,',
    'required updates to dependent components,',
    'and recommended tests.',
    'Support your recommendations with repository evidence.',
    'Distinguish detected dependencies from possible risks.',
  ].join(' ').slice(0, 2000)

}