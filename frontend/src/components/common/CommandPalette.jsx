
import {
  useState,
  useEffect,
  useRef,
} from 'react'

import { useNavigate } from 'react-router-dom'

import {
  Search,
  CornerDownLeft,
} from 'lucide-react'

import { NAVIGATION } from '../../constants/navigation'

import useWorkspace from '../../hooks/useWorkspace'

import { Modal } from '../ui'

import { cn } from '../../utils/cn'


function CommandContent({ onClose }) {
  const navigate = useNavigate()

  const inputRef = useRef(null)

  const [query, setQuery] = useState('')

  const [selectedIndex, setSelectedIndex] =
    useState(0)


  const filteredItems = NAVIGATION.filter((item) =>
    `${item.label} ${item.description}`
      .toLowerCase()
      .includes(query.toLowerCase())
  )


  useEffect(() => {
    const frame = requestAnimationFrame(() => {
      inputRef.current?.focus()
    })

    return () => cancelAnimationFrame(frame)
  }, [])


  const selectItem = (item) => {
    if (!item) return

    navigate(item.path)
    onClose()
  }


  const handleKeyDown = (event) => {

    if (event.key === 'ArrowDown') {
      event.preventDefault()

      setSelectedIndex((previous) =>
        Math.min(
          previous + 1,
          Math.max(filteredItems.length - 1, 0)
        )
      )
    }

    if (event.key === 'ArrowUp') {
      event.preventDefault()

      setSelectedIndex((previous) =>
        Math.max(previous - 1, 0)
      )
    }

    if (event.key === 'Enter') {
      event.preventDefault()

      selectItem(filteredItems[selectedIndex])
    }
  }


  return (
    <div>

      <div className="relative mb-5">

        <Search
          size={19}
          className="absolute left-3 top-1/2 -translate-y-1/2 text-lavender"
        />

        <input
          ref={inputRef}
          aria-label="Search workspaces"
          value={query}
          onChange={(event) => {
            setQuery(event.target.value)
            setSelectedIndex(0)
          }}
          onKeyDown={handleKeyDown}
          placeholder="Search workspaces..."
          className="w-full rounded-xl border border-divider bg-void py-3 pl-11 pr-4 text-sm text-primary-text placeholder:text-muted-text"
        />

      </div>


      <p className="mb-3 text-[10px] tracking-widest text-muted-text">
        QUICK NAVIGATION
      </p>


      <div className="max-h-80 space-y-1 overflow-y-auto">

        {filteredItems.map((item, index) => {

          const Icon = item.icon

          return (
            <button
              key={item.id}
              onMouseEnter={() => setSelectedIndex(index)}
              onClick={() => selectItem(item)}
              className={cn(
                'flex w-full items-center gap-3 rounded-xl p-3 text-left',
                selectedIndex === index
                  ? 'bg-brand/15 text-lavender'
                  : 'text-secondary-text hover:bg-elevated'
              )}
            >

              <Icon size={19} className="shrink-0" />

              <div className="min-w-0 flex-1">

                <p className="text-sm font-medium">
                  {item.label}
                </p>

                <p className="mt-1 truncate text-xs text-muted-text">
                  {item.description}
                </p>

              </div>

              {selectedIndex === index && (
                <CornerDownLeft size={15} />
              )}

            </button>
          )
        })}


        {filteredItems.length === 0 && (
          <p className="py-8 text-center text-sm text-muted-text">
            No matching workspaces.
          </p>
        )}

      </div>


      <div className="mt-5 flex flex-wrap gap-4 border-t border-divider pt-4 text-[11px] text-muted-text">

        <span>↑ ↓ Navigate</span>

        <span>Enter Select</span>

        <span>Esc Close</span>

      </div>

    </div>
  )
}


export default function CommandPalette() {
  const {
    commandOpen,
    setCommandOpen,
  } = useWorkspace()


  const close = () => setCommandOpen(false)


  return (
    <Modal
      open={commandOpen}
      onClose={close}
      title="Command palette"
    >

      {commandOpen && (
        <CommandContent onClose={close} />
      )}

    </Modal>
  )
}
