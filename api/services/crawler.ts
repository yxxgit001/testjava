import { spawn } from 'child_process';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

export interface CrawlerOptions {
  keyword: string;
  platforms?: string[];
  limit?: number;
}

export interface CrawlerResult {
  success: boolean;
  data?: any;
  error?: {
    code: string;
    message: string;
  };
}

export async function runCrawler(options: CrawlerOptions): Promise<CrawlerResult> {
  return new Promise((resolve) => {
    const { keyword, platforms = ['jd', 'tmall', 'pdd'], limit = 20 } = options;
    const pythonPath = path.resolve(__dirname, '../../python/main.py');
    const args = [pythonPath, keyword, '--platforms', ...platforms, '--limit', limit.toString()];
    const crawler = spawn('python3', args, {
      timeout: 30000,
      cwd: path.resolve(__dirname, '../../python')
    });
    let output = '';
    let errorOutput = '';
    crawler.stdout.on('data', (data) => {
      output += data.toString();
    });
    crawler.stderr.on('data', (data) => {
      errorOutput += data.toString();
    });
    crawler.on('close', (code) => {
      if (code === 0 && output) {
        try {
          const result = JSON.parse(output);
          resolve(result);
        } catch (e) {
          resolve({
            success: false,
            error: {
              code: 'PARSE_ERROR',
              message: '数据解析失败'
            }
          });
        }
      } else {
        resolve({
          success: false,
          error: {
            code: 'CRAWLER_ERROR',
            message: errorOutput || '采集失败'
          }
        });
      }
    });
    crawler.on('error', (error) => {
      resolve({
        success: false,
        error: {
          code: 'SPAWN_ERROR',
          message: `启动采集器失败: ${error.message}`
        }
      });
    });
    setTimeout(() => {
      crawler.kill();
      resolve({
        success: false,
        error: {
          code: 'TIMEOUT',
          message: '采集超时，请稍后重试'
        }
      });
    }, 30000);
  });
}
