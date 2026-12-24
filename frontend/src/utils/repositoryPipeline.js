
import {
  getRepositoryStatus,
  parseRepository,
  indexRepository,
} from '../api/repositoryApi'


export const PIPELINE_STAGES = [
  {
    id: 'checking',
    label: 'Checking repository status',
    description: 'Inspect existing repository artifacts.',
  },
  {
    id: 'parsing',
    label: 'Parsing and chunking',
    description: 'Extract meaningful source-code chunks.',
  },
  {
    id: 'indexing',
    label: 'Generating embeddings and indexing',
    description: 'Store semantic vectors in ChromaDB.',
  },
  {
    id: 'verifying',
    label: 'Verifying readiness',
    description: 'Validate the completed repository index.',
  },
  {
    id: 'synchronizing',
    label: 'Synchronizing workspace',
    description: 'Update global repository information.',
  },
]


// Prevent duplicate processing within this browser tab.

const runningRepositories = new Set()


async function readRepositoryStatus(repositoryId) {

  const response =
    await getRepositoryStatus(repositoryId)

  const repository =
    response?.repository ?? response

  if (
    !repository ||
    repository.repository_id !== repositoryId
  ) {
    throw new Error(
      'Invalid repository status response.'
    )
  }

  return repository
}


export async function runRepositoryPipeline(
  repositoryId,
  {
    onStageChange = () => {},
    onRepositoryUpdate = () => {},
    synchronize,
  } = {}
) {

  if (!repositoryId) {
    throw new Error(
      'Repository ID is required.'
    )
  }

  if (runningRepositories.has(repositoryId)) {
    throw new Error(
      'This repository is already being processed.'
    )
  }

  if (typeof synchronize !== 'function') {
    throw new Error(
      'Workspace synchronization is required.'
    )
  }

  runningRepositories.add(repositoryId)

  let currentStage = 'checking'

  const completedStages = []


  function startStage(stage) {

    currentStage = stage

    onStageChange({
      stage,
      completedStages: [...completedStages],
      status: 'running',
    })

  }


  function completeStage(stage) {

    if (!completedStages.includes(stage)) {
      completedStages.push(stage)
    }

    onStageChange({
      stage,
      completedStages: [...completedStages],
      status: 'running',
    })

  }


  try {

    // -----------------------------------------
    // Stage 1: Check current repository status
    // -----------------------------------------

    startStage('checking')

    let repository =
      await readRepositoryStatus(repositoryId)

    onRepositoryUpdate(repository)

    completeStage('checking')


    // -----------------------------------------
    // Stage 2: Parse and generate code chunks
    // -----------------------------------------

    startStage('parsing')

    if (
      !repository.is_parsed ||
      Number(repository.total_chunks) <= 0
    ) {

      await parseRepository(repositoryId)

      repository =
        await readRepositoryStatus(repositoryId)

      onRepositoryUpdate(repository)

    }

    if (
      !repository.is_parsed ||
      !(Number(repository.total_chunks) > 0)
    ) {

      throw new Error(
        'No usable code chunks were generated. ' +
        'Check whether the repository contains supported files.'
      )

    }

    completeStage('parsing')


    // -----------------------------------------
    // Stage 3: Generate embeddings and index
    // -----------------------------------------

    startStage('indexing')

    if (
      !repository.is_indexed ||
      !repository.ready_for_rag
    ) {

      await indexRepository(repositoryId)

    }

    completeStage('indexing')


    // -----------------------------------------
    // Stage 4: Verify actual backend readiness
    // -----------------------------------------

    startStage('verifying')

    repository =
      await readRepositoryStatus(repositoryId)

    onRepositoryUpdate(repository)

    if (
      repository.is_parsed !== true ||
      repository.is_indexed !== true ||
      repository.ready_for_rag !== true ||
      !(Number(repository.total_chunks) > 0)
    ) {

      throw new Error(
        'Repository indexing finished, but the backend ' +
        'has not confirmed RAG readiness.'
      )

    }

    completeStage('verifying')


    // -----------------------------------------
    // Stage 5: Synchronize global state
    // -----------------------------------------

    startStage('synchronizing')

    const synchronizedRepository =
      await synchronize(repositoryId)

    if (
      !synchronizedRepository ||
      synchronizedRepository.repository_id !== repositoryId ||
      synchronizedRepository.ready_for_rag !== true
    ) {

      throw new Error(
        'Repository is indexed, but workspace ' +
        'synchronization could not be verified.'
      )

    }

    repository = synchronizedRepository

    onRepositoryUpdate(repository)

    completeStage('synchronizing')


    // -----------------------------------------
    // Pipeline completed
    // -----------------------------------------

    onStageChange({
      stage: 'completed',
      completedStages: [...completedStages],
      status: 'completed',
    })

    return repository

  } catch (error) {

    onStageChange({
      stage: currentStage,
      completedStages: [...completedStages],
      status: 'failed',
    })

    throw error

  } finally {

    runningRepositories.delete(repositoryId)

  }

}
