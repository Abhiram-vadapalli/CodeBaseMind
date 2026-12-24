
import { useId } from 'react'
import { cn } from '../../utils/cn'

export default function Textarea({
  label,
  error,
  rows = 5,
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
          className="mb-2 block text-sm font-medium"
        >
          {label}
        </label>
      )}

      <textarea
        {...props}
        id={inputId}
        rows={rows}
        aria-invalid={Boolean(error)}
        aria-describedby={
          error ? `${inputId}-error` : undefined
        }
        className={cn(
          'w-full resize-y rounded-xl border bg-void p-4',
          'text-sm text-primary-text',
          'placeholder:text-muted-text',
          'focus:border-brand',
          error ? 'border-danger' : 'border-divider',
          className
        )}
      />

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
