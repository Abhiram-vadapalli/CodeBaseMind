
import {

  useState,

  useEffect,

  useCallback,

  useRef,

  useMemo,

} from 'react'

import { toast } from 'sonner'

import useRepository from './useRepository'

import {

  getDependencyGraph,

  generateDependencyGraph,

} from '../api/dependencyApi'

import {

  getErrorMessage,

  isRequestCancelled,

} from '../utils/apiError'


const EMPTY_GRAPH = {

  nodes: [],

  edges: [],

  total_nodes: 0,

  total_edges: 0,

}


const INITIAL_STATE = {

  repositoryId: null,

  graph: null,

  analysis: null,

  status: 'idle',

  error: null,

}


export default function useDependencyGraph() {

  const {

    activeRepository,

    activeRepositoryId,

  } = useRepository()


  const [state, setState] =
    useState(INITIAL_STATE)


  const [selection, setSelection] =
    useState(null)


  const requestRef = useRef(null)


  // ----------------------------------------
  // Load or generate dependency graph
  // ----------------------------------------

  const loadGraph = useCallback(async (

    { regenerate = false } = {}

  ) => {

    requestRef.current?.abort()


    if (!activeRepositoryId) {

      setState(INITIAL_STATE)

      return null

    }


    const repositoryId = activeRepositoryId

    const controller = new AbortController()

    requestRef.current = controller


    const isCurrent = () => (

      !controller.signal.aborted &&

      requestRef.current === controller

    )


    setState((previous) => ({

      repositoryId,

      graph:

        previous.repositoryId === repositoryId

          ? previous.graph

          : null,

      analysis:

        previous.repositoryId === repositoryId

          ? previous.analysis

          : null,

      status:

        regenerate

          ? 'generating'

          : 'loading',

      error: null,

    }))


    try {

      let graph

      let analysis = null


      if (regenerate) {

        const result =
          await generateDependencyGraph(

            repositoryId,

            { signal: controller.signal }

          )


        graph = result.graph

        analysis = result.analysis


      } else {

        try {

          graph = await getDependencyGraph(

            repositoryId,

            { signal: controller.signal }

          )

        } catch (error) {

          if (error.status !== 404) {

            throw error

          }


          if (isCurrent()) {

            setState((previous) => ({

              ...previous,

              graph: null,

              status: 'missing',

              error: null,

            }))

          }


          return null

        }

      }


      if (!isCurrent()) {

        return null

      }


      setState({

        repositoryId,

        graph,

        analysis,

        status: 'ready',

        error: null,

      })


      if (regenerate) {

        toast.success(
          'Dependency analysis completed.'
        )

      }


      return graph


    } catch (error) {

      if (
        !isCurrent() ||
        isRequestCancelled(error)
      ) {

        return null

      }


      const message = getErrorMessage(error)


      setState((previous) => ({

        ...previous,

        status: 'error',

        error: message,

      }))


      if (regenerate) {

        toast.error(message)

      }


      return null


    } finally {

      if (requestRef.current === controller) {

        requestRef.current = null

      }

    }

  }, [activeRepositoryId])


  // ----------------------------------------
  // Load saved graph when repository changes
  // ----------------------------------------

  useEffect(() => {

    void loadGraph()


    return () => {

      requestRef.current?.abort()

      requestRef.current = null

    }

  }, [loadGraph])


  // ----------------------------------------
  // Regenerate dependency graph
  // ----------------------------------------

  const regenerateGraph = useCallback(() => (

    loadGraph({ regenerate: true })

  ), [loadGraph])


  // ----------------------------------------
  // Current repository graph
  // ----------------------------------------

  const isCurrentRepository =

    state.repositoryId === activeRepositoryId


  const graph = isCurrentRepository

    ? state.graph || EMPTY_GRAPH

    : EMPTY_GRAPH


  const status = !activeRepositoryId

    ? 'idle'

    : isCurrentRepository

      ? state.status

      : 'loading'


  // ----------------------------------------
  // Node selection
  // ----------------------------------------

  const selectNode = useCallback((nodeId) => {

    setSelection({

      repositoryId: activeRepositoryId,

      nodeId,

    })

  }, [activeRepositoryId])


  const clearSelection = useCallback(() => {

    setSelection(null)

  }, [])


  const nodeMap = useMemo(() => (

    new Map(

      graph.nodes.map(
        (node) => [node.id, node]
      )

    )

  ), [graph.nodes])


  const selectedNode =

    selection?.repositoryId === activeRepositoryId

      ? nodeMap.get(selection.nodeId) || null

      : null


  // ----------------------------------------
  // Node relationships
  // ----------------------------------------

  const selectedConnections = useMemo(() => {

    if (!selectedNode) {

      return {

        incoming: [],

        outgoing: [],

      }

    }


    const incoming = graph.edges

      .filter(
        (edge) =>
          edge.target === selectedNode.id
      )

      .map((edge) => ({

        ...edge,

        node: nodeMap.get(edge.source),

      }))


    const outgoing = graph.edges

      .filter(
        (edge) =>
          edge.source === selectedNode.id
      )

      .map((edge) => ({

        ...edge,

        node: nodeMap.get(edge.target),

      }))


    return {

      incoming,

      outgoing,

    }

  }, [

    selectedNode,

    graph.edges,

    nodeMap,

  ])


  // ----------------------------------------
  // Graph statistics
  // ----------------------------------------

  const statistics = useMemo(() => ({

    totalNodes: graph.nodes.length,

    totalEdges: graph.edges.length,

    fileNodes: graph.nodes.filter(

      (node) => node.node_type === 'file'

    ).length,

    functionNodes: graph.nodes.filter(

      (node) => node.node_type === 'function'

    ).length,

    importEdges: graph.edges.filter(

      (edge) => edge.relationship === 'imports'

    ).length,

    definitionEdges: graph.edges.filter(

      (edge) => edge.relationship === 'defines'

    ).length,

    callEdges: graph.edges.filter(

      (edge) => edge.relationship === 'calls'

    ).length,

  }), [graph])


  return {

    repository: activeRepository,

    graph,

    analysis:

      isCurrentRepository

        ? state.analysis

        : null,

    statistics,

    status,

    error:

      isCurrentRepository

        ? state.error

        : null,

    loading: status === 'loading',

    generating: status === 'generating',

    graphMissing: status === 'missing',

    graphAvailable:

      isCurrentRepository &&

      state.graph !== null,

    selectedNode,

    selectedConnections,

    selectNode,

    clearSelection,

    loadGraph,

    regenerateGraph,

  }

}
