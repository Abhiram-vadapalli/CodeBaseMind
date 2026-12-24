import { cn } from '../../utils/cn'


const variants = {

  default:
    'border-divider bg-elevated text-secondary-text',

  brand:
    'border-brand/25 bg-brand/10 text-lavender',

  success:
    'border-success/20 bg-success/10 text-success',

  warning:
    'border-warning/20 bg-warning/10 text-warning',

  danger:
    'border-danger/20 bg-danger/10 text-danger',

  info:
    'border-info/20 bg-info/10 text-info',

}


export default function Badge({

  children,

  variant = 'default',

  dot = false,

  className,

  ...props

}) {

  return (

    <span

      {...props}

      className={cn(

        'inline-flex max-w-full items-center gap-1.5',

        'rounded-full border px-2.5 py-1',

        'text-xs font-medium leading-tight',

        'break-words',

        variants[variant] || variants.default,

        className

      )}

    >

      {dot && (

        <span

          aria-hidden="true"

          className="h-1.5 w-1.5 shrink-0 rounded-full bg-current"

        />

      )}

      <span className="min-w-0 break-words">

        {children}

      </span>

    </span>

  )

}