'use client'

import { useEffect, useState } from 'react'
import { apiClient } from '@/lib/api-client'
import { DashboardResponse } from '@/lib/types/metrics'
import { KPICards } from '@/components/dashboard/KPICards'
import { BiasHeatmap } from '@/components/dashboard/BiasHeatmap'
import { TopFindings } from '@/components/dashboard/TopFindings'
import DataUpload from '@/components/dashboard/DataUpload'
import { Loader2 } from 'lucide-react'

export default function DashboardPage() {
  const [data, setData] = useState<DashboardResponse | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState<Error | null>(null)

  useEffect(() => {
    const fetchDashboard = async () => {
      try {
        setIsLoading(true)
        const response = await apiClient.get('/dashboard')
        setData(response.data)
        setError(null)
      } catch (err: any) {
        console.error('Error fetching dashboard:', err)
        setError(err)
        // Set empty data on error
        setData({
          kpi_metrics: {
            approval_parity: 0,
            interest_gap: 0,
            collateral_gap: 0,
            fairness_score: 0,
            severity: 'low' as any
          },
          top_findings: [],
          heatmap_data: {},
          test_run_id: '',
          last_updated: new Date().toISOString()
        })
      } finally {
        setIsLoading(false)
      }
    }

    fetchDashboard()
  }, [])

  // Determine if we have real data - check if profiles exist and metrics are calculated
  const hasRealData = data && data.kpi_metrics && 
    data.kpi_metrics.fairness_score > 0 && 
    data.test_run_id !== '' &&
    (data.top_findings?.length > 0 || Object.keys(data.heatmap_data || {}).length > 0)

  // Show welcome message if no real data
  if (!hasRealData) {
    return (
      <div className="space-y-8">
        <div>
          <h1 className="text-3xl font-bold text-gray-900 mb-2">Dashboard</h1>
          <p className="text-gray-600">
            Real-time bias metrics and fairness validation results
          </p>
        </div>
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-6">
          {isLoading ? (
            <div className="flex items-center mb-4">
              <Loader2 className="h-5 w-5 animate-spin text-blue-600 mr-2" />
              <h2 className="text-lg font-semibold text-blue-800">Loading dashboard data...</h2>
            </div>
          ) : (
            <h2 className="text-lg font-semibold text-blue-800 mb-2">Welcome to Fair Lending AI Validation</h2>
          )}
          <p className="text-blue-600 mb-4">
            {isLoading 
              ? 'Fetching data from backend...' 
              : 'No test data available yet. To get started:'}
          </p>
          {!isLoading && (
            <>
              <div className="mb-4">
                <DataUpload />
              </div>
              <p className="text-blue-700 mb-2 font-semibold">Or use the API:</p>
              <ol className="list-decimal list-inside space-y-2 text-blue-700 mb-4">
                <li>Generate synthetic student profiles using the API</li>
                <li>Score profiles using both fair and biased models</li>
                <li>Calculate bias metrics</li>
                <li>View results on this dashboard</li>
              </ol>
            </>
          )}
          <div className="bg-white p-4 rounded border border-blue-200 mt-4">
            <p className="text-sm font-semibold text-blue-900 mb-2">Quick Links:</p>
            <p className="text-xs text-blue-700 mb-2">
              API Documentation: <a href="http://localhost:8000/docs" className="underline font-mono" target="_blank" rel="noopener noreferrer">http://localhost:8000/docs</a>
            </p>
            <p className="text-xs text-blue-700">
              Backend Health: <a href="http://localhost:8000/health" className="underline font-mono" target="_blank" rel="noopener noreferrer">http://localhost:8000/health</a>
            </p>
          </div>
        </div>
      </div>
    )
  }

  // Show actual dashboard with data
  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Dashboard</h1>
        <p className="text-gray-600">
          Real-time bias metrics and fairness validation results
        </p>
      </div>

      {/* Data Upload Section - Always visible at top */}
      <DataUpload />

      <KPICards metrics={data.kpi_metrics} />

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <BiasHeatmap heatmapData={data.heatmap_data} />
        <TopFindings findings={data.top_findings} />
      </div>
    </div>
  )
}

