import { Package } from 'lucide-react';
import ProductCard from './ProductCard';
import type { Product } from '../services/api';

interface ProductListProps {
  products: Product[];
  loading?: boolean;
}

export default function ProductList({ products, loading }: ProductListProps) {
  if (loading) {
    return (
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {[...Array(6)].map((_, i) => (
          <div key={i} className="bg-[#1a1a2e] rounded-2xl overflow-hidden animate-pulse">
            <div className="h-40 bg-[#16213e]" />
            <div className="p-4 space-y-3">
              <div className="h-4 bg-[#16213e] rounded w-3/4" />
              <div className="h-4 bg-[#16213e] rounded w-1/2" />
              <div className="h-6 bg-[#16213e] rounded w-1/3" />
            </div>
          </div>
        ))}
      </div>
    );
  }

  if (products.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center py-20 text-center">
        <div className="w-24 h-24 bg-[#1a1a2e] rounded-full flex items-center justify-center mb-6">
          <Package className="w-12 h-12 text-gray-600" />
        </div>
        <h3 className="text-xl font-semibold text-gray-300 mb-2">暂无商品数据</h3>
        <p className="text-gray-500">输入关键词开始搜索，或加载示例数据</p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-bold text-white">
          共找到 <span className="text-cyan-400">{products.length}</span> 件商品
        </h2>
        <div className="flex items-center gap-2 text-sm text-gray-400">
          <span>按</span>
          <span className="text-cyan-400 font-medium">价格升序</span>
          <span>排列</span>
        </div>
      </div>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {products.map((product, index) => (
          <ProductCard key={product.id} product={product} rank={index + 1} />
        ))}
      </div>
    </div>
  );
}
