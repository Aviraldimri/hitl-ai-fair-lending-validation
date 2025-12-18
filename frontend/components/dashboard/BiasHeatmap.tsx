'use client'

import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { getSeverityColor } from '@/lib/utils'

interface BiasHeatmapProps {
  heatmapData: Record<string, Record<string, number>>
}

export function BiasHeatmap({ heatmapData }: BiasHeatmapProps) {
  const dimensions = Object.keys(heatmapData)
  const severities = ['low', 'medium', 'high', 'critical']

  return (
    <Card>
      <CardHeader>
        <CardTitle>Bias Heatmap</CardTitle>
        <p className="text-sm text-gray-600">
          Severity distribution across test dimensions
        </p>
      </CardHeader>
      <CardContent>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr>
                <th className="text-left p-2 font-medium text-gray-700">Dimension</th>
                {severities.map((severity) => (
                  <th
                    key={severity}
                    className="text-center p-2 font-medium text-gray-700 capitalize"
                  >
                    {severity}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {dimensions.map((dimension) => (
                <tr key={dimension} className="border-t border-gray-200">
                  <td className="p-2 font-medium text-gray-900 capitalize">
                    {dimension.replace('_', ' ')}
                  </td>
                  {severities.map((severity) => {
                    const count = heatmapData[dimension]?.[severity] || 0
                    return (
                      <td key={severity} className="p-2 text-center">
                        <span
                          className={`inline-block px-3 py-1 rounded-full text-sm font-medium ${getSeverityColor(severity)}`}
                        >
                          {count}
                        </span>
                      </td>
                    )
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </CardContent>
    </Card>
  )
}







