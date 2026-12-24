import {
  motion,
  useReducedMotion,
} from 'framer-motion'

import { cn } from '../../utils/cn'


export default function Card({

  children,

  className,

  hover = false,

  ...props

}) {

  const reduceMotion = useReducedMotion()


  return (

    <motion.div

      {...props}

      whileHover={
        hover && !reduceMotion
          ? { y: -2 }
          : undefined
      }

      className={cn(

        'glass-panel min-w-0 rounded-2xl',

        'p-4 sm:p-5',

        'transition-colors duration-150',

        hover && 'hover:border-brand/40',

        className

      )}

    >

      {children}

    </motion.div>

  )

}


export function CardHeader({

  children,

  className,

}) {

  return (

    <div
      className={cn(
        'mb-4 min-w-0',
        className
      )}
    >

      {children}

    </div>

  )

}


export function CardTitle({

  children,

  className,

}) {

  return (

    <h3

      className={cn(

        'font-semibold leading-snug',

        'tracking-tight text-primary-text',

        className

      )}

    >

      {children}

    </h3>

  )

}


export function CardDescription({

  children,

  className,

}) {

  return (

    <p

      className={cn(

        'mt-1 text-sm leading-relaxed',

        'text-secondary-text',

        className

      )}

    >

      {children}

    </p>

  )

}