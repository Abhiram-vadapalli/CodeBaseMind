
import {
  createContext,
  useContext,
} from 'react'

export const WorkspaceContext = createContext(null)

export default function useWorkspace() {
  const context = useContext(WorkspaceContext)

  if (!context) {
    throw new Error(
      'useWorkspace must be used inside WorkspaceProvider'
    )
  }

  return context
}
