import type { Metadata } from 'next'
import './globals.css'

export const metadata: Metadata = {
  title: 'Handoff Intelligence Agent',
  description: 'AI-powered project knowledge retrieval across GitHub, Jira, and Confluence',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body className="bg-gradient-to-br from-slate-50 to-slate-100 min-h-screen">
        <div className="max-w-4xl mx-auto py-12 px-4">
          {children}
        </div>
      </body>
    </html>
  )
}
