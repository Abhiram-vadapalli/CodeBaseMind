import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'

import {
  LayoutDashboard,
  FolderGit2,
  RefreshCw,
  Network,
  Sparkles,
  GraduationCap,
  AlertTriangle,
} from 'lucide-react'

import { toast } from 'sonner'

import useRepository from '../hooks/useRepository'
import useRepositoryOverview from '../hooks/useRepositoryOverview'

import RepositoryOverview from '../components/repository/RepositoryOverview'
import LanguageDistribution from '../components/repository/LanguageDistribution'
import FileExplorer from '../components/repository/FileExplorer'

import {
  Button,
  Card,
  Alert,
  EmptyState,
  Skeleton,
  Badge,
} from '../components/ui'


function RepositoryOverviewContent() {

  const navigate = useNavigate()

  const {
    repository,
    files,
    analytics,
    loading,
    error,
    refreshOverview,
    reloadFiles,
  } = useRepositoryOverview()

  const [refreshing, setRefreshing] = useState(false)


  const handleRefresh = async () => {

    if (refreshing) return

    setRefreshing(true)

    try {

      const result = await refreshOverview()

      if (result?.error) {

        toast.error(result.error)

      } else if (result) {

        toast.success('Project overview refreshed.')

      }

    } finally {

      setRefreshing(false)

    }

  }


  if (!repository) {

    return (

      <div className="flex min-h-[60vh] items-center justify-center p-6">

        <EmptyState
          icon={FolderGit2}
          title="No project selected"
          description="Select or import a project to understand its files and structure."
          actionLabel="My Projects"
          onAction={() => navigate('/repositories')}
        />

      </div>

    )

  }


  const filesAvailable = !loading && !error


  const features = [

    {
      icon: Network,
      title: 'File Connections',
      description:
        'Understand how files and functions are connected.',
      path: '/dependencies',
    },

    {
      icon: GraduationCap,
      title: 'Learn This Project',
      description:
        'Generate a personalized guide to understand this project.',
      path: '/onboarding',
    },

    {
      icon: Sparkles,
      title: repository.ready_for_rag
        ? 'Ask AI'
        : 'Prepare Project',

      description: repository.ready_for_rag
        ? 'Ask questions and get explanations about your code.'
        : 'Prepare your project before asking AI questions.',

      path: repository.ready_for_rag
        ? '/'
        : '/repositories',
    },

  ]


  return (

    <motion.div

      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.25 }}

      className="ambient-background min-h-full"

    >

      <div className="mx-auto max-w-[1600px] space-y-6 p-4 sm:p-6 lg:p-8">

        {/* Page header */}

        <header className="flex flex-wrap items-start justify-between gap-4">

          <div className="min-w-0">

            <div className="mb-3 flex items-center gap-2 text-lavender">

              <LayoutDashboard size={17} />

              <span className="text-xs font-medium">
                Project overview
              </span>

            </div>

            <h1 className="text-2xl font-semibold tracking-tight sm:text-3xl">

              Understand Your Project

            </h1>

            <p className="mt-2 max-w-xl text-sm text-secondary-text">

              Explore the files, technologies and structure
              of your selected project.

            </p>

            <div className="mt-4 flex flex-wrap items-center gap-2">

              <Badge variant="brand">

                <FolderGit2 size={12} />

                {repository.repository_name}

              </Badge>

              <Badge
                variant={
                  repository.ready_for_rag
                    ? 'success'
                    : 'warning'
                }
              >

                {repository.ready_for_rag
                  ? 'Ready to explore'
                  : 'Needs preparation'}

              </Badge>

            </div>

          </div>

          <Button
            variant="outline"
            icon={RefreshCw}
            loading={refreshing}
            disabled={loading || refreshing}
            onClick={handleRefresh}
          >

            Refresh

          </Button>

        </header>


        {/* File loading error */}

        {error && (

          <Alert
            variant="danger"
            title="Unable to load project files"
          >

            <p>{error}</p>

            <Button
              size="sm"
              variant="outline"
              className="mt-3"
              onClick={() => void reloadFiles()}
            >

              Try again

            </Button>

          </Alert>

        )}


        {/* Repository warnings */}

        {repository.warnings?.length > 0 && (

          <div className="space-y-2 rounded-xl border border-warning/20 bg-warning/5 p-4">

            <div className="flex items-center gap-2 text-xs font-medium text-warning">

              <AlertTriangle size={16} />

              Project information

            </div>

            {repository.warnings.map((warning, index) => (

              <p
                key={index}
                className="text-xs leading-relaxed text-secondary-text"
              >

                {warning}

              </p>

            ))}

          </div>

        )}


        {/* Repository statistics */}

        {analytics ? (

          <RepositoryOverview
            repository={repository}
            analytics={analytics}
            filesAvailable={filesAvailable}
          />

        ) : (

          <Skeleton className="h-40 rounded-xl" />

        )}


        {/* File distribution and explorer */}

        <div className="grid items-start gap-5 xl:grid-cols-[minmax(0,1fr)_minmax(0,1.4fr)]">

          <LanguageDistribution
            distribution={
              analytics?.languageDistribution ?? []
            }
            loading={loading}
            error={error}
          />

          <FileExplorer
            files={files ?? []}
            loading={loading}
            error={error}
          />

        </div>


        {/* Continue exploring */}

        <Card>

          <h2 className="text-base font-semibold">

            What would you like to do next?

          </h2>

          <p className="mt-2 text-sm text-secondary-text">

            Choose how you want to explore your project.

          </p>

          <div className="mt-5 grid gap-3 sm:grid-cols-2 xl:grid-cols-3">

            {features.map((feature) => {

              const Icon = feature.icon

              return (

                <button
                  key={feature.title}
                  type="button"
                  onClick={() => navigate(feature.path)}
                  className="rounded-xl border border-divider bg-elevated/40 p-4 text-left transition-colors hover:border-brand/40"
                >

                  <Icon
                    size={23}
                    className="mb-3 text-lavender"
                  />

                  <p className="text-sm font-medium">

                    {feature.title}

                  </p>

                  <p className="mt-2 text-xs leading-relaxed text-muted-text">

                    {feature.description}

                  </p>

                </button>

              )

            })}

          </div>

        </Card>

      </div>

    </motion.div>

  )

}


export default function OverviewPage() {

  const {
    activeRepositoryId,
    initialized,
    loading,
  } = useRepository()


  if (loading && !initialized) {

    return (

      <div className="space-y-6 p-6">

        <Skeleton className="h-12 w-64" />

        <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">

          {Array.from({ length: 4 }).map((_, index) => (

            <Skeleton
              key={index}
              className="h-32 rounded-xl"
            />

          ))}

        </div>

        <Skeleton className="h-80 rounded-xl" />

      </div>

    )

  }


  return (

    <RepositoryOverviewContent
      key={activeRepositoryId || 'no-repository'}
    />

  )

}