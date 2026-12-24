
import { useNavigate } from 'react-router-dom'

import { Compass } from 'lucide-react'

import { EmptyState } from '../components/ui'


export default function NotFoundPage() {
  const navigate = useNavigate()

  return (
    <div className="flex min-h-full items-center justify-center p-6">

      <div className="w-full max-w-lg">

        <EmptyState
          icon={Compass}
          title="Workspace not found"
          description="The requested page does not exist."
          actionLabel="Return to AI Workspace"
          onAction={() => navigate('/')}
        />

      </div>

    </div>
  )
}
