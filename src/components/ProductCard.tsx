import { ShoppingCart, Star, TrendingUp } from 'lucide-react';
import clsx from 'clsx';
import type { Product } from '../services/api';

interface ProductCardProps {
  product: Product;
  rank?: number;
}

const PLATFORM_CONFIG = {
  jd: { name: '京东', color: 'bg-red-500', textColor: 'text-red-400' },
  tmall: { name: '淘宝', color: 'bg-orange-500', textColor: 'text-orange-400' },
  pdd: { name: '拼多多', color: 'bg-pink-500', textColor: 'text-pink-400' },
};

export default function ProductCard({ product, rank }: ProductCardProps) {
  const platform = PLATFORM_CONFIG[product.platform as keyof typeof PLATFORM_CONFIG] || PLATFORM_CONFIG.jd;
  const hasDiscount = product.originalPrice && product.originalPrice > product.price;
  const discountPercent = hasDiscount
    ? Math.round((1 - product.price / product.originalPrice!) * 100)
    : 0;

  const formatSales = (sales: number) => {
    if (sales >= 10000) {
      return `${(sales / 10000).toFixed(1)}万`;
    }
    return sales.toString();
  };

  return (
    <div className="group relative bg-[#1a1a2e] rounded-2xl overflow-hidden border border-white/10 hover:border-cyan-500/50 transition-all duration-300 hover:scale-[1.02] hover:shadow-xl hover:shadow-cyan-500/10">
      {rank && rank <= 3 && (
        <div className={clsx(
          'absolute top-3 left-3 z-10 px-2 py-1 rounded-lg text-xs font-bold text-white',
          rank === 1 && 'bg-gradient-to-r from-yellow-400 to-orange-500',
          rank === 2 && 'bg-gradient-to-r from-gray-300 to-gray-400',
          rank === 3 && 'bg-gradient-to-r from-amber-600 to-amber-700'
        )}>
          TOP {rank}
        </div>
      )}
      <div className="relative h-40 bg-gradient-to-br from-[#16213e] to-[#1a1a2e] flex items-center justify-center overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-r from-cyan-500/5 to-purple-500/5 opacity-0 group-hover:opacity-100 transition-opacity" />
        <div className="w-24 h-24 bg-white/5 rounded-xl flex items-center justify-center backdrop-blur-sm border border-white/10">
          <ShoppingCart className="w-10 h-10 text-gray-500" />
        </div>
        <span className={clsx('absolute top-3 right-3 px-2 py-1 rounded text-xs font-medium text-white', platform.color)}>
          {platform.name}
        </span>
      </div>
      <div className="p-4 space-y-3">
        <h3 className="text-white text-sm font-medium line-clamp-2 group-hover:text-cyan-400 transition-colors">
          {product.name}
        </h3>
        <div className="flex items-center justify-between">
          <div className="flex items-baseline gap-2">
            <span className="text-2xl font-bold text-cyan-400">¥{product.price.toLocaleString()}</span>
            {hasDiscount && (
              <span className="text-xs text-gray-500 line-through">¥{product.originalPrice?.toLocaleString()}</span>
            )}
          </div>
          {hasDiscount && (
            <span className="px-1.5 py-0.5 bg-red-500/20 text-red-400 text-xs rounded">
              -{discountPercent}%
            </span>
          )}
        </div>
        <div className="flex items-center gap-4 text-xs text-gray-400">
          <div className="flex items-center gap-1">
            <TrendingUp className="w-3 h-3" />
            <span>{formatSales(product.sales)}</span>
          </div>
          <div className="flex items-center gap-1">
            <Star className="w-3 h-3 text-yellow-400" />
            <span>{product.rating}</span>
          </div>
        </div>
        <div className="flex items-center justify-between pt-2 border-t border-white/5">
          <span className="text-xs text-gray-500 truncate max-w-[150px]">{product.shop}</span>
          <div className="flex items-center gap-1">
            <div className="w-2 h-2 rounded-full bg-green-500" />
            <span className="text-xs font-medium text-green-400">{product.score.toFixed(1)}</span>
          </div>
        </div>
        <a
          href={product.url}
          target="_blank"
          rel="noopener noreferrer"
          className="block w-full py-2 bg-gradient-to-r from-cyan-500/20 to-purple-500/20 hover:from-cyan-500/30 hover:to-purple-500/30 border border-cyan-500/30 hover:border-cyan-500/50 rounded-lg text-center text-sm text-cyan-400 hover:text-cyan-300 transition-all"
        >
          查看详情 →
        </a>
      </div>
    </div>
  );
}
