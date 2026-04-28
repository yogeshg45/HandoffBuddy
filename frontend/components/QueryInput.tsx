'use client'

import { useState } from 'react'

interface QueryInputProps {
  onSubmit: (question: string) => void
  disabled: boolean
}

export default function QueryInput({ onSubmit, disabled }: QueryInputProps) {
  const [question, setQuestion] = useState('')

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (question.trim()) {
      onSubmit(question)
      setQuestion('')
    }
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div className="relative">
        <textarea
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Ask a question about your project... e.g., 'Why did we migrate from REST to GraphQL?'"
          disabled={disabled}
          className="w-full px-4 py-3 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-blue-500 resize-none disabled:bg-slate-100 disabled:text-slate-500"
          rows={3}
        />
      </div>
      <button
        type="submit"
        disabled={disabled || !question.trim()}
        className="w-full bg-blue-600 hover:bg-blue-700 disabled:bg-slate-400 text-white font-semibold py-2 px-4 rounded-lg transition-colors"
      >
        {disabled ? 'Searching...' : 'Ask Agent'}
      </button>
    </form>
  )
}
