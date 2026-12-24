import {
  motion,
  useReducedMotion,
} from 'framer-motion'

import { LoaderCircle } from 'lucide-react'

import { cn } from '../../utils/cn'


const variants = {

  primary:
    'bg-brand text-white hover:bg-brand-hover shadow-glow',

  secondary:
    'border border-divider bg-elevated text-primary-text hover:border-border-hover hover:bg-surface-hover',

  outline:
    'border border-brand/50 text-lavender hover:border-lavender/50 hover:bg-brand/10',

  ghost:
    'text-secondary-text hover:bg-elevated hover:text-primary-text',

  danger:
    'border border-danger/25 bg-danger/10 text-danger hover:bg-danger/20',

}


const sizes = {

  sm: 'min-h-9 px-3 py-2 text-xs',

  md: 'min-h-10 px-4 py-2.5 text-sm',

  lg: 'min-h-12 px-6 py-3 text-base',

  icon: 'h-10 w-10 shrink-0 p-0',

}


export default function Button({

  children,

  variant = 'primary',

  size = 'md',

  loading = false,

  disabled = false,

  icon: Icon,

  className,

  type = 'button',

  ...props

}) {

  const reduceMotion = useReducedMotion()

  const unavailable = disabled || loading


  return (

    <motion.button

      {...props}

      type={type}

      disabled={unavailable}

      aria-busy={loading}

      whileTap={
        unavailable || reduceMotion
          ? undefined
          : { scale: 0.98 }
      }

      className={cn(

        'inline-flex items-center justify-center gap-2',

        'rounded-xl font-medium leading-tight',

        'transition-colors duration-150',

        'disabled:cursor-not-allowed disabled:opacity-50',

        '[&_svg]:shrink-0',

        variants[variant] || variants.primary,

        sizes[size] || sizes.md,

        className

      )}

    >

      {loading ? (

        <LoaderCircle
          size={17}
          className="shrink-0 animate-spin"
          aria-hidden="true"
        />

      ) : (

        Icon && (

          <Icon
            size={17}
            aria-hidden="true"
          />

        )

      )}

      {children}

    </motion.button>

  )

}