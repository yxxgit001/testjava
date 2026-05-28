import { Router, Request, Response } from 'express';
import { runCrawler } from '../services/crawler.js';
import { calculatePriceDistribution, calculatePlatformDistribution, getTopProducts, calculateStatistics } from '../services/dataProcessor.js';
import sampleData from '../data/sample-data.json' assert { type: 'json' };

const router = Router();

router.post('/search', async (req: Request, res: Response) => {
  try {
    const { keyword, platforms, limit } = req.body;
    if (!keyword) {
      return res.status(400).json({
        success: false,
        error: {
          code: 'INVALID_REQUEST',
          message: '关键词不能为空'
        }
      });
    }
    const result = await runCrawler({ keyword, platforms, limit });
    if (result.success && result.data) {
      const products = result.data.products || [];
      const processedData = {
        keyword,
        total: products.length,
        products,
        priceDistribution: calculatePriceDistribution(products),
        platformDistribution: calculatePlatformDistribution(products),
        topProducts: getTopProducts(products, 10),
        statistics: calculateStatistics(products)
      };
      return res.json({
        success: true,
        data: processedData
      });
    }
    return res.json(result);
  } catch (error) {
    console.error('Search error:', error);
    return res.json({
      success: false,
      error: {
        code: 'SERVER_ERROR',
        message: '服务器内部错误'
      }
    });
  }
});

router.get('/sample', (req: Request, res: Response) => {
  try {
    const products = sampleData.products || [];
    const processedData = {
      keyword: sampleData.keyword || 'iPhone 15',
      total: products.length,
      products,
      priceDistribution: calculatePriceDistribution(products),
      platformDistribution: calculatePlatformDistribution(products),
      topProducts: getTopProducts(products, 10),
      statistics: calculateStatistics(products)
    };
    return res.json({
      success: true,
      data: processedData
    });
  } catch (error) {
    console.error('Sample data error:', error);
    return res.json({
      success: false,
      error: {
        code: 'SERVER_ERROR',
        message: '加载示例数据失败'
      }
    });
  }
});

router.get('/health', (req: Request, res: Response) => {
  res.json({ success: true, message: 'ok' });
});

export default router;
