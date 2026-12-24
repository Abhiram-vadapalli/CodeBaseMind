import {
  useLocation,
  useNavigate,
} from 'react-router-dom'

import {
  Menu,
  Search,
  Plus,
  ChevronRight,
  PanelRightOpen,
  PanelRightClose,
} from 'lucide-react'

import { NAVIGATION } from '../../constants/navigation'

import useWorkspace from '../../hooks/useWorkspace'

import { Button } from '../ui'

import UserMenu from '../auth/UserMenu'



export default function Topbar({

  mobileContextOpen = false,

  onOpenMobileContext,

}) {

  const location = useLocation()

  const navigate = useNavigate()


  const {

    contextOpen,

    toggleContext,

    setCommandOpen,

    mobileSidebarOpen,

    setMobileSidebarOpen,

  } = useWorkspace()


  const currentPage = NAVIGATION.find(

    (item) => item.path === location.pathname

  )


  return (

    <header className="
      flex h-16 shrink-0 items-center
      justify-between gap-2
      border-b border-divider
      bg-sidebar px-2
      sm:gap-3 sm:px-4
      lg:h-18 lg:px-6
    ">


      {/* Navigation and page title */}

      <div className="flex min-w-0 flex-1 items-center gap-1 sm:gap-3">

        <Button

          variant="ghost"

          size="icon"

          className="lg:hidden"

          aria-label="Open navigation"

          aria-controls="mobile-navigation"

          aria-expanded={mobileSidebarOpen}

          onClick={() => setMobileSidebarOpen(true)}

        >

          <Menu size={21} />

        </Button>


        <div className="flex min-w-0 items-center gap-2 text-sm">

          <span className="hidden text-muted-text md:inline">

            Workspace

          </span>


          <ChevronRight

            size={14}

            aria-hidden="true"

            className="hidden shrink-0 text-muted-text md:block"

          />


          <span

            title={currentPage?.label || 'Page not found'}

            className="truncate font-medium text-primary-text"

          >

            {currentPage?.label || 'Page not found'}

          </span>

        </div>

      </div>


      {/* Workspace actions */}

      <div className="flex shrink-0 items-center gap-1 sm:gap-2">

      <UserMenu />

        {/* Command palette */}

        <button

          type="button"

          onClick={() => setCommandOpen(true)}

          aria-label="Open command palette"

          title="Quick search (Ctrl + K)"

          className="
            inline-flex h-10 min-w-10
            items-center justify-center gap-2
            rounded-xl border border-divider
            bg-panel px-2.5 text-xs
            text-secondary-text
            transition-colors
            hover:border-border-hover
            hover:text-primary-text
            sm:px-3
          "

        >

          <Search size={17} aria-hidden="true" />


          <span className="hidden 2xl:inline">

            Quick search

          </span>


          <kbd className="
            hidden rounded border border-divider
            bg-void px-1.5 py-0.5
            text-[10px] md:inline
          ">

            Ctrl K

          </kbd>

        </button>


        {/* Import repository */}

        <Button

          icon={Plus}

          size="sm"

          className="hidden sm:inline-flex"

          onClick={() => navigate('/repositories')}

        >

          Import

        </Button>


        {/* Mobile import button */}

        <Button

          variant="ghost"

          size="icon"

          className="sm:hidden"

          aria-label="Import repository"

          title="Import repository"

          onClick={() => navigate('/repositories')}

        >

          <Plus size={20} />

        </Button>


        {/* Mobile and tablet context */}

        <Button

          variant="ghost"

          size="icon"

          className="xl:hidden"

          aria-label="Open repository context"

          aria-controls="mobile-context"

          aria-expanded={mobileContextOpen}

          title="Repository context"

          onClick={onOpenMobileContext}

        >

          <PanelRightOpen size={20} />

        </Button>


        {/* Desktop context toggle */}

        <Button

          variant="ghost"

          size="icon"

          className="hidden xl:inline-flex"

          aria-label={
            contextOpen
              ? 'Hide context panel'
              : 'Show context panel'
          }

          aria-expanded={contextOpen}

          title={
            contextOpen
              ? 'Hide context panel'
              : 'Show context panel'
          }

          onClick={toggleContext}

        >

          {contextOpen ? (

            <PanelRightClose size={20} />

          ) : (

            <PanelRightOpen size={20} />

          )}

        </Button>

      </div>

    </header>

  )

}