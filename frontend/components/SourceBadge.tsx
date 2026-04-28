'use client'

interface Citation {
  source_type: string
  source_id: string
  source_url: string
}

interface SourceBadgeProps {
  citation: Citation
}

export default function SourceBadge({ citation }: SourceBadgeProps) {
  const sourceColors: Record<string, { bg: string; text: string; border: string }> = {
    github: {
      bg: 'bg-gray-100',
      text: 'text-gray-700',
      border: 'border-gray-300',
    },
    jira: {
      bg: 'bg-blue-100',
      text: 'text-blue-700',
      border: 'border-blue-300',
    },
    confluence: {
      bg: 'bg-purple-100',
      text: 'text-purple-700',
      border: 'border-purple-300',
    },
  }

  const colors = sourceColors[citation.source_type] || sourceColors.github

  return (
    <a
      href={citation.source_url}
      target="_blank"
      rel="noopener noreferrer"
      className={`block p-3 rounded-lg border ${colors.border} ${colors.bg} ${colors.text} hover:opacity-75 transition-opacity`}
    >
      <div className="flex items-center justify-between">
        <div className="flex-1">
          <p className="font-semibold">
            {citation.source_type.charAt(0).toUpperCase() + citation.source_type.slice(1)}
          </p>
          <p className="text-sm opacity-75">{citation.source_id}</p>
        </div>
        <span className="text-xl">→</span>
      </div>
    </a>
  )
}
