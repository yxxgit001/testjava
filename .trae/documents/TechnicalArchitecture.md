# 电商商品价格采集与对比工具 - 技术架构文档

## 1. 系统架构设计

### 1.1 整体架构图

```mermaid
graph TB
    subgraph 前端层["前端层 (React + Vite)"]
        A[搜索界面]
        B[数据展示]
        C[图表可视化]
    end

    subgraph 后端层["后端层 (Express)"]
        D[API路由]
        E[数据处理服务]
        F[脚本执行器]
    end

    subgraph 数据采集层["数据采集层 (Python)"]
        G[京东采集器]
        H[淘宝采集器]
        I[拼多多采集器]
        J[数据清洗引擎]
    end

    subgraph 外部服务["外部服务"]
        K[京东API/页面]
        L[淘宝API/页面]
        M[拼多多API/页面]
    end

    A --> D
    B --> D
    C --> D
    D --> E
    E --> F
    F --> G
    F --> H
    F --> I
    G --> J
    H --> J
    I --> J
    G --> K
    H --> L
    I --> M
    J --> E
```

### 1.2 技术栈

| 层级 | 技术选型 | 说明 |
|------|----------|------|
| **前端框架** | React 18 + TypeScript | 组件化开发，类型安全 |
| **构建工具** | Vite 5 | 快速启动，热更新 |
| **样式方案** | Tailwind CSS 3 | 原子化CSS，快速开发 |
| **图表库** | ECharts 5 | 百度开源，功能强大 |
| **HTTP客户端** | Axios | 请求拦截，统一错误处理 |
| **后端框架** | Express 4 | 轻量级Node.js服务器 |
| **脚本执行** | Node.js child_process | 执行Python采集脚本 |
| **采集语言** | Python 3 | requests + BeautifulSoup |
| **数据格式** | JSON | 前后端通信格式 |

## 2. 项目目录结构

```
/workspace/
├── backend/                    # Express后端
│   ├── server.js              # 服务器入口
│   ├── routes/
│   │   └── api.js            # API路由
│   ├── services/
│   │   ├── crawler.js        # 爬虫调用服务
│   │   └── dataProcessor.js  # 数据处理服务
│   └── data/
│       └── sample-data.json  # 示例数据
│
├── python/                    # Python采集脚本
│   ├── main.py               # 主入口
│   ├── scrapers/
│   │   ├── base.py          # 基类
│   │   ├── jd_scraper.py    # 京东采集器
│   │   ├── tmall_scraper.py # 淘宝采集器
│   │   └── pdd_scraper.py   # 拼多多采集器
│   ├── utils/
│   │   ├── cleaner.py       # 数据清洗
│   │   └── deduplicator.py  # 去重算法
│   └── requirements.txt     # Python依赖
│
├── src/                      # React前端
│   ├── components/
│   │   ├── SearchBar.jsx     # 搜索栏
│   │   ├── ProductList.jsx   # 商品列表
│   │   ├── ProductCard.jsx   # 商品卡片
│   │   ├── Charts.jsx       # 图表组件
│   │   └── Loading.jsx      # 加载状态
│   ├── hooks/
│   │   └── useCrawler.js    # 采集钩子
│   ├── services/
│   │   └── api.js          # API服务
│   ├── App.jsx             # 主应用
│   ├── App.css             # 主样式
│   └── main.jsx            # 入口文件
│
├── package.json             # 项目依赖
├── vite.config.js           # Vite配置
├── tailwind.config.js       # Tailwind配置
├── index.html               # HTML模板
└── README.md                # 使用说明
```

## 3. API接口设计

### 3.1 搜索接口

**请求**
```
POST /api/search
Content-Type: application/json

{
  "keyword": "iPhone 15",
  "platforms": ["jd", "tmall", "pdd"],  // 可选，默认全部
  "limit": 50                            // 可选，默认50
}
```

**响应**
```json
{
  "success": true,
  "data": {
    "keyword": "iPhone 15",
    "total": 45,
    "platforms": {
      "jd": 15,
      "tmall": 18,
      "pdd": 12
    },
    "products": [
      {
        "id": "jd_100001",
        "platform": "jd",
        "name": "Apple iPhone 15 256GB",
        "price": 6999,
        "originalPrice": 7999,
        "sales": 125600,
        "rating": 4.9,
        "shop": "Apple官方旗舰店",
        "url": "https://item.jd.com/...",
        "image": "https://img30.360buyimg.com/...",
        "crawlTime": "2024-01-15T10:30:00Z",
        "score": 85.5
      }
    ],
    "statistics": {
      "minPrice": 5999,
      "maxPrice": 9999,
      "avgPrice": 7245,
      "totalSales": 2345000
    }
  }
}
```

### 3.2 示例数据接口

**请求**
```
GET /api/sample
```

**响应**
```json
{
  "success": true,
  "data": {
    "keyword": "iPhone 15",
    "products": [...],
    "statistics": {...}
  }
}
```

### 3.3 错误响应

```json
{
  "success": false,
  "error": {
    "code": "SCRAPER_ERROR",
    "message": "京东接口超时",
    "details": "Request timeout after 30000ms"
  }
}
```

## 4. 数据采集核心逻辑

### 4.1 采集流程

```mermaid
sequenceDiagram
    participant Frontend
    participant Express
    participant Python
    participant Platform

    Frontend->>Express: POST /api/search {keyword}
    Express->>Python: spawn python main.py {keyword}
    Python->>Platform: 京东搜索请求
    Platform-->>Python: HTML/JSON响应
    Python->>Platform: 淘宝搜索请求
    Platform-->>Python: HTML/JSON响应
    Python->>Platform: 拼多多搜索请求
    Platform-->>Python: HTML/JSON响应
    Python->>Python: 数据清洗去重
    Python-->>Express: JSON数据
    Express-->>Frontend: 聚合结果
```

### 4.2 并发采集策略

```python
import asyncio
import aiohttp

async def scrape_all_platforms(keyword: str):
    tasks = [
        scrape_jd(keyword),
        scrape_tmall(keyword),
        scrape_pdd(keyword)
    ]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    # 合并结果并去重
    return merge_and_deduplicate(results)
```

### 4.3 反爬应对策略

| 策略 | 实现方式 |
|------|----------|
| 请求间隔 | 每请求间隔1-3秒随机 |
| User-Agent轮换 | 随机User-Agent池 |
| IP代理 | 代理池轮换（可选） |
| 失败重试 | 最多重试3次 |
| 降级方案 | API失败时使用页面解析 |

### 4.4 数据清洗规则

```python
def clean_product(raw_product):
    # 1. 去除HTML标签
    name = strip_html(raw_product['name'])
    
    # 2. 标准化价格
    price = parse_price(raw_product['price'])
    
    # 3. 标准化销量
    sales = normalize_sales(raw_product['sales'])
    
    # 4. 清理特殊字符
    name = re.sub(r'[^\w\s\-\u4e00-\u9fa5]', '', name)
    
    return {
        'name': name.strip(),
        'price': price,
        'sales': sales,
        'rating': float(raw_product['rating'])
    }
```

### 4.5 去重算法

```python
from difflib import SequenceMatcher

def is_duplicate(product1, product2, threshold=0.8):
    similarity = SequenceMatcher(
        None, 
        product1['name'], 
        product2['name']
    ).ratio()
    
    # 价格相近且名称相似
    price_diff = abs(product1['price'] - product2['price']) / max(product1['price'], 1)
    
    return similarity > threshold and price_diff < 0.1
```

## 5. 数据可视化方案

### 5.1 图表类型

| 图表类型 | 用途 | 数据源 |
|----------|------|--------|
| **柱状图** | 价格分布 | 价格区间统计 |
| **饼图** | 平台占比 | 各平台商品数量 |
| **折线图** | 价格趋势 | 时间序列价格 |
| **散点图** | 价格-销量关系 | 价格 vs 销量 |
| **雷达图** | 商品属性对比 | 评分、销量、价格 |
| **排行榜** | TOP10性价比 | 性价比评分 |

### 5.2 ECharts 配置示例

```javascript
// 价格分布柱状图
const priceDistribution = {
  xAxis: {
    type: 'category',
    data: ['<5000', '5000-6000', '6000-7000', '7000-8000', '>8000']
  },
  yAxis: { type: 'value' },
  series: [{
    type: 'bar',
    data: [12, 25, 18, 8, 5],
    itemStyle: {
      color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
        { offset: 0, color: '#00ff88' },
        { offset: 1, color: '#0f3460' }
      ])
    }
  }]
}
```

### 5.3 响应式图表

```javascript
// 窗口resize时自动调整图表大小
window.addEventListener('resize', () => {
  chartRef.current?.resize();
})
```

## 6. 命令行工具设计

### 6.1 使用方式

```bash
# 安装依赖
pip install -r python/requirements.txt

# 搜索商品
python python/main.py "iPhone 15"

# 指定平台
python python/main.py "iPhone 15" --platforms jd tmall

# 限制数量
python python/main.py "iPhone 15" --limit 30

# 导出CSV
python python/main.py "iPhone 15" --output results.csv

# 显示帮助
python python/main.py --help
```

### 6.2 输出格式

```
🥇 性价比排行榜 TOP 5

1. Apple iPhone 15 256GB 蓝色
   💰 价格: ¥6799 (比均价低 6.2%)
   📦 销量: 12.5万 | ⭐ 评分: 4.9
   🏪 店铺: Apple官方旗舰店
   🔗 https://item.jd.com/...

2. iPhone15 苹果手机 256G 官方授权
   💰 价格: ¥6999 (比均价低 3.4%)
   📦 销量: 8.9万 | ⭐ 评分: 4.8
   🏪 店铺: 天猫优品旗舰店
   🔗 https://detail.tmall.com/...
```

## 7. 性能优化

### 7.1 前端优化

- 路由懒加载
- 图片懒加载
- 图表按需加载
- 数据虚拟滚动（大量商品时）
- 本地数据缓存

### 7.2 后端优化

- 采集任务超时控制（30秒）
- 结果数据压缩传输
- 错误降级策略（单平台失败不影响整体）
- 采集结果缓存（5分钟）

### 7.3 Python采集优化

- 异步并发请求（aiohttp）
- 连接池复用
- DNS缓存
- 响应内容流式处理

## 8. 错误处理机制

| 错误类型 | 处理策略 | 用户提示 |
|----------|----------|----------|
| 网络超时 | 重试3次 | "网络不稳定，请稍后重试" |
| 平台限流 | 降低请求频率 | "请求过于频繁，已自动降速" |
| 数据解析失败 | 使用备用解析器 | "部分数据获取失败" |
| 全部失败 | 返回示例数据 | "演示数据已加载" |

## 9. 安全考虑

- 不采集用户隐私数据
- 不存储敏感信息
- 请求频率限制
- 输入参数严格校验
- SQL注入防护
- XSS防护
