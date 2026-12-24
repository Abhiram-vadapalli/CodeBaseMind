
import { cn } from '../../utils/cn'

export default function Skeleton({
  className,
  ...props
}) {
  return (
    <div
      {...props}
      aria-hidden="true"
      className={cn(
        'animate-pulse rounded-lg bg-elevated',
        className
      )}
    />
  )
}
