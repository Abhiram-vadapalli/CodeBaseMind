import {
  useEffect,
  useRef,
  useState,
} from 'react'

import {
  Outlet,
  useLocation,
} from 'react-router-dom'

import {
  AnimatePresence,
  motion,
  useReducedMotion,
} from 'framer-motion'

import Sidebar from './Sidebar'
import Topbar from './Topbar'
import ContextPanel from './ContextPanel'

import CommandPalette from '../common/CommandPalette'

import useWorkspace from '../../hooks/useWorkspace'



function useDialogState(dialogRef, open) {

  useEffect(() => {

    const dialog = dialogRef.current

    if (!dialog) return

    if (open && !dialog.open) {

      dialog.showModal()

    } else if (!open && dialog.open) {

      dialog.close()

    }

  }, [dialogRef, open])

}


export default function AppLayout() {

  const location = useLocation()

  const isWorkspacePage = location.pathname === '/'

  const reduceMotion = useReducedMotion()

  const mobileDialogRef = useRef(null)

  const contextDialogRef = useRef(null)

  const [mobileContextOpen, setMobileContextOpen] =
    useState(false)


  const {

    contextOpen,

    mobileSidebarOpen,

    setMobileSidebarOpen,

  } = useWorkspace()


  useDialogState(
    mobileDialogRef,
    mobileSidebarOpen
  )

  useDialogState(
    contextDialogRef,
    mobileContextOpen
  )


  // Close drawers when navigating between workspaces.

  useEffect(() => {

    setMobileSidebarOpen(false)

    setMobileContextOpen(false)

  }, [
    location.pathname,
    setMobileSidebarOpen,
  ])


  // Close mobile drawers when desktop layouts become available.

  useEffect(() => {

    const sidebarMedia = window.matchMedia(
      '(min-width: 1024px)'
    )

    const contextMedia = window.matchMedia(
      '(min-width: 1280px)'
    )


    const handleSidebarResize = (event) => {

      if (event.matches) {

        setMobileSidebarOpen(false)

      }

    }


    const handleContextResize = (event) => {

      if (event.matches) {

        setMobileContextOpen(false)

      }

    }


    sidebarMedia.addEventListener(
      'change',
      handleSidebarResize
    )

    contextMedia.addEventListener(
      'change',
      handleContextResize
    )


    return () => {

      sidebarMedia.removeEventListener(
        'change',
        handleSidebarResize
      )

      contextMedia.removeEventListener(
        'change',
        handleContextResize
      )

    }

  }, [setMobileSidebarOpen])


  const openMobileContext = () => {

    setMobileSidebarOpen(false)

    setMobileContextOpen(true)

  }


  return (

    <div className="flex h-dvh min-w-0 overflow-hidden bg-void text-primary-text">


      {/* Desktop sidebar */}

      <div className="hidden h-full shrink-0 lg:block">

        <Sidebar />

      </div>


      {/* Mobile navigation drawer */}

      <dialog

        id="mobile-navigation"

        ref={mobileDialogRef}

        aria-label="Mobile navigation"

        onCancel={(event) => {

          event.preventDefault()

          setMobileSidebarOpen(false)

        }}

        onClose={() => {

          setMobileSidebarOpen(false)

        }}

        onClick={(event) => {

          if (event.target === event.currentTarget) {

            setMobileSidebarOpen(false)

          }

        }}

        className="
          fixed inset-y-0 left-0 right-auto
          m-0 h-dvh max-h-none
          w-70 max-w-[90vw]
          overflow-hidden border-0
          bg-sidebar p-0 text-primary-text
          backdrop:bg-black/70
        "

      >

        <Sidebar mobile />

      </dialog>


      {/* Main application */}

      <div className="flex min-h-0 min-w-0 flex-1 flex-col">

        <Topbar

          mobileContextOpen={mobileContextOpen}

          onOpenMobileContext={openMobileContext}

        />


        <div className="flex min-h-0 min-w-0 flex-1">


          {/* Workspace content */}

          <main
  id="main-workspace"
  key={location.pathname}
  className={`
    min-h-0 min-w-0 flex-1
    ${
      isWorkspacePage
        ? 'overflow-hidden'
        : 'overflow-y-auto overscroll-y-contain'
    }
  `}
>
  <motion.div
    initial={
      reduceMotion
        ? false
        : { opacity: 0, y: 4 }
    }
    animate={{
      opacity: 1,
      y: 0,
    }}
    transition={{
      duration: reduceMotion ? 0 : 0.18,
    }}
    className={
      isWorkspacePage
        ? 'flex h-full min-h-0 min-w-0 flex-col overflow-hidden'
        : 'min-h-full min-w-0'
    }
  >
    <Outlet />
  </motion.div>
</main>


          {/* Desktop context panel */}

          <div className="hidden h-full shrink-0 xl:block">

            <AnimatePresence initial={false}>

              {contextOpen && (

                <motion.div

                  initial={{
                    width: 0,
                    opacity: 0,
                  }}

                  animate={{
                    width: 288,
                    opacity: 1,
                  }}

                  exit={{
                    width: 0,
                    opacity: 0,
                  }}

                  transition={{
                    duration: reduceMotion ? 0 : 0.2,
                  }}

                  className="h-full overflow-hidden"

                >

                  <ContextPanel />

                </motion.div>

              )}

            </AnimatePresence>

          </div>

        </div>

      </div>


      {/* Mobile and tablet context drawer */}

      <dialog

        id="mobile-context"

        ref={contextDialogRef}

        aria-label="Repository context and AI evidence"

        onCancel={(event) => {

          event.preventDefault()

          setMobileContextOpen(false)

        }}

        onClose={() => {

          setMobileContextOpen(false)

        }}

        onClick={(event) => {

          if (event.target === event.currentTarget) {

            setMobileContextOpen(false)

          }

        }}

        className="
          fixed inset-y-0 right-0 left-auto
          m-0 ml-auto h-dvh max-h-none
          w-90 max-w-[95vw]
          overflow-hidden border-0
          bg-sidebar p-0 text-primary-text
          backdrop:bg-black/70
        "

      >

        {mobileContextOpen && (

          <ContextPanel

            mobile

            onClose={() => setMobileContextOpen(false)}

          />

        )}

      </dialog>


      {/* Global command palette */}

      <CommandPalette />

    </div>

  )

}