
import apiClient from './client'

import { ApiError } from '../utils/apiError'


const REPOSITORY_ID_PATTERN =
  /^repo_[a-f0-9]{32}$/


function validateRepositoryId(repositoryId) {

  if (
    typeof repositoryId !== 'string' ||
    !REPOSITORY_ID_PATTERN.test(repositoryId)
  ) {

    throw new ApiError('Invalid repository ID.')

  }

}


function validateGraph(data, repositoryId) {

  if (
    !data ||
    data.repository_id !== repositoryId ||
    !Array.isArray(data.nodes) ||
    !Array.isArray(data.edges)
  ) {

    throw new ApiError(
      'Invalid dependency graph response.'
    )

  }


  const nodeIds = new Set()


  for (const node of data.nodes) {

    if (
      !node ||
      typeof node.id !== 'string' ||
      !node.id ||
      nodeIds.has(node.id)
    ) {

      throw new ApiError(
        'Dependency graph contains invalid nodes.'
      )

    }

    nodeIds.add(node.id)

  }


  for (const edge of data.edges) {

    if (
      !edge ||
      !nodeIds.has(edge.source) ||
      !nodeIds.has(edge.target)
    ) {

      throw new ApiError(
        'Dependency graph contains invalid edges.'
      )

    }

  }


  return {

    ...data,

    total_nodes: data.nodes.length,

    total_edges: data.edges.length,

  }

}


// ----------------------------------------
// Generate dependency analysis
// ----------------------------------------

export async function analyzeRepositoryDependencies(
  repositoryId,
  { signal } = {}
) {

  validateRepositoryId(repositoryId)


  const response = await apiClient.get(

    `/repositories/${repositoryId}/dependencies`,

    {
      signal,
      timeout: 300000,
    }

  )


  const data = response.data


  if (
    !data ||
    data.repository_id !== repositoryId ||
    !Number.isInteger(data.total_files) ||
    !Number.isInteger(data.total_functions) ||
    !Number.isInteger(data.total_dependencies)
  ) {

    throw new ApiError(
      'Invalid dependency analysis response.'
    )

  }


  return {

    ...data,

    skipped_files: Array.isArray(data.skipped_files)
      ? data.skipped_files
      : [],

  }

}


// ----------------------------------------
// Retrieve saved dependency graph
// ----------------------------------------

export async function getDependencyGraph(
  repositoryId,
  { signal } = {}
) {

  validateRepositoryId(repositoryId)


  const response = await apiClient.get(

    `/repositories/${repositoryId}/dependency-graph`,

    {
      signal,
      timeout: 120000,
    }

  )


  return validateGraph(
    response.data,
    repositoryId
  )

}


// ----------------------------------------
// Generate and retrieve graph
// ----------------------------------------

export async function generateDependencyGraph(
  repositoryId,
  { signal } = {}
) {

  const analysis =
    await analyzeRepositoryDependencies(

      repositoryId,

      { signal }

    )


  const graph = await getDependencyGraph(

    repositoryId,

    { signal }

  )


  return {

    graph,

    analysis,

  }

}
