
import { BrainCircuit } from 'lucide-react'


function NetworkVisual() {

  const nodes = [
    { x: 60, y: 70, label: 'main.py' },
    { x: 205, y: 35, label: 'API' },
    { x: 350, y: 80, label: 'React' },
    { x: 40, y: 205, label: 'Database' },
    { x: 370, y: 205, label: 'RAG' },
    { x: 80, y: 330, label: 'GitHub' },
    { x: 210, y: 365, label: 'Embeddings' },
    { x: 345, y: 330, label: 'Vector DB' },
  ]

  return (

    <div className="relative mx-auto w-full max-w-lg">

      <svg
        viewBox="0 0 420 400"
        className="w-full overflow-visible"
        aria-hidden="true"
      >

        <defs>

          <radialGradient id="networkGlow">

            <stop
              offset="0%"
              stopColor="#6366f1"
              stopOpacity="0.25"
            />

            <stop
              offset="100%"
              stopColor="#6366f1"
              stopOpacity="0"
            />

          </radialGradient>

          <linearGradient id="networkLine">

            <stop
              offset="0%"
              stopColor="#818cf8"
            />

            <stop
              offset="100%"
              stopColor="#22d3ee"
              stopOpacity="0.3"
            />

          </linearGradient>

        </defs>


        <circle
          cx="210"
          cy="200"
          r="190"
          fill="url(#networkGlow)"
        />


        {[65, 100, 140, 180].map(radius => (

          <circle
            key={radius}
            cx="210"
            cy="200"
            r={radius}
            fill="none"
            stroke="#818cf8"
            strokeOpacity="0.12"
            strokeDasharray="5 8"
          />

        ))}


        {nodes.map((node, index) => (

          <g key={node.label}>

            <line
              x1="210"
              y1="200"
              x2={node.x}
              y2={node.y}
              stroke="url(#networkLine)"
              strokeWidth="1.5"
              strokeOpacity="0.65"
            />

            <circle
              cx={node.x}
              cy={node.y}
              r="23"
              fill="#111b34"
              stroke="#6366f1"
              strokeOpacity="0.6"
            />

            <circle
              cx={node.x}
              cy={node.y}
              r="6"
              fill="#a5b4fc"
            />

            <circle
              r="3"
              fill="#67e8f9"
              className="motion-reduce:hidden"
            >

              <animateMotion
                dur={`${3 + index * 0.4}s`}
                repeatCount="indefinite"
                path={`M210 200 L${node.x} ${node.y}`}
              />

            </circle>

            <text
              x={node.x}
              y={node.y + 39}
              fill="#94a3b8"
              textAnchor="middle"
              fontSize="11"
            >
              {node.label}
            </text>

          </g>

        ))}


        <rect
          x="170"
          y="160"
          width="80"
          height="80"
          rx="22"
          fill="#312e81"
          stroke="#818cf8"
          strokeWidth="2"
        />

        <text
          x="210"
          y="209"
          fill="#e0e7ff"
          fontSize="28"
          fontWeight="bold"
          textAnchor="middle"
        >
          AI
        </text>

      </svg>

    </div>

  )

}


export default function AuthLayout({
  title,
  subtitle,
  children,
}) {

  return (

    <div className="relative min-h-screen overflow-hidden bg-[#070b14] text-white">

      {/* Background lighting */}

      <div
        aria-hidden="true"
        className="pointer-events-none absolute -left-48 -top-48 h-[600px] w-[600px] rounded-full bg-indigo-600/15 blur-[140px]"
      />

      <div
        aria-hidden="true"
        className="pointer-events-none absolute -bottom-48 -right-48 h-[600px] w-[600px] rounded-full bg-cyan-600/10 blur-[150px]"
      />


      {/* Background grid */}

      <div
        aria-hidden="true"
        className="pointer-events-none absolute inset-0 opacity-[0.05]"
        style={{
          backgroundImage:
            'linear-gradient(#94a3b8 1px, transparent 1px), linear-gradient(90deg, #94a3b8 1px, transparent 1px)',
          backgroundSize: '48px 48px',
        }}
      />


      <div className="relative z-10 grid min-h-screen lg:grid-cols-2">


        {/* Left branding panel */}

        <section className="hidden flex-col justify-between border-r border-white/10 p-12 lg:flex xl:p-16">

          <div className="flex items-center gap-3">

            <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-gradient-to-br from-indigo-500 to-violet-700 shadow-lg shadow-indigo-500/20">

              <BrainCircuit size={27} />

            </div>

            <div>

              <h1 className="text-xl font-bold tracking-tight">
                CodebaseMind
              </h1>

              <p className="text-xs text-slate-400">
                Repository Intelligence
              </p>

            </div>

          </div>


          <NetworkVisual />


          <div>

            <div className="mb-5 inline-flex items-center gap-2 rounded-full border border-indigo-500/20 bg-indigo-500/10 px-4 py-2 text-xs text-indigo-300">

              <span className="h-2 w-2 rounded-full bg-indigo-400 motion-safe:animate-pulse" />

              AI-powered developer workspace

            </div>

            <h2 className="text-4xl font-bold leading-tight tracking-tight xl:text-5xl">

              Understand your code.

              <span className="mt-2 block bg-gradient-to-r from-indigo-400 via-violet-400 to-cyan-400 bg-clip-text text-transparent">
                Build with intelligence.
              </span>

            </h2>

            <p className="mt-5 max-w-lg text-base leading-relaxed text-slate-400">

              Explore complex repositories, investigate bugs,
              understand dependencies and accelerate developer
              onboarding with intelligent AI assistance.

            </p>


            <div className="mt-8 flex flex-wrap gap-3">

              {[
                'Hybrid RAG',
                'Code Intelligence',
                'Impact Analysis',
                'AI Assistant',
              ].map(feature => (

                <span
                  key={feature}
                  className="rounded-lg border border-white/10 bg-white/5 px-3 py-2 text-xs text-slate-300"
                >
                  {feature}
                </span>

              ))}

            </div>

          </div>


          <p className="mt-10 text-xs text-slate-600">

            CodebaseMind — Intelligent software engineering.

          </p>

        </section>


        {/* Right authentication panel */}

        <section className="flex min-h-screen items-center justify-center px-5 py-12 sm:px-10">

          <div className="w-full max-w-md">


            {/* Mobile branding */}

            <div className="mb-8 text-center lg:hidden">

              <div className="mx-auto mb-4 flex h-16 w-16 items-center justify-center rounded-2xl bg-gradient-to-br from-indigo-500 to-violet-700">

                <BrainCircuit size={34} />

              </div>

              <h1 className="text-2xl font-bold">
                CodebaseMind
              </h1>

              <p className="mt-2 text-sm text-slate-400">
                AI-powered Repository Intelligence
              </p>

            </div>


            <div className="rounded-3xl border border-white/10 bg-slate-900/60 p-7 shadow-2xl shadow-black/30 backdrop-blur-xl sm:p-9">

              <div className="mb-8">

                <div className="mb-4 h-1 w-12 rounded-full bg-gradient-to-r from-indigo-500 to-cyan-400" />

                <h2 className="text-3xl font-bold tracking-tight">

                  {title}

                </h2>

                <p className="mt-3 text-sm leading-relaxed text-slate-400">

                  {subtitle}

                </p>

              </div>

              {children}

            </div>


            <p className="mt-7 text-center text-xs text-slate-500">

              Understand code. Build with confidence.

            </p>

          </div>

        </section>

      </div>

    </div>

  )

}


export const inputClass =
  'w-full rounded-xl border border-slate-700/80 bg-[#0b1120]/80 px-4 py-3.5 text-sm text-white placeholder:text-slate-500 outline-none transition focus:border-indigo-500 focus:ring-4 focus:ring-indigo-500/10 disabled:opacity-50'


export const buttonClass =
  'w-full rounded-xl bg-gradient-to-r from-indigo-600 to-violet-600 px-4 py-3.5 text-sm font-semibold text-white shadow-lg shadow-indigo-500/20 transition hover:brightness-110 active:scale-[0.99] disabled:cursor-not-allowed disabled:opacity-50'


export function AuthMessage({ error, success }) {

  return (

    <>

      {error && (

        <div
          role="alert"
          className="mb-5 rounded-xl border border-red-500/20 bg-red-500/10 p-4 text-sm leading-relaxed text-red-300"
        >

          {error}

        </div>

      )}


      {success && (

        <div
          role="status"
          className="mb-5 rounded-xl border border-emerald-500/20 bg-emerald-500/10 p-4 text-sm leading-relaxed text-emerald-300"
        >

          {success}

        </div>

      )}

    </>

  )

}


export function getErrorMessage(error) {

  const detail = error.response?.data?.detail

  if (typeof detail === 'string') {

    return detail

  }

  if (Array.isArray(detail)) {

    return detail.map(item => item.msg).join(', ')

  }

  return error.message || 'Something went wrong.'

}
