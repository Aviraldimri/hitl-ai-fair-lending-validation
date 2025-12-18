'use client'

import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { TopFinding } from '@/lib/types/metrics'
import { getSeverityColor } from '@/lib/utils'
import { AlertTriangle } from 'lucide-react'

interface TopFindingsProps {
  findings: TopFinding[]
}

export function TopFindings({ findings }: TopFindingsProps) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Top Findings</CardTitle>
        <p className="text-sm text-gray-600">
          Critical bias issues requiring attention
        </p>
      </CardHeader>
      <CardContent>
        <div className="space-y-4">
          {findings.length === 0 ? (
            <p className="text-gray-500 text-center py-8">No findings available</p>
          ) : (
            findings.map((finding) => (
              <div
                key={finding.id}
                className={`p-4 rounded-lg border-2 ${getSeverityColor(finding.severity)}`}
              >
                <div className="flex items-start justify-between mb-2">
                  <div className="flex items-center space-x-2">
                    <AlertTriangle className="h-5 w-5" />
                    <span className="font-semibold capitalize">{finding.severity}</span>
                  </div>
                  <span className="text-sm text-gray-600 capitalize">
                    {finding.dimension.replace('_', ' ')}
                  </span>
                </div>
                <p className="text-sm text-gray-700 mb-2">{finding.description}</p>
                <div className="flex items-center space-x-4 text-xs text-gray-600">
                  <span>
                    {finding.group1_name}: {finding.group1_value.toFixed(2)}
                  </span>
                  <span>vs</span>
                  <span>
                    {finding.group2_name}: {finding.group2_value.toFixed(2)}
                  </span>
                </div>
              </div>
            ))
          )}
        </div>
      </CardContent>
    </Card>
  )
}







