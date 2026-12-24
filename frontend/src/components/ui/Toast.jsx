
import { Toaster } from 'sonner'

export default function Toast() {
  return (
    <Toaster
      theme="dark"
      position="bottom-right"
      richColors
      closeButton
      duration={4000}
      toastOptions={{
        style: {
          background: '#15151f',
          border: '1px solid #29293a',
          color: '#e7e8f3',
          borderRadius: '12px',
        },
      }}
    />
  )
}
