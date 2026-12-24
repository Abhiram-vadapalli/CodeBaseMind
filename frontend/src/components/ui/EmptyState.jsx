
import { FolderOpen } from 'lucide-react'
import Button from './Button'

export default function EmptyState({
  icon: Icon = FolderOpen,
  title = 'Nothing here yet',
  description,
  actionLabel,
  onAction,
}) {
  return (
    <div className="flex flex-col items-center rounded-2xl border border-dashed border-divider px-6 py-12 text-center">

      <div className="mb-5 rounded-2xl bg-brand/10 p-4 text-lavender">
        <Icon size={30} />
      </div>

      <h3 className="mb-2 text-lg font-semibold">
        {title}
      </h3>

      {description && (
        <p className="mb-5 max-w-sm text-sm leading-relaxed text-secondary-text">
          {description}
        </p>
      )}

      {actionLabel && onAction && (
        <Button onClick={onAction}>
          {actionLabel}
        </Button>
      )}

    </div>
  )
}
