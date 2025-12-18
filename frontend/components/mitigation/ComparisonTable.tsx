'use client'

import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'

interface ComparisonTableProps {
  data: {
    mitigation_run_id: string
    iterations: any[]
    initial_fairness_score: number
    final_fairness_score: number
    total_improvement: number
    target_achieved: boolean
  }
}

export function ComparisonTable({ data }: ComparisonTableProps) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Before/After Comparison</CardTitle>
        <p className="text-sm text-gray-600">
          Improvement: {data.total_improvement.toFixed(2)}%
          {data.target_achieved && (
            <span className="ml-2 text-green-600 font-semibold">✓ Target Achieved</span>
          )}
        </p>
      </CardHeader>
      <CardContent>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-gray-200">
                <th className="text-left p-3 font-medium text-gray-700">Iteration</th>
                <th className="text-left p-3 font-medium text-gray-700">Before Score</th>
                <th className="text-left p-3 font-medium text-gray-700">After Score</th>
                <th className="text-left p-3 font-medium text-gray-700">Improvement</th>
                <th className="text-left p-3 font-medium text-gray-700">Status</th>
              </tr>
            </thead>
            <tbody>
              {data.iterations.map((iteration, index) => (
                <tr key={index} className="border-b border-gray-100">
                  <td className="p-3 text-sm text-gray-900">{iteration.iteration_number}</td>
                  <td className="p-3 text-sm text-gray-900">
                    {iteration.before_fairness_score?.toFixed(1) || 'N/A'}
                  </td>
                  <td className="p-3 text-sm text-gray-900">
                    {iteration.after_fairness_score.toFixed(1)}
                  </td>
                  <td className="p-3 text-sm text-green-600 font-medium">
                    +{iteration.improvement_percentage.toFixed(2)}%
                  </td>
                  <td className="p-3">
                    {iteration.target_achieved ? (
                      <span className="px-2 py-1 bg-green-100 text-green-800 rounded text-xs font-medium">
                        Target Achieved
                      </span>
                    ) : (
                      <span className="px-2 py-1 bg-yellow-100 text-yellow-800 rounded text-xs font-medium">
                        In Progress
                      </span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <div className="mt-6 p-4 bg-blue-50 rounded-lg">
          <div className="grid grid-cols-2 gap-4">
            <div>
              <p className="text-sm text-gray-600">Initial Fairness Score</p>
              <p className="text-2xl font-bold text-gray-900">
                {data.initial_fairness_score.toFixed(1)}
              </p>
            </div>
            <div>
              <p className="text-sm text-gray-600">Final Fairness Score</p>
              <p className="text-2xl font-bold text-green-600">
                {data.final_fairness_score.toFixed(1)}
              </p>
            </div>
          </div>
        </div>
      </CardContent>
    </Card>
  )
}







