'use client'

import SourceBadge from './SourceBadge'

interface Citation {
  source_type: string
  source_id: string
  source_url: string
}

interface AnswerCardProps {
  answer: string
  citations: Citation[]
}

export default function AnswerCard({ answer, citations }: AnswerCardProps) {
  return (
    <div className="space-y-6">
      <div className="bg-white rounded-lg border border-slate-200 p-6 shadow-sm">
        <h2 className="text-lg font-semibold text-slate-900 mb-4">Answer</h2>
        <p className="text-slate-700 leading-relaxed whitespace-pre-wrap">
          {answer}
        </p>
      </div>

      {citations.length > 0 && (
        <div className="bg-white rounded-lg border border-slate-200 p-6 shadow-sm">
          <h3 className="text-lg font-semibold text-slate-900 mb-4">
            Sources ({citations.length})
          </h3>
          <div className="space-y-3">
            {citations.map((citation, idx) => (
              <SourceBadge key={idx} citation={citation} />
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
