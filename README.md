# PriceHunter - 电商商品价格采集与对比工具

自动化采集主流电商平台商品价格，支持横向对比与智能推荐的命令行工具和网页演示界面。

## 功能特性

- 🌐 **多平台采集**：支持京东、淘宝、拼多多三大电商平台
- 🔍 **关键词搜索**：按关键词批量抓取商品信息
- 📊 **数据清洗**：智能去重、数据标准化处理
- 💰 **价格排序**：按价格从低到高排序展示
- 📈 **可视化分析**：价格分布图、平台占比图、性价比排行榜
- 🎯 **性价比推荐**：综合评分智能推荐高性价比商品
- 💻 **双端使用**：支持命令行工具和网页界面

## 技术栈

- **前端**：React 18 + TypeScript + Vite + Tailwind CSS
- **后端**：Express.js
- **数据采集**：Python (aiohttp + BeautifulSoup)
- **可视化**：ECharts 5
- **数据处理**：去重算法 + 清洗引擎

## 快速开始

### 1. 安装依赖

```bash
npm install
```

### 2. 安装 Python 依赖（可选，用于真实数据采集）

```bash
cd python
pip install -r requirements.txt
cd ..
```

### 3. 启动开发服务器

```bash
npm run dev
```

访问 http://localhost:5173 查看网页界面。

### 4. 使用命令行工具

```bash
# 搜索商品（需要先安装Python依赖）
python python/main.py "iPhone 15"

# 指定平台
python python/main.py "iPhone 15" --platforms jd tmall

# 限制数量
python python/main.py "iPhone 15" --limit 30

# 导出CSV
python python/main.py "iPhone 15" --output results.csv --format csv
```

## 项目结构

```
├── api/                      # Express 后端
│   ├── routes/              # API 路由
│   ├── services/           # 业务逻辑
│   └── data/               # 示例数据
├── python/                  # Python 采集脚本
│   ├── scrapers/          # 各平台采集器
│   ├── utils/            # 工具函数
│   └── main.py           # 主入口
├── src/                    # React 前端
│   ├── components/       # React 组件
│   ├── hooks/           # 自定义钩子
│   ├── services/        # API 服务
│   └── App.tsx          # 主应用
└── package.json
```

## API 接口

### 搜索商品

```
POST /api/search
Content-Type: application/json

{
  "keyword": "iPhone 15",
  "platforms": ["jd", "tmall", "pdd"],
  "limit": 50
}
```

### 获取示例数据

```
GET /api/sample
```

## 数据字段

采集的字段包括：

- `platform`：平台名称（jd/tmall/pdd）
- `name`：商品名称
- `price`：当前价格
- `originalPrice`：原价
- `sales`：销量
- `rating`：店铺评分
- `shop`：店铺名称
- `url`：商品链接
- `score`：性价比评分

## 性价比评分算法

```
score = (销量归一化 × 0.4) + (评分归一化 × 0.3) + (价格竞争力 × 0.3)
```

## 数据清洗规则

- 去除 HTML 标签和特殊字符
- 价格标准化（字符串转数字）
- 销量归一化（"1.2万" → 12000）
- 相似商品去重（名称相似度 > 0.8）
- 过滤无效商品（价格为 0 或缺失）

## 注意事项

⚠️ **仅供学习研究使用，请勿用于商业爬虫**

- 遵守各平台的 robots.txt 协议
- 控制请求频率，避免对服务器造成压力
- 部分平台可能有反爬机制，实际使用中需要适当调整

## License

MIT License
