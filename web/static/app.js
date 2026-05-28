class PriceHunterApp {
    constructor() {
        this.currentData = null;
        this.priceChart = null;
        this.platformChart = null;
        this.init();
    }

    init() {
        this.bindEvents();
        this.loadDemoData();
    }

    bindEvents() {
        const searchBtn = document.getElementById('searchBtn');
        const keywordInput = document.getElementById('keywordInput');
        const sortSelect = document.getElementById('sortSelect');

        searchBtn.addEventListener('click', () => this.handleSearch());
        keywordInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') this.handleSearch();
        });
        sortSelect.addEventListener('change', () => this.sortProducts());
    }

    async handleSearch() {
        const keyword = document.getElementById('keywordInput').value.trim();
        if (!keyword) {
            alert('请输入商品关键词');
            return;
        }

        const platforms = Array.from(document.querySelectorAll('input[name="platform"]:checked'))
            .map(cb => cb.value);

        if (platforms.length === 0) {
            alert('请至少选择一个平台');
            return;
        }

        this.setLoading(true);

        try {
            const response = await fetch(`/api/search?keyword=${encodeURIComponent(keyword)}&platforms=${platforms.join(',')}`);
            const data = await response.json();

            if (data.success) {
                this.currentData = data;
                this.updateStats(data.statistics, data.elapsed_seconds);
                this.updateCharts(data.chart_data);
                this.updateProducts(data.products);
                this.showResults();
            } else {
                alert('采集失败: ' + (data.error || '未知错误'));
            }
        } catch (error) {
            console.error('Search error:', error);
            alert('网络错误，请稍后重试');
        } finally {
            this.setLoading(false);
        }
    }

    async loadDemoData() {
        try {
            const response = await fetch('/api/demo');
            const data = await response.json();

            if (data.success) {
                this.displayDemoProducts(data.products);
            }
        } catch (error) {
            console.error('Load demo error:', error);
        }
    }

    displayDemoProducts(products) {
        const container = document.getElementById('demoProducts');
        if (!container) return;

        container.innerHTML = products.map(product => this.createDemoCard(product)).join('');
    }

    createDemoCard(product) {
        const platformClass = `platform-${product.platform === '京东' ? 'jd' : product.platform === '淘宝' ? 'tb' : 'pdd'}`;
        const labels = product.labels || [];

        return `
            <div class="demo-card">
                <div class="product-header">
                    <span class="product-title" title="${product.name}">${product.name}</span>
                    <span class="product-price">¥${product.price.toFixed(2)}</span>
                </div>
                <div class="product-meta">
                    <span>销量: ${this.formatNumber(product.sales)}</span>
                    <span>评分: ${product.shop_score}</span>
                </div>
                <span class="product-platform ${platformClass}">${product.platform}</span>
                <div class="product-labels">
                    ${labels.map(l => `<span class="label label-${l.type}">${l.icon} ${l.name}</span>`).join('')}
                </div>
            </div>
        `;
    }

    setLoading(isLoading) {
        const btn = document.getElementById('searchBtn');
        const btnText = btn.querySelector('.btn-text');
        const btnLoading = btn.querySelector('.btn-loading');

        btn.disabled = isLoading;
        btnText.style.display = isLoading ? 'none' : 'inline';
        btnLoading.style.display = isLoading ? 'flex' : 'none';
    }

    updateStats(stats, elapsedTime) {
        document.getElementById('totalProducts').textContent = stats.total;
        document.getElementById('avgPrice').textContent = `¥${stats.price_range.avg.toFixed(0)}`;
        document.getElementById('avgSales').textContent = this.formatNumber(stats.sales_range.avg);
        document.getElementById('crawlTime').textContent = `${elapsedTime || 0}s`;

        const platformStats = document.getElementById('platformStats');
        platformStats.innerHTML = Object.entries(stats.platforms)
            .map(([platform, count]) => `<span class="platform-stat"><span class="count">${platform}: ${count}</span> 件</span>`)
            .join('');
    }

    updateCharts(chartData) {
        this.renderPriceChart(chartData.price_distribution);
        this.renderPlatformChart(chartData.platform_comparison);
    }

    renderPriceChart(data) {
        const ctx = document.getElementById('priceChart').getContext('2d');

        if (this.priceChart) {
            this.priceChart.destroy();
        }

        this.priceChart = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: data.map(d => d.range),
                datasets: [{
                    label: '商品数量',
                    data: data.map(d => d.count),
                    backgroundColor: [
                        'rgba(59, 130, 246, 0.8)',
                        'rgba(16, 185, 129, 0.8)',
                        'rgba(245, 158, 11, 0.8)',
                        'rgba(239, 68, 68, 0.8)',
                        'rgba(139, 92, 246, 0.8)',
                    ],
                    borderRadius: 8,
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: { display: false }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: { stepSize: 1 }
                    }
                }
            }
        });
    }

    renderPlatformChart(data) {
        const ctx = document.getElementById('platformChart').getContext('2d');

        if (this.platformChart) {
            this.platformChart.destroy();
        }

        this.platformChart = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: data.map(d => d.platform),
                datasets: [{
                    data: data.map(d => d.count),
                    backgroundColor: [
                        '#e53e3e',
                        '#dd4400',
                        '#00a853',
                    ],
                    borderWidth: 0,
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        position: 'bottom'
                    }
                }
            }
        });
    }

    updateProducts(products) {
        this.renderProductsTable(products);
    }

    sortProducts() {
        if (!this.currentData) return;

        const sortBy = document.getElementById('sortSelect').value;
        let products = [...this.currentData.products];

        switch (sortBy) {
            case 'price_asc':
                products.sort((a, b) => a.price - b.price);
                break;
            case 'price_desc':
                products.sort((a, b) => b.price - a.price);
                break;
            case 'sales_desc':
                products.sort((a, b) => b.sales - a.sales);
                break;
            case 'score_desc':
                products.sort((a, b) => b.shop_score - a.shop_score);
                break;
        }

        this.renderProductsTable(products);
    }

    renderProductsTable(products) {
        const tbody = document.getElementById('productsBody');

        tbody.innerHTML = products.map(product => {
            const platformClass = `platform-${product.platform === '京东' ? 'jd' : product.platform === '淘宝' ? 'tb' : 'pdd'}`;
            const labels = product.labels || [];

            return `
                <tr>
                    <td class="product-name" title="${product.name}">${product.name}</td>
                    <td class="price">¥${product.price.toFixed(2)}</td>
                    <td class="sales">${this.formatNumber(product.sales)}</td>
                    <td class="score">${product.shop_score.toFixed(1)}</td>
                    <td><span class="platform-badge ${platformClass}">${product.platform}</span></td>
                    <td>
                        <div class="labels">
                            ${labels.map(l => `<span class="label label-${l.type}">${l.icon}</span>`).join('')}
                        </div>
                    </td>
                    <td>
                        <a href="${product.url}" target="_blank" class="action-btn">查看</a>
                    </td>
                </tr>
            `;
        }).join('');
    }

    showResults() {
        document.getElementById('statsSection').style.display = 'block';
        document.getElementById('chartSection').style.display = 'block';
        document.getElementById('productsSection').style.display = 'block';
        document.getElementById('demoSection').style.display = 'none';

        document.getElementById('statsSection').scrollIntoView({ behavior: 'smooth' });
    }

    formatNumber(num) {
        if (num >= 10000) {
            return (num / 10000).toFixed(1) + '万';
        }
        return num.toString();
    }
}

document.addEventListener('DOMContentLoaded', () => {
    window.app = new PriceHunterApp();
});
