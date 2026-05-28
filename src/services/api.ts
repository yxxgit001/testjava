import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:3001/api';

export interface Product {
  id: string;
  platform: string;
  name: string;
  price: number;
  originalPrice?: number;
  sales: number;
  rating: number;
  shop: string;
  url: string;
  image: string;
  score: number;
  crawlTime: string;
}

export interface Statistics {
  total: number;
  minPrice: number;
  maxPrice: number;
  avgPrice: number;
  totalSales: number;
  platformCount: Record<string, number>;
}

export interface SearchResult {
  keyword: string;
  total: number;
  products: Product[];
  priceDistribution: Array<{ range: string; count: number }>;
  platformDistribution: Array<{ platform: string; count: number }>;
  topProducts: Product[];
  statistics: Statistics;
}

export interface ApiResponse<T = any> {
  success: boolean;
  data?: T;
  error?: {
    code: string;
    message: string;
  };
}

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

export async function searchProducts(keyword: string, platforms?: string[], limit?: number): Promise<ApiResponse<SearchResult>> {
  try {
    const response = await apiClient.post<ApiResponse<SearchResult>>('/search', {
      keyword,
      platforms,
      limit,
    });
    return response.data;
  } catch (error: any) {
    return {
      success: false,
      error: {
        code: 'NETWORK_ERROR',
        message: error.message || '网络请求失败',
      },
    };
  }
}

export async function getSampleData(): Promise<ApiResponse<SearchResult>> {
  try {
    const response = await apiClient.get<ApiResponse<SearchResult>>('/sample');
    return response.data;
  } catch (error: any) {
    return {
      success: false,
      error: {
        code: 'NETWORK_ERROR',
        message: error.message || '网络请求失败',
      },
    };
  }
}

export async function checkHealth(): Promise<boolean> {
  try {
    const response = await apiClient.get('/health');
    return response.data.success;
  } catch {
    return false;
  }
}
