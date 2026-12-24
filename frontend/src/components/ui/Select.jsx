
import { useId } from 'react'
import { ChevronDown } from 'lucide-react'

import { cn } from '../../utils/cn'

export default function Select({
  label,
  options = [],
  placeholder,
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

      <div className="relative">

        <select
          {...props}
          id={inputId}
          className={cn(
            'w-full appearance-none rounded-xl',
            'border border-divider bg-void',
            'px-4 py-3 pr-10 text-sm',
            'text-primary-text focus:border-brand',
            className
          )}
        >

          {placeholder && (
            <option value="" disabled>
              {placeholder}
            </option>
          )}

          {options.map((option) => (
            <option
              key={option.value}
              value={option.value}
            >
              {option.label}
            </option>
          ))}

        </select>

        <ChevronDown
          size={17}
          className="pointer-events-none absolute right-3 top-1/2 -translate-y-1/2 text-muted-text"
        />

      </div>

    </div>
  )
}
