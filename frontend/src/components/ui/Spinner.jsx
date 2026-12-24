
import { LoaderCircle } from 'lucide-react'
import { cn } from '../../utils/cn'

export default function Spinner({
  size = 24,
  message,
  className,
}) {
  return (
    <div
      role="status"
      className={cn(
        'flex flex-col items-center justify-center gap-3',
        className
      )}
    >
      <LoaderCircle
        size={size}
        className="animate-spin text-lavender"
      />

      <span
        className={
          message
            ? 'text-sm text-secondary-text'
            : 'sr-only'
        }
      >
        {message || 'Loading'}
      </span>

    </div>
  )
}
