
import { motion } from 'framer-motion'
import { Sparkles } from 'lucide-react'

export default function PageHeader({
  title,
  description,
  eyebrow = 'Intelligence workspace',
  icon: Icon = Sparkles,
  actions,
}) {
  return (
    <motion.header
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
      className="mb-8 flex flex-wrap items-start justify-between gap-4"
    >

      <div>

        <div className="mb-3 inline-flex items-center gap-2 rounded-full border border-brand/20 bg-brand/10 px-3 py-1.5 text-xs text-lavender">

          <Icon size={14} />

          {eyebrow}

        </div>

        <h1 className="text-3xl font-semibold tracking-tight text-primary-text">
          {title}
        </h1>

        {description && (
          <p className="mt-2 max-w-2xl text-sm leading-relaxed text-secondary-text">
            {description}
          </p>
        )}

      </div>

      {actions && (
        <div className="flex flex-wrap gap-2">
          {actions}
        </div>
      )}

    </motion.header>
  )
}
