
import { useState } from 'react'
import { toast } from 'sonner'

import {
  Sparkles,
  GitFork,
  FolderOpen,
  Layers,
  GitBranch,
} from 'lucide-react'

import {
  Button,
  Card,
  CardHeader,
  CardTitle,
  CardDescription,
  Input,
  Textarea,
  Select,
  Badge,
  Spinner,
  Skeleton,
  EmptyState,
  Alert,
  Modal,
} from '../components/ui'

import PageHeader from '../components/common/PageHeader'

export default function DesignSystemPage() {
  const [modalOpen, setModalOpen] = useState(false)

  const [repositoryUrl, setRepositoryUrl] =
    useState('')

  const [experience, setExperience] =
    useState('beginner')

  const [prompt, setPrompt] = useState('')

  const [loading, setLoading] = useState(false)

  const testLoading = async () => {
    setLoading(true)

    await new Promise((resolve) => {
      setTimeout(resolve, 1500)
    })

    setLoading(false)

    toast.success('Loading test completed')
  }

  return (
    <main className="ambient-background min-h-screen px-6 py-10">

      <div className="mx-auto max-w-6xl">

        <PageHeader
          title="CodebaseMind UI Kit"
          description="Reusable components for our futuristic AI-first repository workspace."
          eyebrow="Design system · v1.0"
          icon={Layers}
          actions={
            <Button
              icon={Sparkles}
              onClick={() => toast.success(
                'Design system is working'
              )}
            >
              Test notification
            </Button>
          }
        />

        {/* Buttons */}

        <Card className="mb-5">

          <CardHeader>
            <CardTitle>Buttons</CardTitle>

            <CardDescription>
              Variants, icons and loading states.
            </CardDescription>
          </CardHeader>

          <div className="flex flex-wrap gap-3">

            <Button icon={Sparkles}>
              Generate analysis
            </Button>

            <Button variant="secondary">
              Secondary
            </Button>

            <Button variant="outline">
              Outline
            </Button>

            <Button variant="ghost">
              Ghost
            </Button>

            <Button variant="danger">
              Danger
            </Button>

            <Button disabled>
              Disabled
            </Button>

            <Button
              loading={loading}
              onClick={testLoading}
            >
              Test loading
            </Button>

          </div>

        </Card>

        {/* Form components */}

        <Card className="mb-5">

          <CardHeader>
            <CardTitle>Form components</CardTitle>

            <CardDescription>
              Repository inputs and developer profiles.
            </CardDescription>
          </CardHeader>

          <div className="grid gap-5 md:grid-cols-2">

            <Input
              label="Repository URL"
              icon={GitFork}
              placeholder="https://github.com/owner/repository"
              value={repositoryUrl}
              onChange={(event) => {
                setRepositoryUrl(event.target.value)
              }}
            />

            <Select
              label="Experience level"
              value={experience}
              onChange={(event) => {
                setExperience(event.target.value)
              }}
              options={[
                {
                  value: 'beginner',
                  label: 'Beginner',
                },
                {
                  value: 'intermediate',
                  label: 'Intermediate',
                },
                {
                  value: 'advanced',
                  label: 'Advanced',
                },
              ]}
            />

            <Input
              label="Validation example"
              defaultValue="invalid-repository"
              error="Enter a valid repository URL."
            />

            <Textarea
              label="Ask your repository"
              placeholder="Explain the architecture..."
              value={prompt}
              onChange={(event) => {
                setPrompt(event.target.value)
              }}
              rows={3}
            />

          </div>

        </Card>

        {/* Status badges */}

        <Card className="mb-5">

          <CardHeader>
            <CardTitle>Status indicators</CardTitle>
          </CardHeader>

          <div className="flex flex-wrap gap-3">

            <Badge variant="success" dot>
              Indexed
            </Badge>

            <Badge variant="brand" dot>
              Processing
            </Badge>

            <Badge variant="warning" dot>
              Pending
            </Badge>

            <Badge variant="danger" dot>
              Failed
            </Badge>

            <Badge variant="info">
              GitHub
            </Badge>

            <Badge>
              Python
            </Badge>

          </div>

        </Card>

        {/* Loading components */}

        <div className="mb-5 grid gap-5 md:grid-cols-2">

          <Card>

            <CardTitle>Loading spinner</CardTitle>

            <Spinner
              size={32}
              message="Analyzing repository..."
              className="py-10"
            />

          </Card>

          <Card>

            <CardTitle>Skeleton loader</CardTitle>

            <div className="mt-6 space-y-4">

              <Skeleton className="h-5 w-2/3" />

              <Skeleton className="h-3 w-full" />

              <Skeleton className="h-3 w-4/5" />

              <Skeleton className="h-3 w-1/2" />

            </div>

          </Card>

        </div>

        {/* Alerts */}

        <Card className="mb-5">

          <CardHeader>
            <CardTitle>Alert messages</CardTitle>
          </CardHeader>

          <div className="space-y-3">

            <Alert
              variant="success"
              title="Repository indexed"
            >
              Example success message.
            </Alert>

            <Alert
              variant="warning"
              title="Snapshot not verified"
            >
              Historical context may differ from the imported files.
            </Alert>

            <Alert
              variant="danger"
              title="Connection failed"
            >
              Example backend connection error.
            </Alert>

            <Alert
              variant="info"
              title="AI intelligence"
            >
              Generated analysis should be verified against repository sources.
            </Alert>

          </div>

        </Card>

        {/* Empty state */}

        <Card className="mb-5">

          <CardHeader>
            <CardTitle>Empty state</CardTitle>
          </CardHeader>

          <EmptyState
            icon={FolderOpen}
            title="No repositories imported"
            description="Import a GitHub repository or upload a ZIP archive to start exploring your codebase."
            actionLabel="Import repository"
            onAction={() => setModalOpen(true)}
          />

        </Card>

        {/* Modal and toast */}

        <Card className="mb-5">

          <CardHeader>
            <CardTitle>Dialogs and notifications</CardTitle>
          </CardHeader>

          <div className="flex flex-wrap gap-3">

            <Button
              variant="secondary"
              onClick={() => setModalOpen(true)}
            >
              Open dialog
            </Button>

            <Button
              onClick={() => toast.success(
                'Operation completed successfully'
              )}
            >
              Success toast
            </Button>

            <Button
              variant="danger"
              onClick={() => toast.error(
                'Example operation failed'
              )}
            >
              Error toast
            </Button>

          </div>

        </Card>

        {/* Animated card */}

        <Card hover>

          <GitBranch
            size={26}
            className="mb-4 text-lavender"
          />

          <CardTitle>
            Change Impact Simulator
          </CardTitle>

          <CardDescription>
            Hover over this card to test the animation.
          </CardDescription>

        </Card>

        <Modal
          open={modalOpen}
          onClose={() => setModalOpen(false)}
          title="Import repository"
          footer={
            <>
              <Button
                variant="ghost"
                onClick={() => setModalOpen(false)}
              >
                Cancel
              </Button>

              <Button
                onClick={() => {
                  setModalOpen(false)
                  toast.success(
                    'Dialog test completed'
                  )
                }}
              >
                Confirm
              </Button>
            </>
          }
        >

          This is a reusable modal preview.
          Repository import functionality will
          be implemented in Phase 15.4.

        </Modal>

        <footer className="mt-10 text-center text-xs text-muted-text">
          CodebaseMind · Phase 15.2 · Design System
        </footer>

      </div>

    </main>
  )
}
