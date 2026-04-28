'use client'

import { useState } from 'react'
import QueryInput from '@/components/QueryInput'
import AnswerCard from '@/components/AnswerCard'

interface Citation {
  source_type: string
  source_id: string
  source_url: string
}

interface QueryResponse {
  answer: string
  citations: Citation[]
}

export default function Home() {
  const [loading, setLoading] = useState(false)
  const [response, setResponse] = useState<QueryResponse | null>(null)
  const [error, setError] = useState<string | null>(null)

  const handleQuery = async (question: string) => {
    setLoading(true)
    setError(null)
    setResponse(null)

    try {
      const res = await fetch('/api/query', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ question }),
      })

      if (!res.ok) {
        throw new Error(`Query failed: ${res.statusText}`)
      }

      const data = await res.json()
      setResponse(data)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unknown error')
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="space-y-8">
      <header className="text-center space-y-2">
        <h1 className="text-4xl font-bold text-slate-900">
          Handoff Intelligence
        </h1>
        <p className="text-lg text-slate-600">
          Ask about your project's technical decisions, powered by AI
        </p>
      </header>

      <QueryInput onSubmit={handleQuery} disabled={loading} />

      {error && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4 text-red-700">
          {error}
        </div>
      )}

      {response && (
        <AnswerCard answer={response.answer} citations={response.citations} />
      )}
    </main>
  )
}
