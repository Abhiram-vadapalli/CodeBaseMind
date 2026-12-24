
import { useNavigate } from 'react-router-dom'

import { ArrowLeft } from 'lucide-react'

import {
  Card,
  Button,
  Badge,
  EmptyState,
} from '../components/ui'

import PageHeader from '../components/common/PageHeader'


export default function PlaceholderPage({ item }) {
  const navigate = useNavigate()

  return (
    <div className="min-h-full p-5 lg:p-8">

      <div className="mx-auto max-w-6xl">

        <PageHeader
          title={item.label}
          description={item.description}
          icon={item.icon}
          actions={
            <Badge variant="brand">
              Phase {item.phase}
            </Badge>
          }
        />

        <Card>

          <EmptyState
            icon={item.icon}
            title={`${item.label} workspace`}
            description={`The application shell is ready. Feature-specific frontend integration will be implemented in Phase ${item.phase}.`}
          />

          <div className="mt-5 flex justify-center">

            <Button
              variant="secondary"
              icon={ArrowLeft}
              onClick={() => navigate('/')}
            >
              Back to AI Workspace
            </Button>

          </div>

        </Card>

      </div>

    </div>
  )
}
