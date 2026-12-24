
import {
  NavLink,
  useNavigate,
} from 'react-router-dom'

import {
  BrainCircuit,
  PanelLeftClose,
  PanelLeftOpen,
  Plus,
  FolderGit2,
  ChevronsUpDown,
  RefreshCw,
  X,
} from 'lucide-react'

import {
  motion,
  useReducedMotion,
} from 'framer-motion'
import {
  NAVIGATION,
  NAVIGATION_GROUPS,
} from '../../constants/navigation'

import useWorkspace from '../../hooks/useWorkspace'

import { cn } from '../../utils/cn'

import useRepository from '../../hooks/useRepository'


export default function Sidebar({ mobile = false }) {

  const navigate = useNavigate()

  const reduceMotion = useReducedMotion()

  const {
  sidebarCollapsed,
  toggleSidebar,
  backendStatus,
  checkBackend,
  setMobileSidebarOpen,
} = useWorkspace()

const {
  repositories,
  activeRepository,
  selectRepository,
  loading: repositoriesLoading,
  initialized: repositoriesInitialized,
} = useRepository()

  const collapsed = mobile
    ? false
    : sidebarCollapsed


  const statusConfig = {
    checking: {
      label: 'Connecting...',
      color: 'bg-warning',
    },
    connected: {
      label: 'Backend connected',
      color: 'bg-success',
    },
    disconnected: {
      label: 'Backend offline',
      color: 'bg-danger',
    },
  }

const status =
  statusConfig[backendStatus] ||
  statusConfig.checking

  const goToRepositories = () => {
    navigate('/repositories')
    setMobileSidebarOpen(false)
  }


  return (
    <motion.aside

  initial={false}

  animate={{

    width: mobile
      ? '100%'
      : collapsed
        ? 76
        : 260,

  }}

  transition={{

    duration:
      mobile || reduceMotion
        ? 0
        : 0.22,

  }}

  className={cn(

    'flex h-full min-h-0 shrink-0 flex-col',

    'overflow-hidden border-r border-divider',

    'bg-sidebar',

    mobile && 'w-full'

  )}

>

      {/* Branding */}

<div className="flex h-16 shrink-0 items-center gap-3 border-b border-divider px-4 lg:h-18">
        <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-brand shadow-glow">
          <BrainCircuit size={23} className="text-white" />
        </div>

        {!collapsed && (
          <div className="min-w-0 flex-1">

            <div className="text-lg font-semibold tracking-tight">
              codebase
              <span className="text-lavender">mind</span>
            </div>

            <div className="text-[9px] tracking-widest text-muted-text">
              REPOSITORY INTELLIGENCE
            </div>

          </div>
        )}

        {mobile && (

  <button

    type="button"

    aria-label="Close navigation"

    onClick={() => setMobileSidebarOpen(false)}

    className="
      flex h-9 w-9 shrink-0
      items-center justify-center
      rounded-lg text-muted-text
      hover:bg-elevated
      hover:text-primary-text
    "

  >

    <X size={18} />

  </button>

)}

      </div>


      {/* Repository selector */}

      <div className="className=
  w-full min-w-0 appearance-none
  truncate rounded-xl
  border border-divider bg-panel
  py-3 pl-10 pr-8
  text-xs text-primary-text
  transition-colors
  hover:border-border-hover
  disabled:opacity-50
">

        {!collapsed ? (
          <>

            <div className="mb-2 flex items-center justify-between">

              <span className="text-[10px] font-medium tracking-wider text-muted-text">
                ACTIVE REPOSITORY
              </span>

              <button
                aria-label="Import repository"
                onClick={goToRepositories}
                className="rounded-md p-1 text-muted-text hover:bg-elevated hover:text-lavender"
              >
                <Plus size={15} />
              </button>

            </div>

            <div className="relative">

              <FolderGit2
                size={17}
                className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-lavender"
              />

              <select
  aria-label="Active repository"
  value={activeRepository?.repository_id || ''}
  disabled={
    repositoriesLoading &&
    !repositoriesInitialized
  }
  onChange={(event) =>
    selectRepository(event.target.value || null)
  }
  className="w-full appearance-none rounded-xl border border-divider bg-panel py-3 pl-10 pr-8 text-xs text-primary-text"
>

                <option value="">
  {repositoriesLoading && !repositoriesInitialized
    ? 'Loading repositories...'
    : 'No repository selected'}
</option>

                {repositories.map((repository) => (
                  <option
                    key={repository.repository_id}
                    value={repository.repository_id}
                  >
                    {repository.repository_name ||
                      repository.name ||
                      repository.repository_id}
                  </option>
                ))}


              </select>

              <ChevronsUpDown
                size={14}
                className="pointer-events-none absolute right-3 top-1/2 -translate-y-1/2 text-muted-text"
              />

            </div>
            {activeRepository && (

  <div className="mt-3 flex items-center gap-2 px-1">

    <span
      className={`size-1.5 shrink-0 rounded-full ${
        activeRepository.ready_for_rag
          ? 'bg-success'
          : activeRepository.status === 'error'
            ? 'bg-danger'
            : 'bg-warning'
      }`}
    />

    <span className="text-[10px] text-muted-text">

      {activeRepository.ready_for_rag
        ? 'Ready for AI analysis'
        : activeRepository.status === 'error'
          ? 'Repository requires attention'
          : 'Processing required'}

    </span>

  </div>

)}

          </>
        ) : (
          <button
            title="Manage repositories"
            aria-label="Manage repositories"
            onClick={goToRepositories}
            className="flex h-11 w-full items-center justify-center rounded-xl border border-divider bg-panel text-lavender"
          >
            <FolderGit2 size={21} />
          </button>
        )}

      </div>


      {/* Navigation */}

      <nav
        aria-label="Main navigation"
className="
  min-h-0 flex-1
  overflow-y-auto overflow-x-hidden
  overscroll-y-contain
  px-3 py-4
"      >

        {NAVIGATION_GROUPS.map((group) => (

          <div key={group.id} className="mb-6">

            {!collapsed && (
              <p className="mb-2 px-3 text-[10px] font-medium tracking-widest text-muted-text">
                {group.label}
              </p>
            )}

            <div className="space-y-1">

              {NAVIGATION.filter(
                (item) => item.group === group.id
              ).map((item) => {

                const Icon = item.icon

                return (
                  <NavLink
                    key={item.id}
                    to={item.path}
                    end={item.path === '/'}
                    title={collapsed ? item.label : undefined}
                    aria-label={item.label}
                    onClick={() => setMobileSidebarOpen(false)}
                    className={({ isActive }) =>
                      cn(
                        'relative flex items-center gap-3',
                        'rounded-xl px-3 py-3 text-sm',
                        'transition-colors',
                        collapsed && 'justify-center',
                        isActive
                          ? 'bg-brand/15 text-lavender'
                          : 'text-secondary-text hover:bg-elevated hover:text-primary-text'
                      )
                    }
                  >

                    {({ isActive }) => (
                      <>

                        {isActive && (
                          <span className="absolute left-0 h-6 w-0.75 rounded-r-full bg-lavender" />
                        )}

                        <Icon
                          size={19}
                          className="shrink-0"
                        />

                        {!collapsed && (
<span className="min-w-0 truncate text-[13px]">                            {item.label}
                          </span>
                        )}

                      </>
                    )}

                  </NavLink>
                )
              })}

            </div>

          </div>

        ))}

      </nav>


      {/* Backend status */}

      <div className="shrink-0 border-t border-divider p-3">

        <div
          role="status"
          title={status.label}
          className={cn(
            'flex items-center gap-2 rounded-lg p-3',
            collapsed && 'justify-center'
          )}
        >

          <span
            className={cn(
              'h-2 w-2 shrink-0 rounded-full',
              status.color
            )}
          />

          {!collapsed && (
            <>
              <span className="flex-1 text-xs text-secondary-text">
                {status.label}
              </span>

              <button
                aria-label="Check backend connection"
                onClick={() => checkBackend()}
                disabled={backendStatus === 'checking'}
                className="text-muted-text hover:text-lavender"
              >
                <RefreshCw
                  size={13}
                  className={
                    backendStatus === 'checking'
                      ? 'animate-spin'
                      : ''
                  }
                />
              </button>
            </>
          )}

        </div>

        {!mobile && (
          <button
            onClick={toggleSidebar}
            aria-label={
              collapsed
                ? 'Expand sidebar'
                : 'Collapse sidebar'
            }
            className="mt-2 flex w-full items-center justify-center gap-2 rounded-lg p-2.5 text-xs text-muted-text hover:bg-elevated hover:text-primary-text"
          >

            {collapsed ? (
              <PanelLeftOpen size={19} />
            ) : (
              <>
                <PanelLeftClose size={17} />
                Collapse sidebar
              </>
            )}

          </button>
        )}

      </div>

    </motion.aside>
  )
}
