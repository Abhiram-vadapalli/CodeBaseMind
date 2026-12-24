import {

  CircleCheck,

  CircleAlert,

  TriangleAlert,

  Info,

} from 'lucide-react'

import { cn } from '../../utils/cn'


const variants = {

  success: {

    icon: CircleCheck,

    style:
      'border-success/20 bg-success/5',

    accent:
      'text-success',

  },

  warning: {

    icon: TriangleAlert,

    style:
      'border-warning/20 bg-warning/5',

    accent:
      'text-warning',

  },

  danger: {

    icon: CircleAlert,

    style:
      'border-danger/20 bg-danger/5',

    accent:
      'text-danger',

  },

  info: {

    icon: Info,

    style:
      'border-info/20 bg-info/5',

    accent:
      'text-info',

  },

}


export default function Alert({

  title,

  children,

  variant = 'info',

  className,

  ...props

}) {

  const config =
    variants[variant] || variants.info

  const Icon = config.icon


  return (

    <div

      {...props}

      role={
        variant === 'danger'
          ? 'alert'
          : 'status'
      }

      className={cn(

        'flex min-w-0 items-start gap-3',

        'rounded-xl border p-3 sm:p-4',

        config.style,

        className

      )}

    >

      <Icon

        size={19}

        aria-hidden="true"

        className={cn(

          'mt-0.5 shrink-0',

          config.accent

        )}

      />


      <div className="min-w-0 flex-1">

        {title && (

          <h4

            className={cn(

              'mb-1 text-sm font-semibold leading-snug',

              config.accent

            )}

          >

            {title}

          </h4>

        )}


        <div className="break-words text-sm leading-relaxed text-secondary-text">

          {children}

        </div>

      </div>

    </div>

  )

}