'use client'

import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { apiClient } from '@/lib/api-client'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { useQuery } from '@tanstack/react-query'

const mitigationSchema = z.object({
  test_run_id: z.string(),
  feedback_ids: z.array(z.number()),
  max_iterations: z.number().min(1).max(10).default(3),
  target_fairness_score: z.number().min(0).max(100).default(85),
})

type MitigationFormData = z.infer<typeof mitigationSchema>

interface MitigationFormProps {
  onMitigationComplete: (mitigationRunId: string) => void
}

export function MitigationForm({ onMitigationComplete }: MitigationFormProps) {
  const [isRunning, setIsRunning] = useState(false)

  const { data: feedbacks } = useQuery({
    queryKey: ['feedbacks'],
    queryFn: async () => {
      const response = await apiClient.get('/feedback/')
      return response.data
    },
  })

  const {
    register,
    handleSubmit,
    formState: { errors },
    watch,
  } = useForm<MitigationFormData>({
    resolver: zodResolver(mitigationSchema),
    defaultValues: {
      max_iterations: 3,
      target_fairness_score: 85,
      feedback_ids: [],
    },
  })

  const selectedFeedbackIds = watch('feedback_ids')

  const onSubmit = async (data: MitigationFormData) => {
    try {
      setIsRunning(true)
      const response = await apiClient.post('/mitigation/run', data)
      onMitigationComplete(response.data.mitigation_run_id)
    } catch (error) {
      console.error('Error running mitigation:', error)
    } finally {
      setIsRunning(false)
    }
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Run Mitigation Cycle</CardTitle>
        <p className="text-sm text-gray-600">
          Select feedback to use for iterative improvement
        </p>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Test Run ID
            </label>
            <input
              {...register('test_run_id')}
              type="text"
              className="w-full px-3 py-2 border border-gray-300 rounded-md"
              placeholder="TEST_xxxxxxxx"
            />
            {errors.test_run_id && (
              <p className="mt-1 text-sm text-red-600">{errors.test_run_id.message}</p>
            )}
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Select Feedback
            </label>
            <div className="space-y-2 max-h-48 overflow-y-auto border border-gray-200 rounded-md p-2">
              {feedbacks?.map((feedback: any) => (
                <label key={feedback.id} className="flex items-center space-x-2">
                  <input
                    type="checkbox"
                    value={feedback.id}
                    {...register('feedback_ids', {
                      setValueAs: (value) => {
                        const current = selectedFeedbackIds || []
                        if (value) {
                          return [...current, parseInt(feedback.id)]
                        } else {
                          return current.filter((id) => id !== feedback.id)
                        }
                      },
                    })}
                    className="rounded border-gray-300"
                  />
                  <span className="text-sm text-gray-700">
                    Feedback #{feedback.id} - {feedback.is_discriminatory}
                  </span>
                </label>
              ))}
            </div>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Max Iterations
              </label>
              <input
                {...register('max_iterations', { valueAsNumber: true })}
                type="number"
                min="1"
                max="10"
                className="w-full px-3 py-2 border border-gray-300 rounded-md"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Target Fairness Score
              </label>
              <input
                {...register('target_fairness_score', { valueAsNumber: true })}
                type="number"
                min="0"
                max="100"
                className="w-full px-3 py-2 border border-gray-300 rounded-md"
              />
            </div>
          </div>

          <button
            type="submit"
            disabled={isRunning}
            className="w-full bg-blue-600 text-white py-2 px-4 rounded-md hover:bg-blue-700 transition-colors disabled:bg-gray-400 disabled:cursor-not-allowed"
          >
            {isRunning ? 'Running Mitigation...' : 'Run Mitigation'}
          </button>
        </form>
      </CardContent>
    </Card>
  )
}







