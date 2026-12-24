
import { useState } from 'react'

import {
  GitFork,
  FileArchive,
} from 'lucide-react'

import GithubImport from './GithubImport'

import ZipUpload from './ZipUpload'

import {
  Modal,
  Button,
  Alert,
} from '../ui'


function ImportContent({
  onImported,
}) {

  const [method, setMethod] =
    useState(null)


  return (

    <div className="space-y-5">

      {!method ? (

        <>

          <p className="text-sm leading-relaxed text-secondary-text">

            Choose how you want to connect
            your repository to CodebaseMind.

          </p>


          <div className="grid gap-3 sm:grid-cols-2">

            <button
              type="button"
              onClick={() => setMethod('github')}
              className="rounded-xl border border-divider bg-void p-5 text-left transition-colors hover:border-brand/60 hover:bg-brand/5"
            >

              <GitFork
                size={26}
                className="mb-4 text-lavender"
              />

              <h3 className="text-sm font-semibold">
                Import from GitHub
              </h3>

              <p className="mt-2 text-xs leading-relaxed text-muted-text">
                Connect a public GitHub repository
                using its URL.
              </p>

            </button>


            <button
              type="button"
              onClick={() => setMethod('zip')}
              className="rounded-xl border border-divider bg-void p-5 text-left transition-colors hover:border-brand/60 hover:bg-brand/5"
            >

              <FileArchive
                size={26}
                className="mb-4 text-lavender"
              />

              <h3 className="text-sm font-semibold">
                Upload ZIP archive
              </h3>

              <p className="mt-2 text-xs leading-relaxed text-muted-text">
                Import a local repository
                from your computer.
              </p>

            </button>

          </div>


          <Alert variant="info" title="Automatic processing">

            After importing, CodebaseMind will
            parse the source code, generate embeddings
            and verify repository readiness.

          </Alert>

        </>

      ) : (

        <>

          <Alert variant="info">

            Keep this dialog open until the import
            completes. Closing it may cancel the
            frontend request.

          </Alert>

          {method === 'github' ? (

            <GithubImport
              onImported={onImported}
            />

          ) : (

            <ZipUpload
              onImported={onImported}
            />

          )}

        </>

      )}

    </div>

  )

}


export default function RepositoryImportModal({
  open,
  onClose,
  onImported,
}) {

  return (

    <Modal
      open={open}
      onClose={onClose}
      title="Import repository"
      footer={

        <Button
          variant="ghost"
          onClick={onClose}
        >
          Close
        </Button>

      }
    >

      {open && (

        <ImportContent
          onImported={onImported}
        />

      )}

    </Modal>

  )

}
