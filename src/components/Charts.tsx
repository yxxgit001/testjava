import { useEffect, useRef } from 'react';
import * as echarts from 'echarts';
import type { SearchResult } from '../services/api';

interface ChartsProps {
  data: SearchResult;
}

export default function Charts({ data }: ChartsProps) {
  const priceChartRef = useRef<HTMLDivElement>(null);
  const platformChartRef = useRef<HTMLDivElement>(null);
  const topChartRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!data) return;

    const priceChart = priceChartRef.current;
    const platformChart = platformChartRef.current;
    const topChart = topChartRef.current;

    if (priceChart) {
      const priceChartInstance = echarts.init(priceChart);
      const priceOption = {
        backgroundColor: 'transparent',
        title: {
          text: '价格分布',
          textStyle: { color: '#fff', fontSize: 16, fontWeight: 'normal' },
          left: 'left',
        },
        tooltip: {
          trigger: 'axis',
          backgroundColor: '#1a1a2e',
          borderColor: '#0f3460',
          textStyle: { color: '#fff' },
        },
        xAxis: {
          type: 'category',
          data: data.priceDistribution.map(d => d.range),
          axisLine: { lineStyle: { color: '#0f3460' } },
          axisLabel: { color: '#a0a0a0', fontSize: 11 },
        },
        yAxis: {
          type: 'value',
          axisLine: { lineStyle: { color: '#0f3460' } },
          axisLabel: { color: '#a0a0a0' },
          splitLine: { lineStyle: { color: '#0f3460', type: 'dashed' } },
        },
        series: [{
          type: 'bar',
          data: data.priceDistribution.map(d => d.count),
          itemStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: '#00ff88' },
              { offset: 1, color: '#0f3460' }
            ])
          },
          barRadius: [4, 4, 0, 0],
        }],
        grid: { left: 50, right: 20, top: 50, bottom: 30 },
      };
      priceChartInstance.setOption(priceOption);

      const handleResize = () => priceChartInstance.resize();
      window.addEventListener('resize', handleResize);
      return () => {
        window.removeEventListener('resize', handleResize);
        priceChartInstance.dispose();
      };
    }
  }, [data]);

  useEffect(() => {
    if (!data) return;

    const platformChart = platformChartRef.current;
    if (platformChart) {
      const platformChartInstance = echarts.init(platformChart);
      const platformOption = {
        backgroundColor: 'transparent',
        title: {
          text: '平台占比',
          textStyle: { color: '#fff', fontSize: 16, fontWeight: 'normal' },
          left: 'left',
        },
        tooltip: {
          trigger: 'item',
          backgroundColor: '#1a1a2e',
          borderColor: '#0f3460',
          textStyle: { color: '#fff' },
          formatter: '{b}: {c}件 ({d}%)',
        },
        legend: {
          orient: 'vertical',
          right: 'right',
          top: 'center',
          textStyle: { color: '#a0a0a0' },
        },
        series: [{
          type: 'pie',
          radius: ['40%', '70%'],
          center: ['40%', '50%'],
          data: data.platformDistribution.map(d => ({
            value: d.count,
            name: d.platform === 'jd' ? '京东' : d.platform === 'tmall' ? '淘宝' : '拼多多'
          })),
          itemStyle: {
            borderRadius: 6,
            borderColor: '#1a1a2e',
            borderWidth: 2,
          },
          label: {
            show: false,
          },
          emphasis: {
            itemStyle: {
              shadowBlur: 10,
              shadowOffsetX: 0,
              shadowColor: 'rgba(0, 0, 0, 0.5)',
            },
          },
          color: ['#ef4444', '#f97316', '#ec4899'],
        }],
      };
      platformChartInstance.setOption(platformOption);

      const handleResize = () => platformChartInstance.resize();
      window.addEventListener('resize', handleResize);
      return () => {
        window.removeEventListener('resize', handleResize);
        platformChartInstance.dispose();
      };
    }
  }, [data]);

  useEffect(() => {
    if (!data || !data.topProducts) return;

    const topChart = topChartRef.current;
    if (topChart) {
      const topChartInstance = echarts.init(topChart);
      const topData = data.topProducts.slice(0, 5);
      const topOption = {
        backgroundColor: 'transparent',
        title: {
          text: '性价比 TOP 5',
          textStyle: { color: '#fff', fontSize: 16, fontWeight: 'normal' },
          left: 'left',
        },
        tooltip: {
          trigger: 'axis',
          backgroundColor: '#1a1a2e',
          borderColor: '#0f3460',
          textStyle: { color: '#fff' },
          axisPointer: { type: 'shadow' },
        },
        grid: {
          left: 120,
          right: 40,
          top: 50,
          bottom: 20,
        },
        xAxis: {
          type: 'value',
          axisLine: { lineStyle: { color: '#0f3460' } },
          axisLabel: { color: '#a0a0a0' },
          splitLine: { lineStyle: { color: '#0f3460', type: 'dashed' } },
        },
        yAxis: {
          type: 'category',
          data: topData.map(d => d.name.substring(0, 15) + (d.name.length > 15 ? '...' : '')),
          axisLine: { lineStyle: { color: '#0f3460' } },
          axisLabel: {
            color: '#a0a0a0',
            fontSize: 10,
          },
        },
        series: [{
          type: 'bar',
          data: topData.map(d => d.score),
          itemStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [
              { offset: 0, color: '#00ff88' },
              { offset: 1, color: '#00d4ff' }
            ]),
            borderRadius: [0, 4, 4, 0],
          },
          barWidth: 16,
          label: {
            show: true,
            position: 'right',
            color: '#00ff88',
            fontSize: 11,
            formatter: '{c}',
          },
        }],
      };
      topChartInstance.setOption(topOption);

      const handleResize = () => topChartInstance.resize();
      window.addEventListener('resize', handleResize);
      return () => {
        window.removeEventListener('resize', handleResize);
        topChartInstance.dispose();
      };
    }
  }, [data]);

  if (!data) return null;

  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <div className="bg-[#1a1a2e] rounded-2xl p-6 border border-white/10">
        <div ref={priceChartRef} className="w-full h-64" />
      </div>
      <div className="bg-[#1a1a2e] rounded-2xl p-6 border border-white/10">
        <div ref={platformChartRef} className="w-full h-64" />
      </div>
      <div className="bg-[#1a1a2e] rounded-2xl p-6 border border-white/10 lg:col-span-2">
        <div ref={topChartRef} className="w-full h-64" />
      </div>
    </div>
  );
}
