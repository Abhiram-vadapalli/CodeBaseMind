
import {
  PanelRightClose,
  FolderGit2,
  FileCode2,
  BrainCircuit,
  Database,
  Layers,
  GitFork,
  FileArchive,
  GitCommitHorizontal,
  History,
  LoaderCircle,
} from 'lucide-react'

import useWorkspace from '../../hooks/useWorkspace'

import useRepository from '../../hooks/useRepository'

import useChat from '../../hooks/useChat'

import SourceEvidence from '../chat/SourceEvidence'

import { APP_CONFIG } from '../../constants/appConfig'

import {
  Badge,
  Button,
} from '../ui'


function SectionHeading({ icon: Icon, children }) {

  return (

    <div className="mb-3 flex items-center gap-2">

      <Icon
        size={15}
        className="text-lavender"
      />

      <h3 className="text-[10px] font-semibold uppercase tracking-wider text-muted-text">

        {children}

      </h3>

    </div>

  )

}


function Metric({ label, value }) {

  return (

<div className="flex min-w-0 flex-1 items-center justify-between gap-2 py-1.5">
<span className="min-w-0 break-words text-xs text-secondary-text">
        {label}

      </span>


<span className="shrink-0 text-xs font-medium tabular-nums text-primary-text">
        {value ?? '—'}

      </span>

    </div>

  )

}

export default function ContextPanel({

  mobile = false,

  onClose,

}) {

  const { toggleContext } = useWorkspace()


  const handleClose = () => {

    if (onClose) {

      onClose()

      return

    }

    toggleContext()

  }


  const {
    activeRepository,
    isRepositoryReady,
  } = useRepository()


  const {
    evidenceMessage,
    sources,
    memorySources,
    isGeneratingForActiveRepository,
  } = useChat()


  const SourceIcon =

    activeRepository?.source === 'github'

      ? GitFork

      : FileArchive


  return (

<aside

  aria-label="Repository context"

  className={`
    flex h-full min-h-0 min-w-0
    shrink-0 flex-col
    border-l border-divider bg-sidebar

    ${mobile ? 'w-full' : 'w-72'}
  `}

>
      {/* Panel header */}

      <header className="flex shrink-0 items-center justify-between border-b border-divider px-4 py-3">

        <div>

          <h2 className="text-sm font-semibold">

            Context

          </h2>

          <p className="mt-1 text-[10px] text-muted-text">

            Repository and AI evidence

          </p>

        </div>


        <Button
          size="icon"
          variant="ghost"
          onClick={handleClose}
          aria-label="Close context panel"
          title="Close context panel"
        >

          <PanelRightClose size={18} />

        </Button>

      </header>


<div className="
  min-h-0 min-w-0 flex-1
  space-y-6 overflow-y-auto
  overflow-x-hidden
  overscroll-y-contain p-4
">
        {/* Active repository */}

        <section>

          <SectionHeading icon={FolderGit2}>

            Active repository

          </SectionHeading>


          {activeRepository ? (

            <div className="space-y-3">

              <div className="rounded-xl border border-divider bg-panel p-3">

                <div className="flex items-start gap-2">

                  <SourceIcon
                    size={18}
                    className="mt-0.5 shrink-0 text-lavender"
                  />


                  <div className="min-w-0">

                    <p className="break-all text-xs font-medium">

                      {activeRepository.repository_name
                        || activeRepository.repository_id}

                    </p>


                    <p className="mt-1 text-[10px] text-muted-text">

                      {activeRepository.source === 'github'
                        ? 'GitHub repository'
                        : 'ZIP repository'}

                    </p>

                  </div>

                </div>


                <div className="mt-3">

                  <Badge
                    variant={
                      isRepositoryReady
                        ? 'success'
                        : activeRepository.status === 'error'
                          ? 'danger'
                          : 'warning'
                    }
                  >

                    {isRepositoryReady
                      ? 'Ready for RAG'
                      : activeRepository.status
                        || 'Not processed'}

                  </Badge>

                </div>


                {activeRepository.branch && (

                  <div className="mt-3 flex items-center gap-2 text-[11px] text-secondary-text">

<GitFork

  size={13}

  className="shrink-0"

  aria-hidden="true"

/>

<span className="min-w-0 break-all">

  {activeRepository.branch}

</span>

                  </div>

                )}

              </div>


              <div className="rounded-xl border border-divider bg-panel p-3">

                <Metric
                  label="Source files"
                  value={
                    activeRepository.total_files
                    ?? activeRepository.file_count
                  }
                />

                <Metric
                  label="Code chunks"
                  value={activeRepository.total_chunks}
                />

                <Metric
                  label="Indexed chunks"
                  value={activeRepository.indexed_chunks}
                />

                <Metric
                  label="Matched chunks"
                  value={activeRepository.matched_chunks}
                />

              </div>


              <div>

                <p className="mb-1 text-[10px] text-muted-text">

                  Repository ID

                </p>


                <p className="break-all font-mono text-[10px] text-secondary-text">

                  {activeRepository.repository_id}

                </p>

              </div>


              {activeRepository.warnings?.length > 0 && (

                <div className="rounded-lg border border-warning/20 bg-warning/5 p-3 text-[11px] leading-relaxed text-warning">

                  {activeRepository.warnings[0]}

                </div>

              )}

            </div>

          ) : (

            <div className="rounded-xl border border-dashed border-divider p-4 text-center">

              <FolderGit2
                size={24}
                className="mx-auto mb-3 text-muted-text"
              />


              <p className="text-xs text-secondary-text">

                No repository selected

              </p>


              <p className="mt-2 text-[11px] leading-relaxed text-muted-text">

                Import or select a repository to
                view its context.

              </p>

            </div>

          )}

        </section>


        {/* Source evidence */}

        <section>

          <SectionHeading icon={FileCode2}>

            Source evidence

          </SectionHeading>


          {isGeneratingForActiveRepository && (

            <div className="mb-3 flex items-center gap-2 rounded-xl border border-brand/20 bg-brand/5 p-3">

              <LoaderCircle
                size={16}
                className="shrink-0 animate-spin text-lavender"
              />


              <p className="text-[11px] text-secondary-text">

                Retrieving evidence for the current question...

              </p>

            </div>

          )}


          {evidenceMessage ? (

            <div>

              <div className="mb-3 rounded-xl border border-divider bg-panel p-3">

                <p className="mb-2 text-[10px] font-medium uppercase tracking-wider text-muted-text">

                  Selected AI response

                </p>


                <div className="flex items-center gap-2">

                  <FileCode2
                    size={15}
                    className="text-lavender"
                  />

                  <Metric
                    label="Code references"
                    value={sources.length}
                  />

                </div>


                <div className="flex items-center gap-2">

                  <GitCommitHorizontal
                    size={15}
                    className="text-lavender"
                  />

                  <Metric
                    label="Git references"
                    value={evidenceMessage.gitSourcesCount}
                  />

                </div>


                <div className="flex items-center gap-2">

                  <History
                    size={15}
                    className="text-lavender"
                  />

                  <Metric
                    label="Decision references"
                    value={evidenceMessage.decisionSourcesCount}
                  />

                </div>


                <Metric
                  label="Memory references"
                  value={memorySources.length}
                />


                {evidenceMessage.gitSourcesCount > 0 && (

                  <div className="mt-3">

                    <Badge
                      variant={
                        evidenceMessage.snapshotVerified
                          ? 'success'
                          : 'warning'
                      }
                    >

                      {evidenceMessage.snapshotVerified
                        ? 'Snapshot verified'
                        : 'Snapshot unverified'}

                    </Badge>

                  </div>

                )}

              </div>


              <SourceEvidence
                key={evidenceMessage.id}
                message={evidenceMessage}
                compact
                defaultExpanded
              />

            </div>

          ) : (

            <div className="rounded-xl border border-dashed border-divider p-4 text-center">

              <FileCode2
                size={24}
                className="mx-auto mb-3 text-muted-text"
              />


              <p className="text-xs text-secondary-text">

                No sources retrieved

              </p>


              <p className="mt-2 text-[11px] leading-relaxed text-muted-text">

                {isRepositoryReady

                  ? 'Ask a question to retrieve supporting source evidence.'

                  : 'Select a processed repository to enable source retrieval.'}

              </p>

            </div>

          )}

        </section>


        {/* AI engine */}

        <section>

          <SectionHeading icon={BrainCircuit}>

            AI engine

          </SectionHeading>


          <div className="space-y-3 rounded-xl border border-divider bg-panel p-3">

            <div className="flex items-start gap-2">

              <BrainCircuit
                size={18}
                className="shrink-0 text-lavender"
              />


              <div>

                <p className="text-xs font-medium">

                  {APP_CONFIG.aiModel}

                </p>


                <p className="mt-1 text-[10px] text-muted-text">

                  {APP_CONFIG.aiProvider} inference

                </p>

              </div>

            </div>


            <div className="border-t border-divider pt-3">

              <div className="flex items-start gap-2">

                <Layers
                  size={16}
                  className="shrink-0 text-lavender"
                />


                <div>

                  <p className="text-xs font-medium">

                    Hybrid retrieval

                  </p>


                  <p className="mt-1 text-[10px] leading-relaxed text-muted-text">

                    Semantic + BM25 + RRF

                  </p>

                </div>

              </div>

            </div>


            <div className="border-t border-divider pt-3">

              <div className="flex items-start gap-2">

                <Database
                  size={16}
                  className="shrink-0 text-lavender"
                />


                <div>

                  <p className="text-xs font-medium">

                    Repository memory

                  </p>


                  <p className="mt-1 text-[10px] leading-relaxed text-muted-text">

                    Git history and documented decisions,
                    when available.

                  </p>

                </div>

              </div>

            </div>


            <Badge variant="brand">

              Configured model

            </Badge>

          </div>

        </section>

      </div>


      {/* Footer */}

      <footer className="shrink-0 border-t border-divider p-4">

        <p className="text-[10px] leading-relaxed text-muted-text">

          Retrieved evidence supports verification.
          AI-generated claims may still be inaccurate.

        </p>

      </footer>

    </aside>

  )

}
