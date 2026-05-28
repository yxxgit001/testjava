import { useState } from 'react';
import { Search, ShoppingCart, Store, TrendingUp } from 'lucide-react';
import clsx from 'clsx';

interface SearchBarProps {
  onSearch: (keyword: string, platforms: string[]) => void;
  loading?: boolean;
}

const PLATFORMS = [
  { id: 'jd', name: '京东', icon: ShoppingCart, color: 'bg-red-500' },
  { id: 'tmall', name: '淘宝', icon: Store, color: 'bg-orange-500' },
  { id: 'pdd', name: '拼多多', icon: TrendingUp, color: 'bg-pink-500' },
];

export default function SearchBar({ onSearch, loading }: SearchBarProps) {
  const [keyword, setKeyword] = useState('');
  const [selectedPlatforms, setSelectedPlatforms] = useState<string[]>(['jd', 'tmall', 'pdd']);

  const togglePlatform = (platformId: string) => {
    setSelectedPlatforms(prev =>
      prev.includes(platformId)
        ? prev.filter(p => p !== platformId)
        : [...prev, platformId]
    );
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (keyword.trim() && selectedPlatforms.length > 0) {
      onSearch(keyword.trim(), selectedPlatforms);
    }
  };

  return (
    <div className="relative">
      <div className="absolute inset-0 bg-gradient-to-r from-cyan-500 via-purple-500 to-pink-500 opacity-20 blur-xl" />
      <form onSubmit={handleSubmit} className="relative bg-[#1a1a2e]/90 backdrop-blur-xl rounded-2xl p-6 border border-white/10 shadow-2xl">
        <div className="flex flex-col gap-4">
          <div className="flex gap-3">
            <div className="relative flex-1">
              <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
              <input
                type="text"
                value={keyword}
                onChange={(e) => setKeyword(e.target.value)}
                placeholder="输入商品关键词，如：iPhone 15、MacBook Pro"
                className="w-full pl-12 pr-4 py-3 bg-[#16213e] border border-white/10 rounded-xl text-white placeholder-gray-500 focus:outline-none focus:border-cyan-500/50 focus:ring-2 focus:ring-cyan-500/20 transition-all"
              />
            </div>
            <button
              type="submit"
              disabled={loading || !keyword.trim() || selectedPlatforms.length === 0}
              className={clsx(
                'px-8 py-3 bg-gradient-to-r from-cyan-500 to-purple-500 rounded-xl font-semibold text-white transition-all',
                'hover:from-cyan-400 hover:to-purple-400 hover:scale-105',
                'disabled:opacity-50 disabled:cursor-not-allowed disabled:hover:scale-100',
                loading && 'animate-pulse'
              )}
            >
              {loading ? '搜索中...' : '搜索'}
            </button>
          </div>
          <div className="flex items-center gap-3 flex-wrap">
            <span className="text-sm text-gray-400">选择平台：</span>
            {PLATFORMS.map(platform => {
              const Icon = platform.icon;
              const isSelected = selectedPlatforms.includes(platform.id);
              return (
                <button
                  key={platform.id}
                  type="button"
                  onClick={() => togglePlatform(platform.id)}
                  className={clsx(
                    'flex items-center gap-2 px-4 py-2 rounded-lg transition-all',
                    'border',
                    isSelected
                      ? `${platform.color} border-transparent text-white`
                      : 'bg-transparent border-white/10 text-gray-400 hover:border-white/20'
                  )}
                >
                  <Icon className="w-4 h-4" />
                  <span className="text-sm font-medium">{platform.name}</span>
                </button>
              );
            })}
            <button
              type="button"
              onClick={() => setSelectedPlatforms(['jd', 'tmall', 'pdd'])}
              className="text-sm text-cyan-400 hover:text-cyan-300 transition-colors"
            >
              全选
            </button>
          </div>
        </div>
      </form>
    </div>
  );
}
