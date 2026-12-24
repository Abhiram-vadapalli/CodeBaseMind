
import { useId } from 'react'
import { cn } from '../../utils/cn'

export default function Input({
  label,
  error,
  icon: Icon,
  className,
  id,
  ...props
}) {
  const generatedId = useId()
  const inputId = id || generatedId

  return (
    <div className="w-full">

      {label && (
        <label
          htmlFor={inputId}
          className="mb-2 block text-sm font-medium text-primary-text"
        >
          {label}
        </label>
      )}

      <div className="relative">

        {Icon && (
          <Icon
            size={17}
            className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-muted-text"
          />
        )}

        <input
          {...props}
          id={inputId}
          aria-invalid={Boolean(error)}
          aria-describedby={
            error ? `${inputId}-error` : undefined
          }
          className={cn(
            'w-full rounded-xl border bg-void px-4 py-3',
            'text-sm text-primary-text',
            'placeholder:text-muted-text',
            'transition-colors focus:border-brand',
            'disabled:opacity-50',
            error ? 'border-danger' : 'border-divider',
            Icon && 'pl-10',
            className
          )}
        />

      </div>

      {error && (
        <p
          id={`${inputId}-error`}
          className="mt-2 text-xs text-danger"
        >
          {error}
        </p>
      )}

    </div>
  )
}
