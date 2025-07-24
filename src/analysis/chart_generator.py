"""
图表生成器 - 生成各种股票分析图表
"""

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import seaborn as sns
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime
import warnings
import platform
import os

warnings.filterwarnings('ignore')

# 改进的中文字体设置
def setup_chinese_fonts():
    """设置中文字体"""
    system = platform.system()
    
    if system == 'Windows':
        # Windows系统字体
        fonts = ['Microsoft YaHei', 'SimHei', 'SimSun', 'KaiTi']
    elif system == 'Darwin':  # macOS
        # macOS系统字体
        fonts = ['PingFang SC', 'Hiragino Sans GB', 'STHeiti']
    else:  # Linux
        # Linux系统字体
        fonts = ['DejaVu Sans', 'WenQuanYi Micro Hei', 'Droid Sans Fallback']
    
    # 添加通用字体作为备选
    fonts.extend(['DejaVu Sans', 'Arial Unicode MS', 'sans-serif'])
    
    plt.rcParams['font.sans-serif'] = fonts
    plt.rcParams['axes.unicode_minus'] = False
    
    # 设置字体大小
    plt.rcParams['font.size'] = 10
    plt.rcParams['axes.labelsize'] = 12
    plt.rcParams['axes.titlesize'] = 14
    plt.rcParams['xtick.labelsize'] = 10
    plt.rcParams['ytick.labelsize'] = 10
    plt.rcParams['legend.fontsize'] = 10

# 初始化字体设置
setup_chinese_fonts()


class ChartGenerator:
    """图表生成器"""
    
    def __init__(self, style: str = 'seaborn-v0_8', figsize: Tuple[int, int] = (12, 8), dpi: int = 300):
        """
        初始化图表生成器
        
        Args:
            style: 图表样式
            figsize: 图表大小
            dpi: 图表分辨率
        """
        self.style = style
        self.figsize = figsize
        self.dpi = dpi
        
        # 设置图表样式
        try:
            plt.style.use(style)
        except:
            plt.style.use('default')
        
        # 颜色配置
        self.colors = {
            'primary': '#2E86AB',
            'secondary': '#A23B72',
            'accent': '#F18F01',
            'success': '#C73E1D',
            'benchmark': '#59CD90',
            'grid': '#E8E8E8'
        }
    
    def _setup_figure(self, figsize: Optional[Tuple[int, int]] = None) -> Tuple:
        """
        设置图表基础配置
        
        Args:
            figsize: 图表大小，None则使用默认值
            
        Returns:
            (fig, ax) 元组
        """
        if figsize is None:
            figsize = self.figsize
        
        fig, ax = plt.subplots(figsize=figsize, dpi=self.dpi)
        ax.grid(True, alpha=0.3, color=self.colors['grid'])
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        
        return fig, ax
    
    def plot_price_chart(self, data: pd.DataFrame, symbol: str, title: Optional[str] = None,
                        save_path: Optional[str] = None, show: bool = False) -> None:
        """
        绘制价格走势图
        
        Args:
            data: 包含价格数据的DataFrame
            symbol: 股票代码
            title: 图表标题
            save_path: 保存路径
        """
        fig, ax = self._setup_figure()
        
        # 确保日期列为datetime类型
        if '日期' in data.columns:
            data = data.copy()
            data['日期'] = pd.to_datetime(data['日期'])
            dates = data['日期']
            prices = data['收盘']
        else:
            dates = data.index
            prices = data['收盘'] if '收盘' in data.columns else data.iloc[:, 0]
        
        # 绘制价格线
        ax.plot(dates, prices, color=self.colors['primary'], linewidth=2, label=f'{symbol} 收盘价')
        
        # 设置标题和标签
        if title is None:
            title = f'{symbol} 价格走势图'
        ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
        ax.set_xlabel('日期', fontsize=12)
        ax.set_ylabel('价格 (元)', fontsize=12)
        
        # 格式化x轴日期
        if len(dates) > 100:
            ax.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
            ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
        else:
            ax.xaxis.set_major_locator(mdates.MonthLocator())
            ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
        
        plt.xticks(rotation=45)
        ax.legend()
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=self.dpi, bbox_inches='tight')
        
        if show:
            plt.show()
        else:
            plt.close()
    
    def plot_returns_comparison(self, returns_data: Dict[str, pd.Series], 
                              benchmark_returns: Optional[pd.Series] = None,
                              title: Optional[str] = None, save_path: Optional[str] = None, show: bool = False) -> None:
        """
        绘制收益率对比图
        
        Args:
            returns_data: 收益率数据字典 {标签: 收益率Series}
            benchmark_returns: 基准收益率Series
            title: 图表标题
            save_path: 保存路径
        """
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(self.figsize[0], self.figsize[1] * 1.2), dpi=self.dpi)
        
        # 计算累计收益率
        cumulative_returns = {}
        for label, returns in returns_data.items():
            cumulative_returns[label] = (1 + returns).cumprod() - 1
        
        if benchmark_returns is not None:
            cumulative_returns['基准'] = (1 + benchmark_returns).cumprod() - 1
        
        # 上图：累计收益率
        colors = [self.colors['primary'], self.colors['secondary'], self.colors['accent'], 
                 self.colors['success']]
        
        for i, (label, cum_ret) in enumerate(cumulative_returns.items()):
            color = self.colors['benchmark'] if label == '基准' else colors[i % len(colors)]
            linestyle = '--' if label == '基准' else '-'
            linewidth = 2.5 if label == '基准' else 2
            
            ax1.plot(cum_ret.index, cum_ret.values * 100, 
                    color=color, linewidth=linewidth, linestyle=linestyle, label=label)
        
        ax1.set_title(title or '累计收益率对比', fontsize=14, fontweight='bold')
        ax1.set_ylabel('累计收益率 (%)', fontsize=12)
        ax1.grid(True, alpha=0.3)
        ax1.legend()
        ax1.spines['top'].set_visible(False)
        ax1.spines['right'].set_visible(False)
        
        # 下图：日收益率分布
        for i, (label, returns) in enumerate(returns_data.items()):
            color = colors[i % len(colors)]
            ax2.hist(returns * 100, bins=50, alpha=0.6, color=color, label=label, density=True)
        
        if benchmark_returns is not None:
            ax2.hist(benchmark_returns * 100, bins=50, alpha=0.6, 
                    color=self.colors['benchmark'], label='基准', density=True)
        
        ax2.set_title('日收益率分布', fontsize=14, fontweight='bold')
        ax2.set_xlabel('日收益率 (%)', fontsize=12)
        ax2.set_ylabel('密度', fontsize=12)
        ax2.grid(True, alpha=0.3)
        ax2.legend()
        ax2.spines['top'].set_visible(False)
        ax2.spines['right'].set_visible(False)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=self.dpi, bbox_inches='tight')
        
        if show:
            plt.show()
        else:
            plt.close()
    
    def plot_risk_return_scatter(self, metrics_data: Dict[str, Dict], 
                               title: Optional[str] = None, save_path: Optional[str] = None, show: bool = False) -> None:
        """
        绘制风险收益散点图
        
        Args:
            metrics_data: 指标数据字典 {标签: 指标字典}
            title: 图表标题
            save_path: 保存路径
        """
        fig, ax = self._setup_figure()
        
        returns = []
        volatilities = []
        labels = []
        
        for label, metrics in metrics_data.items():
            if 'annual_return' in metrics and 'volatility' in metrics:
                returns.append(metrics['annual_return'] * 100)
                volatilities.append(metrics['volatility'] * 100)
                labels.append(label)
        
        # 创建散点图
        colors = [self.colors['primary'], self.colors['secondary'], self.colors['accent'], 
                 self.colors['success']]
        
        for i, (ret, vol, label) in enumerate(zip(returns, volatilities, labels)):
            color = colors[i % len(colors)]
            ax.scatter(vol, ret, s=200, alpha=0.7, color=color, 
                      edgecolors='white', linewidth=2, label=label)
            
            # 添加标签
            ax.annotate(label, (vol, ret), xytext=(5, 5), 
                       textcoords='offset points', fontsize=10)
        
        ax.set_title(title or '风险收益散点图', fontsize=16, fontweight='bold', pad=20)
        ax.set_xlabel('年化波动率 (%)', fontsize=12)
        ax.set_ylabel('年化收益率 (%)', fontsize=12)
        
        # 添加象限线
        ax.axhline(y=0, color='gray', linestyle='--', alpha=0.5)
        ax.axvline(x=np.mean(volatilities), color='gray', linestyle='--', alpha=0.5)
        
        ax.legend()
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=self.dpi, bbox_inches='tight')
        
        if show:
            plt.show()
        else:
            plt.close()
    
    def plot_drawdown(self, returns: pd.Series, symbol: str, 
                     title: Optional[str] = None, save_path: Optional[str] = None, show: bool = False) -> None:
        """
        绘制回撤图
        
        Args:
            returns: 收益率Series
            symbol: 股票代码
            title: 图表标题
            save_path: 保存路径
        """
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(self.figsize[0], self.figsize[1] * 1.2), dpi=self.dpi)
        
        # 计算累计收益率和回撤
        cumulative = (1 + returns).cumprod()
        rolling_max = cumulative.expanding().max()
        drawdown = (cumulative - rolling_max) / rolling_max
        
        # 上图：累计收益率
        ax1.plot(cumulative.index, cumulative.values, color=self.colors['primary'], 
                linewidth=2, label='累计收益率')
        ax1.plot(rolling_max.index, rolling_max.values, color=self.colors['secondary'], 
                linewidth=1, linestyle='--', alpha=0.7, label='历史最高点')
        
        ax1.set_title(title or f'{symbol} 累计收益率与回撤', fontsize=14, fontweight='bold')
        ax1.set_ylabel('累计收益率', fontsize=12)
        ax1.grid(True, alpha=0.3)
        ax1.legend()
        ax1.spines['top'].set_visible(False)
        ax1.spines['right'].set_visible(False)
        
        # 下图：回撤
        ax2.fill_between(drawdown.index, drawdown.values * 100, 0, 
                        color=self.colors['accent'], alpha=0.6, label='回撤')
        ax2.plot(drawdown.index, drawdown.values * 100, 
                color=self.colors['accent'], linewidth=1)
        
        # 标记最大回撤点
        max_dd_idx = drawdown.idxmin()
        max_dd_value = drawdown.min()
        ax2.scatter(max_dd_idx, max_dd_value * 100, color='red', s=100, zorder=5)
        ax2.annotate(f'最大回撤: {max_dd_value:.2%}', 
                    (max_dd_idx, max_dd_value * 100),
                    xytext=(10, 10), textcoords='offset points',
                    bbox=dict(boxstyle='round,pad=0.3', facecolor='red', alpha=0.1),
                    fontsize=10)
        
        ax2.set_title('回撤走势', fontsize=14, fontweight='bold')
        ax2.set_xlabel('日期', fontsize=12)
        ax2.set_ylabel('回撤 (%)', fontsize=12)
        ax2.grid(True, alpha=0.3)
        ax2.legend()
        ax2.spines['top'].set_visible(False)
        ax2.spines['right'].set_visible(False)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=self.dpi, bbox_inches='tight')
        
        if show:
            plt.show()
        else:
            plt.close()
    
    def plot_rolling_metrics(self, rolling_data: pd.DataFrame, symbol: str,
                           title: Optional[str] = None, save_path: Optional[str] = None, show: bool = False) -> None:
        """
        绘制滚动指标图
        
        Args:
            rolling_data: 滚动指标DataFrame
            symbol: 股票代码
            title: 图表标题
            save_path: 保存路径
        """
        fig, axes = plt.subplots(3, 1, figsize=(self.figsize[0], self.figsize[1] * 1.5), dpi=self.dpi)
        
        # 滚动收益率
        axes[0].plot(rolling_data.index, rolling_data['rolling_return'] * 100, 
                    color=self.colors['primary'], linewidth=2)
        axes[0].set_title('滚动年化收益率', fontsize=12, fontweight='bold')
        axes[0].set_ylabel('收益率 (%)', fontsize=10)
        axes[0].grid(True, alpha=0.3)
        axes[0].spines['top'].set_visible(False)
        axes[0].spines['right'].set_visible(False)
        
        # 滚动波动率
        axes[1].plot(rolling_data.index, rolling_data['rolling_volatility'] * 100, 
                    color=self.colors['secondary'], linewidth=2)
        axes[1].set_title('滚动年化波动率', fontsize=12, fontweight='bold')
        axes[1].set_ylabel('波动率 (%)', fontsize=10)
        axes[1].grid(True, alpha=0.3)
        axes[1].spines['top'].set_visible(False)
        axes[1].spines['right'].set_visible(False)
        
        # 滚动夏普比率
        axes[2].plot(rolling_data.index, rolling_data['rolling_sharpe'], 
                    color=self.colors['accent'], linewidth=2)
        axes[2].axhline(y=0, color='gray', linestyle='--', alpha=0.5)
        axes[2].set_title('滚动夏普比率', fontsize=12, fontweight='bold')
        axes[2].set_xlabel('日期', fontsize=10)
        axes[2].set_ylabel('夏普比率', fontsize=10)
        axes[2].grid(True, alpha=0.3)
        axes[2].spines['top'].set_visible(False)
        axes[2].spines['right'].set_visible(False)
        
        if title is None:
            title = f'{symbol} 滚动风险指标'
        fig.suptitle(title, fontsize=16, fontweight='bold')
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=self.dpi, bbox_inches='tight')
        
        if show:
            plt.show()
        else:
            plt.close()
    
    def plot_performance_summary(self, metrics: Dict, symbol: str,
                               title: Optional[str] = None, save_path: Optional[str] = None, show: bool = False) -> None:
        """
        绘制业绩指标汇总图
        
        Args:
            metrics: 业绩指标字典
            symbol: 股票代码
            title: 图表标题
            save_path: 保存路径
        """
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 10), dpi=self.dpi)
        
        # 1. 收益风险指标
        metric_names = ['年化收益率', '年化波动率', '夏普比率', '最大回撤']
        metric_values = [
            metrics.get('annual_return', 0) * 100,
            metrics.get('volatility', 0) * 100,
            metrics.get('sharpe_ratio', 0),
            abs(metrics.get('max_drawdown', 0)) * 100
        ]
        
        colors = [self.colors['primary'], self.colors['secondary'], 
                 self.colors['accent'], self.colors['success']]
        bars = ax1.bar(metric_names, metric_values, color=colors, alpha=0.7)
        ax1.set_title('主要风险指标', fontsize=12, fontweight='bold')
        ax1.set_ylabel('数值', fontsize=10)
        
        # 添加数值标签
        for bar, value in zip(bars, metric_values):
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                    f'{value:.2f}', ha='center', va='bottom', fontsize=9)
        
        plt.setp(ax1.xaxis.get_majorticklabels(), rotation=45)
        ax1.grid(True, alpha=0.3, axis='y')
        
        # 2. 胜率统计
        win_rate = metrics.get('win_rate', 0) * 100
        lose_rate = 100 - win_rate
        
        labels = ['胜率', '败率']
        sizes = [win_rate, lose_rate]
        colors_pie = [self.colors['success'], self.colors['accent']]
        
        ax2.pie(sizes, labels=labels, colors=colors_pie, autopct='%1.1f%%', startangle=90)
        ax2.set_title('胜负比例', fontsize=12, fontweight='bold')
        
        # 3. 风险指标对比
        risk_metrics = ['VaR(5%)', 'CVaR(5%)', '卡尔马比率', '索提诺比率']
        risk_values = [
            abs(metrics.get('var_5%', 0)) * 100,
            abs(metrics.get('cvar_5%', 0)) * 100,
            metrics.get('calmar_ratio', 0),
            metrics.get('sortino_ratio', 0)
        ]
        
        ax3.barh(risk_metrics, risk_values, color=self.colors['secondary'], alpha=0.7)
        ax3.set_title('高级风险指标', fontsize=12, fontweight='bold')
        ax3.set_xlabel('数值', fontsize=10)
        ax3.grid(True, alpha=0.3, axis='x')
        
        # 4. 盈亏分析
        avg_win = metrics.get('avg_win', 0) * 100
        avg_loss = abs(metrics.get('avg_loss', 0)) * 100
        
        profit_loss = ['平均盈利', '平均亏损']
        values = [avg_win, avg_loss]
        colors_bar = [self.colors['success'], self.colors['accent']]
        
        bars = ax4.bar(profit_loss, values, color=colors_bar, alpha=0.7)
        ax4.set_title('平均盈亏分析', fontsize=12, fontweight='bold')
        ax4.set_ylabel('收益率 (%)', fontsize=10)
        
        # 添加数值标签
        for bar, value in zip(bars, values):
            height = bar.get_height()
            ax4.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                    f'{value:.2f}%', ha='center', va='bottom', fontsize=9)
        
        ax4.grid(True, alpha=0.3, axis='y')
        
        if title is None:
            title = f'{symbol} 业绩指标汇总'
        fig.suptitle(title, fontsize=16, fontweight='bold')
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=self.dpi, bbox_inches='tight')
        
        if show:
            plt.show()
        else:
            plt.close() 

    def plot_multi_stocks_comprehensive(self, returns_data: Dict[str, pd.Series], 
                                      metrics_data: Dict[str, Dict],
                                      benchmark_returns: Optional[pd.Series] = None,
                                      title: Optional[str] = None, 
                                      save_path: Optional[str] = None, 
                                      show: bool = False) -> None:
        """
        绘制多股票综合对比图表（4个子图）
        
        Args:
            returns_data: 收益率数据字典
            metrics_data: 指标数据字典
            benchmark_returns: 基准收益率
            title: 图表标题
            save_path: 保存路径
            show: 是否显示图表
        """
        # 创建2x2的子图布局
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12), dpi=self.dpi)
        
        # 设置整体标题
        if title is None:
            title = '多股票综合对比分析'
        fig.suptitle(title, fontsize=18, fontweight='bold', y=0.98)
        
        # 颜色配置
        colors = [self.colors['primary'], self.colors['secondary'], self.colors['accent'], 
                 self.colors['success'], '#8A2BE2', '#FF6347', '#32CD32', '#FF69B4']
        
        # 子图1: 累计收益率对比
        cumulative_returns = {}
        for label, returns in returns_data.items():
            cumulative_returns[label] = (1 + returns).cumprod() - 1
        
        if benchmark_returns is not None:
            cumulative_returns['基准'] = (1 + benchmark_returns).cumprod() - 1
        
        for i, (label, cum_ret) in enumerate(cumulative_returns.items()):
            color = self.colors['benchmark'] if label == '基准' else colors[i % len(colors)]
            linestyle = '--' if label == '基准' else '-'
            linewidth = 2.5 if label == '基准' else 2
            
            ax1.plot(cum_ret.index, cum_ret.values * 100, 
                    color=color, linewidth=linewidth, linestyle=linestyle, label=label)
        
        ax1.set_title('累计收益率对比', fontsize=14, fontweight='bold')
        ax1.set_ylabel('累计收益率 (%)', fontsize=12)
        ax1.grid(True, alpha=0.3)
        ax1.legend(loc='upper left', fontsize=10)
        ax1.spines['top'].set_visible(False)
        ax1.spines['right'].set_visible(False)
        
        # 子图2: 风险收益散点图
        returns_list = []
        volatilities_list = []
        labels = []
        
        for label, metrics in metrics_data.items():
            if 'annual_return' in metrics and 'volatility' in metrics:
                returns_list.append(metrics['annual_return'] * 100)
                volatilities_list.append(metrics['volatility'] * 100)
                labels.append(label)
        
        for i, (ret, vol, label) in enumerate(zip(returns_list, volatilities_list, labels)):
            ax2.scatter(vol, ret, color=colors[i % len(colors)], s=100, alpha=0.7, 
                       edgecolors='black', linewidth=1)
            ax2.annotate(label, (vol, ret), xytext=(5, 5), textcoords='offset points',
                        fontsize=10, ha='left')
        
        ax2.set_title('风险收益散点图', fontsize=14, fontweight='bold')
        ax2.set_xlabel('年化波动率 (%)', fontsize=12)
        ax2.set_ylabel('年化收益率 (%)', fontsize=12)
        ax2.grid(True, alpha=0.3)
        ax2.spines['top'].set_visible(False)
        ax2.spines['right'].set_visible(False)
        
        # 添加象限线
        if returns_list and volatilities_list:
            mean_return = np.mean(returns_list)
            mean_vol = np.mean(volatilities_list)
            ax2.axhline(y=mean_return, color='gray', linestyle='--', alpha=0.5)
            ax2.axvline(x=mean_vol, color='gray', linestyle='--', alpha=0.5)
        
        # 子图3: 各项指标雷达图
        if len(metrics_data) > 0:
            # 准备雷达图数据
            metrics_names = ['年化收益率', '夏普比率', '最大回撤', '波动率']
            
            # 标准化数据（转换为0-1范围）
            all_metrics = {}
            for name in metrics_names:
                all_metrics[name] = []
            
            for label, metrics in metrics_data.items():
                all_metrics['年化收益率'].append(metrics.get('annual_return', 0))
                all_metrics['夏普比率'].append(metrics.get('sharpe_ratio', 0))
                all_metrics['最大回撤'].append(abs(metrics.get('max_drawdown', 0)))
                all_metrics['波动率'].append(metrics.get('volatility', 0))
            
            # 绘制条形图代替雷达图（更直观）
            x_pos = np.arange(len(metrics_names))
            width = 0.8 / len(metrics_data)
            
            for i, (label, metrics) in enumerate(metrics_data.items()):
                values = [
                    metrics.get('annual_return', 0) * 100,
                    metrics.get('sharpe_ratio', 0),
                    abs(metrics.get('max_drawdown', 0)) * 100,
                    metrics.get('volatility', 0) * 100
                ]
                
                ax3.bar(x_pos + i * width, values, width, 
                       color=colors[i % len(colors)], alpha=0.7, label=label)
            
            ax3.set_title('关键指标对比', fontsize=14, fontweight='bold')
            ax3.set_xlabel('指标', fontsize=12)
            ax3.set_ylabel('数值', fontsize=12)
            ax3.set_xticks(x_pos + width * (len(metrics_data) - 1) / 2)
            ax3.set_xticklabels(metrics_names, rotation=45, ha='right')
            ax3.legend(loc='upper left', fontsize=10)
            ax3.grid(True, alpha=0.3)
            ax3.spines['top'].set_visible(False)
            ax3.spines['right'].set_visible(False)
        
        # 子图4: 收益率分布直方图
        for i, (label, returns) in enumerate(returns_data.items()):
            ax4.hist(returns * 100, bins=30, alpha=0.6, color=colors[i % len(colors)], 
                    label=label, density=True, edgecolor='black', linewidth=0.5)
        
        if benchmark_returns is not None:
            ax4.hist(benchmark_returns * 100, bins=30, alpha=0.6, 
                    color=self.colors['benchmark'], label='基准', density=True,
                    edgecolor='black', linewidth=0.5)
        
        ax4.set_title('日收益率分布', fontsize=14, fontweight='bold')
        ax4.set_xlabel('日收益率 (%)', fontsize=12)
        ax4.set_ylabel('密度', fontsize=12)
        ax4.legend(loc='upper right', fontsize=10)
        ax4.grid(True, alpha=0.3)
        ax4.spines['top'].set_visible(False)
        ax4.spines['right'].set_visible(False)
        
        # 调整子图间距
        plt.tight_layout()
        plt.subplots_adjust(top=0.93)
        
        if save_path:
            plt.savefig(save_path, dpi=self.dpi, bbox_inches='tight')
        
        if show:
            plt.show()
        else:
            plt.close() 