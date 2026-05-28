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

export interface ProcessedData {
  keyword: string;
  total: number;
  products: Product[];
  statistics: Statistics;
}

export function calculatePriceDistribution(products: Product[]): Array<{ range: string; count: number }> {
  const ranges = [
    { label: '<¥1000', min: 0, max: 1000 },
    { label: '¥1000-3000', min: 1000, max: 3000 },
    { label: '¥3000-5000', min: 3000, max: 5000 },
    { label: '¥5000-8000', min: 5000, max: 8000 },
    { label: '>¥8000', min: 8000, max: Infinity }
  ];
  return ranges.map(range => ({
    range: range.label,
    count: products.filter(p => p.price >= range.min && p.price < range.max).length
  }));
}

export function calculatePlatformDistribution(products: Product[]): Array<{ platform: string; count: number }> {
  const platformMap: Record<string, number> = {};
  products.forEach(p => {
    platformMap[p.platform] = (platformMap[p.platform] || 0) + 1;
  });
  return Object.entries(platformMap).map(([platform, count]) => ({
    platform,
    count
  }));
}

export function getTopProducts(products: Product[], count: number = 10): Product[] {
  return [...products]
    .sort((a, b) => b.score - a.score)
    .slice(0, count);
}

export function calculateStatistics(products: Product[]): Statistics {
  if (products.length === 0) {
    return {
      total: 0,
      minPrice: 0,
      maxPrice: 0,
      avgPrice: 0,
      totalSales: 0,
      platformCount: {}
    };
  }
  const prices = products.map(p => p.price);
  const sales = products.map(p => p.sales);
  const platformMap: Record<string, number> = {};
  products.forEach(p => {
    platformMap[p.platform] = (platformMap[p.platform] || 0) + 1;
  });
  return {
    total: products.length,
    minPrice: Math.min(...prices),
    maxPrice: Math.max(...prices),
    avgPrice: Math.round((prices.reduce((a, b) => a + b, 0) / prices.length) * 100) / 100,
    totalSales: sales.reduce((a, b) => a + b, 0),
    platformCount: platformMap
  };
}
