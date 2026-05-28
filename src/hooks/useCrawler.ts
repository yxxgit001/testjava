import { useState, useCallback } from 'react';
import { searchProducts, getSampleData, SearchResult } from '../services/api';

interface UseCrawlerReturn {
  data: SearchResult | null;
  loading: boolean;
  error: string | null;
  search: (keyword: string, platforms?: string[], limit?: number) => Promise<void>;
  loadSample: () => Promise<void>;
  reset: () => void;
}

export function useCrawler(): UseCrawlerReturn {
  const [data, setData] = useState<SearchResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const search = useCallback(async (keyword: string, platforms?: string[], limit?: number) => {
    setLoading(true);
    setError(null);
    try {
      const response = await searchProducts(keyword, platforms, limit);
      if (response.success && response.data) {
        setData(response.data);
      } else {
        setError(response.error?.message || '搜索失败');
      }
    } catch (err: any) {
      setError(err.message || '发生未知错误');
    } finally {
      setLoading(false);
    }
  }, []);

  const loadSample = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await getSampleData();
      if (response.success && response.data) {
        setData(response.data);
      } else {
        setError(response.error?.message || '加载示例数据失败');
      }
    } catch (err: any) {
      setError(err.message || '发生未知错误');
    } finally {
      setLoading(false);
    }
  }, []);

  const reset = useCallback(() => {
    setData(null);
    setError(null);
  }, []);

  return { data, loading, error, search, loadSample, reset };
}
