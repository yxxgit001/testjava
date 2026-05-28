import { useEffect, useState } from 'react';
import { Sparkles, Zap, BarChart3, Database } from 'lucide-react';
import { useCrawler } from './hooks/useCrawler';
import SearchBar from './components/SearchBar';
import ProductList from './components/ProductList';
import Charts from './components/Charts';
import StatisticsPanel from './components/StatisticsPanel';
import Loading from './components/Loading';

function App() {
  const { data, loading, error, search, loadSample } = useCrawler();
  const [showDemo, setShowDemo] = useState(true);

  useEffect(() => {
    if (showDemo) {
      loadSample();
    }
  }, [showDemo, loadSample]);

  const handleSearch = (keyword: string, platforms: string[]) => {
    setShowDemo(false);
    search(keyword, platforms);
  };

  return (
    <div className="min-h-screen bg-[#0a0a0f] text-white">
      <div className="absolute inset-0 bg-gradient-to-br from-cyan-500/5 via-transparent to-purple-500/5" />
      <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_top,_var(--tw-gradient-stops))] from-cyan-900/20 via-transparent to-transparent" />
      <div className="relative container mx-auto px-4 py-8">
        <header className="text-center mb-12">
          <div className="flex items-center justify-center gap-3 mb-4">
            <div className="relative">
              <Zap className="w-12 h-12 text-cyan-400" />
              <div className="absolute inset-0 w-12 h-12 bg-cyan-400/30 blur-xl rounded-full" />
            </div>
            <h1 className="text-5xl md:text-6xl font-bold bg-gradient-to-r from-cyan-400 via-purple-400 to-pink-400 bg-clip-text text-transparent">
              PriceHunter
            </h1>
            <div className="relative">
              <Sparkles className="w-12 h-12 text-pink-400" />
              <div className="absolute inset-0 w-12 h-12 bg-pink-400/30 blur-xl rounded-full" />
            </div>
          </div>
          <p className="text-gray-400 text-lg max-w-2xl mx-auto">
            电商价格猎手 - 一键采集京东、淘宝、拼多多三大平台商品数据
          </p>
          <div className="flex items-center justify-center gap-6 mt-6">
            <div className="flex items-center gap-2 text-sm text-gray-500">
              <Database className="w-4 h-4" />
              <span>多平台数据</span>
            </div>
            <div className="w-px h-4 bg-gray-700" />
            <div className="flex items-center gap-2 text-sm text-gray-500">
              <BarChart3 className="w-4 h-4" />
              <span>智能对比</span>
            </div>
            <div className="w-px h-4 bg-gray-700" />
            <div className="flex items-center gap-2 text-sm text-gray-500">
              <Sparkles className="w-4 h-4" />
              <span>性价比推荐</span>
            </div>
          </div>
        </header>

        <div className="max-w-4xl mx-auto mb-12">
          <SearchBar onSearch={handleSearch} loading={loading} />
        </div>

        {error && (
          <div className="max-w-4xl mx-auto mb-8 p-4 bg-red-500/10 border border-red-500/30 rounded-xl">
            <p className="text-red-400 text-center">{error}</p>
          </div>
        )}

        {loading ? (
          <Loading message={showDemo ? '正在加载示例数据...' : '正在采集数据，请稍候...'} />
        ) : data ? (
          <div className="space-y-8">
            {data.statistics && data.statistics.total > 0 && (
              <section>
                <h2 className="text-xl font-semibold text-white mb-4 flex items-center gap-2">
                  <BarChart3 className="w-5 h-5 text-cyan-400" />
                  数据统计
                </h2>
                <StatisticsPanel statistics={data.statistics} />
              </section>
            )}

            {data.priceDistribution && data.platformDistribution && (
              <section>
                <h2 className="text-xl font-semibold text-white mb-4 flex items-center gap-2">
                  <BarChart3 className="w-5 h-5 text-purple-400" />
                  可视化分析
                </h2>
                <Charts data={data} />
              </section>
            )}

            {data.products && data.products.length > 0 && (
              <section>
                <ProductList products={data.products} />
              </section>
            )}
          </div>
        ) : (
          <div className="text-center py-20">
            <p className="text-gray-500">输入关键词开始搜索，或加载示例数据</p>
          </div>
        )}

        <footer className="text-center mt-20 py-8 border-t border-white/10">
          <p className="text-gray-500 text-sm">
            © 2024 PriceHunter - 电商价格采集与对比工具
          </p>
          <p className="text-gray-600 text-xs mt-2">
            仅供学习研究使用，请勿用于商业爬虫
          </p>
        </footer>
      </div>
    </div>
  );
}

export default App;
