'use client'

import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { apiClient } from '@/lib/api-client'
import { BiasMetric } from '@/lib/types/metrics'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { getSeverityColor } from '@/lib/utils'

const feedbackSchema = z.object({
  bias_metric_id: z.number(),
  is_discriminatory: z.enum(['yes', 'no', 'partially']),
  root_cause_analysis: z.string().optional(),
  severity_rating: z.number().min(1).max(5),
  suggested_mitigation: z.string().optional(),
  annotator_name: z.string().optional(),
  annotator_role: z.string().optional(),
})

type FeedbackFormData = z.infer<typeof feedbackSchema>

interface FeedbackFormProps {
  metrics: BiasMetric[]
}

export function FeedbackForm({ metrics }: FeedbackFormProps) {
  const [selectedMetricId, setSelectedMetricId] = useState<number | null>(null)
  const [submitted, setSubmitted] = useState(false)

  const {
    register,
    handleSubmit,
    formState: { errors },
    reset,
  } = useForm<FeedbackFormData>({
    resolver: zodResolver(feedbackSchema),
    defaultValues: {
      severity_rating: 3,
    },
  })

  const onSubmit = async (data: FeedbackFormData) => {
    try {
      await apiClient.post('/feedback/', data)
      setSubmitted(true)
      reset()
      setTimeout(() => setSubmitted(false), 3000)
    } catch (error) {
      console.error('Error submitting feedback:', error)
    }
  }

  const selectedMetric = metrics.find((m) => m.id === selectedMetricId)

  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <Card>
        <CardHeader>
          <CardTitle>Select Bias Finding</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-2">
            {metrics.map((metric) => (
              <button
                key={metric.id}
                onClick={() => setSelectedMetricId(metric.id)}
                className={`w-full text-left p-4 rounded-lg border-2 transition-colors ${
                  selectedMetricId === metric.id
                    ? 'border-blue-500 bg-blue-50'
                    : 'border-gray-200 hover:border-gray-300'
                }`}
              >
                <div className="flex items-center justify-between mb-2">
                  <span className="font-medium text-gray-900">
                    {metric.group1_name} vs {metric.group2_name}
                  </span>
                  <span
                    className={`px-2 py-1 rounded text-xs font-medium capitalize ${getSeverityColor(metric.severity)}`}
                  >
                    {metric.severity}
                  </span>
                </div>
                <p className="text-sm text-gray-600">
                  {metric.dimension.replace('_', ' ')} - Approval Parity: {metric.approval_parity.toFixed(2)}
                </p>
              </button>
            ))}
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Provide Feedback</CardTitle>
        </CardHeader>
        <CardContent>
          {selectedMetric ? (
            <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
              <input type="hidden" {...register('bias_metric_id')} value={selectedMetric.id} />

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Is this discriminatory?
                </label>
                <select
                  {...register('is_discriminatory')}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md"
                >
                  <option value="yes">Yes</option>
                  <option value="no">No</option>
                  <option value="partially">Partially</option>
                </select>
                {errors.is_discriminatory && (
                  <p className="mt-1 text-sm text-red-600">{errors.is_discriminatory.message}</p>
                )}
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Root Cause Analysis
                </label>
                <textarea
                  {...register('root_cause_analysis')}
                  rows={4}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md"
                  placeholder="Explain why this bias occurred..."
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Severity Rating (1-5)
                </label>
                <input
                  type="range"
                  {...register('severity_rating', { valueAsNumber: true })}
                  min="1"
                  max="5"
                  className="w-full"
                />
                <div className="flex justify-between text-xs text-gray-500 mt-1">
                  <span>1 - Low</span>
                  <span>5 - Critical</span>
                </div>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Suggested Mitigation
                </label>
                <textarea
                  {...register('suggested_mitigation')}
                  rows={4}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md"
                  placeholder="Suggest how to fix this bias..."
                />
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Annotator Name
                  </label>
                  <input
                    {...register('annotator_name')}
                    type="text"
                    className="w-full px-3 py-2 border border-gray-300 rounded-md"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Role
                  </label>
                  <input
                    {...register('annotator_role')}
                    type="text"
                    className="w-full px-3 py-2 border border-gray-300 rounded-md"
                    placeholder="e.g., loan_officer"
                  />
                </div>
              </div>

              <button
                type="submit"
                className="w-full bg-blue-600 text-white py-2 px-4 rounded-md hover:bg-blue-700 transition-colors"
              >
                Submit Feedback
              </button>

              {submitted && (
                <div className="bg-green-50 border border-green-200 rounded-md p-3 text-green-800 text-sm">
                  Feedback submitted successfully!
                </div>
              )}
            </form>
          ) : (
            <div className="text-center py-8 text-gray-500">
              Select a bias finding to provide feedback
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  )
}







