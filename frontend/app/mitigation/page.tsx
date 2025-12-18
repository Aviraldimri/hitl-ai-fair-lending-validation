'use client'

import { useState } from 'react'
import { MitigationForm } from '@/components/mitigation/MitigationForm'
import { ComparisonTable } from '@/components/mitigation/ComparisonTable'
import { useQuery } from '@tanstack/react-query'
import { apiClient } from '@/lib/api-client'
import { Loader2 } from 'lucide-react'

export default function MitigationPage() {
  const [mitigationRunId, setMitigationRunId] = useState<string | null>(null)

  const { data: mitigationHistory, isLoading } = useQuery({
    queryKey: ['mitigation', mitigationRunId],
    queryFn: async () => {
      if (!mitigationRunId) return null
      const response = await apiClient.get(`/mitigation/history/${mitigationRunId}`)
      return response.data
    },
    enabled: !!mitigationRunId,
  })

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Bias Mitigation</h1>
        <p className="text-gray-600">
          Iterative improvement of fairness through GenAI-powered prompt refinement
        </p>
      </div>

      <MitigationForm onMitigationComplete={setMitigationRunId} />

      {mitigationRunId && (
        <div className="mt-8">
          {isLoading ? (
            <div className="flex items-center justify-center h-64">
              <Loader2 className="h-8 w-8 animate-spin text-blue-600" />
              <span className="ml-2 text-gray-600">Loading mitigation results...</span>
            </div>
          ) : (
            mitigationHistory && <ComparisonTable data={mitigationHistory} />
          )}
        </div>
      )}
    </div>
  )
}







