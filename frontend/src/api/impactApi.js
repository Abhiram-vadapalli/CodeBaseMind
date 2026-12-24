
import apiClient from './client'

import { ApiError } from '../utils/apiError'


function validateNodeList(value) {

  return (

    Array.isArray(value) &&

    value.every(item =>

      typeof item === 'string' &&
      item.trim().length > 0

    ) &&

    new Set(value).size === value.length

  )

}


export async function analyzeCodeImpact(

  repositoryId,

  targetNode,

  proposedChange = '',

  { signal } = {}

) {

  if (!/^repo_[a-f0-9]{32}$/.test(repositoryId || '')) {

    throw new ApiError('Invalid repository ID.')

  }


  const target = String(targetNode || '').trim()

  const change = String(proposedChange || '').trim()


  if (!target || target.length > 2000) {

    throw new ApiError('Invalid target node.')

  }


  if (change.length > 5000) {

    throw new ApiError(
      'Proposed change must not exceed 5000 characters.'
    )

  }


  const response = await apiClient.post(

    `/repositories/${repositoryId}/impact-analysis`,

    {

      target_node: target,

      proposed_change: change,

    },

    {

      signal,

      timeout: 300000,

    }

  )


  const data = response.data


  if (

    !data ||

    typeof data !== 'object' ||

    Array.isArray(data) ||

    data.target_node !== target ||

    !validateNodeList(data.direct_impact) ||

    !validateNodeList(data.indirect_impact) ||

    typeof data.ai_report !== 'string' ||

    data.proposed_change !== change

  ) {

    throw new ApiError(
      'Invalid impact analysis response.'
    )

  }


  const directSet = new Set(data.direct_impact)


  if (

    directSet.has(target) ||

    data.indirect_impact.includes(target) ||

    data.indirect_impact.some(
      node => directSet.has(node)
    ) ||

    data.total_direct_impact !==
      data.direct_impact.length ||

    data.total_indirect_impact !==
      data.indirect_impact.length ||

    data.total_affected_nodes !==
      data.direct_impact.length +
      data.indirect_impact.length

  ) {

    throw new ApiError(
      'Inconsistent impact analysis statistics.'
    )

  }


  return data

}
