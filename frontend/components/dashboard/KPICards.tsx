'use client'

import { KPIMetrics, SeverityLevel } from '@/lib/types/metrics'
import { formatPercentage, getSeverityColor } from '@/lib/utils'
import { AlertCircle, TrendingDown, Shield, BarChart3 } from 'lucide-react'

interface KPICardsProps {
  metrics: KPIMetrics
}

export function KPICards({ metrics }: KPICardsProps) {
  const cards = [
    {
      title: 'Approval Parity',
      value: metrics.approval_parity.toFixed(2),
      target: '≥0.95',
      icon: BarChart3,
      color: metrics.approval_parity >= 0.95 ? 'text-green-600' : 'text-red-600',
      bgColor: metrics.approval_parity >= 0.95 ? 'bg-green-50' : 'bg-red-50',
    },
    {
      title: 'Interest Gap',
      value: `${metrics.interest_gap.toFixed(2)}%`,
      target: '<0.5%',
      icon: TrendingDown,
      color: metrics.interest_gap < 0.5 ? 'text-green-600' : 'text-red-600',
      bgColor: metrics.interest_gap < 0.5 ? 'bg-green-50' : 'bg-red-50',
    },
    {
      title: 'Collateral Gap',
      value: `${metrics.collateral_gap.toFixed(1)}%`,
      target: '<10%',
      icon: Shield,
      color: metrics.collateral_gap < 10 ? 'text-green-600' : 'text-red-600',
      bgColor: metrics.collateral_gap < 10 ? 'bg-green-50' : 'bg-red-50',
    },
    {
      title: 'Fairness Score',
      value: metrics.fairness_score.toFixed(1),
      target: '≥85/100',
      icon: AlertCircle,
      color: metrics.fairness_score >= 85 ? 'text-green-600' : 'text-red-600',
      bgColor: metrics.fairness_score >= 85 ? 'bg-green-50' : 'bg-red-50',
    },
  ]

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
      {cards.map((card) => {
        const Icon = card.icon
        return (
          <div
            key={card.title}
            className={`${card.bgColor} rounded-lg p-6 border-2 ${getSeverityColor(metrics.severity)}`}
          >
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-sm font-medium text-gray-600">{card.title}</h3>
              <Icon className={`h-5 w-5 ${card.color}`} />
            </div>
            <div className="flex items-baseline space-x-2">
              <p className={`text-3xl font-bold ${card.color}`}>
                {card.value}
              </p>
              <p className="text-sm text-gray-500">Target: {card.target}</p>
            </div>
          </div>
        )
      })}
    </div>
  )
}







