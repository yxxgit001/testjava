import { TrendingUp, DollarSign, Package, ShoppingBag } from 'lucide-react';
import type { Statistics } from '../services/api';

interface StatisticsPanelProps {
  statistics: Statistics;
}

export default function StatisticsPanel({ statistics }: StatisticsPanelProps) {
  const statCards = [
    {
      label: '商品总数',
      value: statistics.total.toString(),
      icon: Package,
      color: 'from-cyan-500 to-cyan-600',
      bgColor: 'bg-cyan-500/10',
    },
    {
      label: '最低价格',
      value: `¥${statistics.minPrice.toLocaleString()}`,
      icon: DollarSign,
      color: 'from-green-500 to-green-600',
      bgColor: 'bg-green-500/10',
    },
    {
      label: '平均价格',
      value: `¥${statistics.avgPrice.toLocaleString()}`,
      icon: TrendingUp,
      color: 'from-purple-500 to-purple-600',
      bgColor: 'bg-purple-500/10',
    },
    {
      label: '最高价格',
      value: `¥${statistics.maxPrice.toLocaleString()}`,
      icon: ShoppingBag,
      color: 'from-orange-500 to-orange-600',
      bgColor: 'bg-orange-500/10',
    },
  ];

  return (
    <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
      {statCards.map((stat, index) => {
        const Icon = stat.icon;
        return (
          <div
            key={index}
            className="bg-[#1a1a2e] rounded-xl p-4 border border-white/10 hover:border-white/20 transition-all group"
          >
            <div className="flex items-start justify-between">
              <div>
                <p className="text-gray-400 text-sm mb-1">{stat.label}</p>
                <p className="text-xl font-bold text-white group-hover:text-cyan-400 transition-colors">
                  {stat.value}
                </p>
              </div>
              <div className={`${stat.bgColor} p-2 rounded-lg`}>
                <Icon className={`w-5 h-5 bg-gradient-to-br ${stat.color} bg-clip-text`} style={{ color: stat.color.split(' ')[0].replace('from-', '') }} />
              </div>
            </div>
          </div>
        );
      })}
    </div>
  );
}
