'use client'

import { useQuery } from '@tanstack/react-query'
import { apiClient } from '@/lib/api-client'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Loader2 } from 'lucide-react'

interface ProfileComparisonProps {
  metricId: number
}

export function ProfileComparison({ metricId }: ProfileComparisonProps) {
  // This would fetch profile comparisons for the selected metric
  // For now, we'll show a placeholder
  return (
    <Card>
      <CardHeader>
        <CardTitle>Profile Comparison</CardTitle>
        <p className="text-sm text-gray-600">
          Fair vs. Biased scoring comparison for selected metric
        </p>
      </CardHeader>
      <CardContent>
        <div className="text-center py-8 text-gray-500">
          Profile comparison details will be displayed here
        </div>
      </CardContent>
    </Card>
  )
}







