import { useContext } from 'react'

import RepositoryContext from '../context/RepositoryContext'


export default function useRepository() {

  const context = useContext(
    RepositoryContext
  )

  if (!context) {

    throw new Error(
      'useRepository must be used inside RepositoryProvider.'
    )

  }

  return context
}