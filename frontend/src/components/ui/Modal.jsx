
import {
  useEffect,
  useId,
  useRef,
} from 'react'

import { X } from 'lucide-react'

export default function Modal({
  open,
  onClose,
  title,
  children,
  footer,
}) {
  const dialogRef = useRef(null)
  const titleId = useId()

  useEffect(() => {
    const dialog = dialogRef.current

    if (!dialog) return

    if (open && !dialog.open) {
      dialog.showModal()
    } else if (!open && dialog.open) {
      dialog.close()
    }
  }, [open])

  return (
    <dialog
      ref={dialogRef}
      aria-labelledby={titleId}
      onCancel={(event) => {
        event.preventDefault()
        onClose()
      }}
      onClick={(event) => {
        if (event.target === event.currentTarget) {
          onClose()
        }
      }}
      className="m-auto w-[calc(100%-2rem)] max-w-lg rounded-2xl border border-divider bg-panel p-0 text-primary-text shadow-panel backdrop:bg-black/70 backdrop:backdrop-blur-sm"
    >

      <div className="p-6">

        <header className="mb-5 flex items-center justify-between gap-4">

          <h2
            id={titleId}
            className="text-lg font-semibold"
          >
            {title}
          </h2>

          <button
            type="button"
            aria-label="Close dialog"
            onClick={onClose}
            className="rounded-lg p-2 text-muted-text hover:bg-elevated hover:text-primary-text"
          >
            <X size={20} />
          </button>

        </header>

        <div className="text-sm text-secondary-text">
          {children}
        </div>

        {footer && (
          <footer className="mt-6 flex flex-wrap justify-end gap-3">
            {footer}
          </footer>
        )}

      </div>

    </dialog>
  )
}
