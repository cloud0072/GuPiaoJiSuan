"""
基础股票分析示例
演示如何使用数据管理器、业绩分析器和图表生成器进行股票分析
"""

import sys
import os
from datetime import datetime, timedelta
import pandas as pd
import numpy as np

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.core.data_manager import DataManager
from src.analysis.performance_analyzer import PerformanceAnalyzer
from src.analysis.chart_generator import ChartGenerator
from src.utils.helpers import get_stock_name_mapping, format_percentage, align_data_by_date


def main():
    """主函数：演示基础股票分析流程"""
    print("=" * 60)
    print("股票基础分析示例")
    print("=" * 60)
    
    # 1. 初始化组件
    print("\n1. 初始化分析组件...")
    data_manager = DataManager()
    performance_analyzer = PerformanceAnalyzer()
    chart_generator = ChartGenerator()
    
    # 2. 配置分析参数
    # 分析标的
    target_symbol = '510300'  # 沪深300ETF
    benchmark_symbol = '000300'  # 沪深300指数作为基准
    
    # 时间范围
    end_date = datetime.now().strftime('%Y-%m-%d')
    start_date = (datetime.now() - timedelta(days=365*5)).strftime('%Y-%m-%d')  # 2年数据
    
    # 获取股票名称映射
    name_mapping = get_stock_name_mapping()
    target_name = name_mapping.get(target_symbol, target_symbol)
    benchmark_name = name_mapping.get(benchmark_symbol, benchmark_symbol)
    
    print(f"分析标的: {target_name} ({target_symbol})")
    print(f"基准指数: {benchmark_name} ({benchmark_symbol})")
    print(f"分析期间: {start_date} 至 {end_date}")
    
    # 3. 获取数据
    print("\n2. 获取数据...")
    target_data = data_manager.get_data(target_symbol, start_date, end_date)
    benchmark_data = data_manager.get_data(benchmark_symbol, start_date, end_date)
    
    if target_data is None or benchmark_data is None:
        print("数据获取失败，请检查网络连接或股票代码")
        return
    
    print(f"目标数据: {len(target_data)} 条记录")
    print(f"基准数据: {len(benchmark_data)} 条记录")
    
    # 4. 数据对齐
    print("\n3. 数据预处理...")
    target_aligned, benchmark_aligned = align_data_by_date(target_data, benchmark_data)
    
    if len(target_aligned) == 0 or len(benchmark_aligned) == 0:
        print("数据对齐失败，请检查数据完整性")
        return
    
    print(f"对齐后数据: {len(target_aligned)} 条记录")
    
    # 5. 计算收益率
    print("\n4. 计算收益率...")
    target_returns = performance_analyzer.calculate_returns(target_aligned)
    benchmark_returns = performance_analyzer.calculate_returns(benchmark_aligned)
    
    print(f"目标收益率数据: {len(target_returns)} 条")
    print(f"基准收益率数据: {len(benchmark_returns)} 条")
    
    # 6. 业绩分析
    print("\n5. 业绩指标分析...")
    target_metrics = performance_analyzer.risk_metrics(target_returns)
    benchmark_metrics = performance_analyzer.risk_metrics(benchmark_returns)
    
    # 基准对比分析
    comparison_results = performance_analyzer.benchmark_comparison(target_returns, benchmark_returns)
    
    # 7. 输出分析结果
    print("\n6. 分析结果:")
    print("-" * 50)
    print(f"{'指标':<20} {'目标':<15} {'基准':<15}")
    print("-" * 50)
    
    metrics_to_display = [
        ('年化收益率', 'annual_return'),
        ('年化波动率', 'volatility'),
        ('夏普比率', 'sharpe_ratio'),
        ('最大回撤', 'max_drawdown'),
        ('总收益率', 'total_return'),
        ('胜率', 'win_rate'),
        ('卡尔马比率', 'calmar_ratio'),
        ('索提诺比率', 'sortino_ratio')
    ]
    
    for display_name, metric_key in metrics_to_display:
        target_value = target_metrics.get(metric_key, 0)
        benchmark_value = benchmark_metrics.get(metric_key, 0)
        
        if metric_key in ['annual_return', 'volatility', 'max_drawdown', 'total_return', 'win_rate']:
            target_str = format_percentage(target_value)
            benchmark_str = format_percentage(benchmark_value)
        else:
            target_str = f"{target_value:.2f}"
            benchmark_str = f"{benchmark_value:.2f}"
        
        print(f"{display_name:<20} {target_str:<15} {benchmark_str:<15}")
    
    # 相关性分析
    if len(comparison_results) > 0:
        print("\n相关性分析:")
        print("-" * 30)
        print(f"贝塔系数: {comparison_results.get('beta', 0):.3f}")
        print(f"阿尔法系数: {format_percentage(comparison_results.get('alpha', 0))}")
        print(f"信息比率: {comparison_results.get('information_ratio', 0):.3f}")
        print(f"跟踪误差: {format_percentage(comparison_results.get('tracking_error', 0))}")
        print(f"相关系数: {comparison_results.get('correlation', 0):.3f}")
    
    # 8. 生成图表
    print("\n7. 生成图表...")
    
    # 8.1 价格走势图
    print("正在生成价格走势图...")
    chart_generator.plot_price_chart(
        target_aligned, 
        target_symbol, 
        title=f'{target_name} 价格走势图',
        save_path=f'data/results/{target_symbol}_price_chart.png'
    )
    
    # 8.2 收益率对比图
    print("正在生成收益率对比图...")
    returns_data = {target_name: target_returns}
    
    chart_generator.plot_returns_comparison(
        returns_data,
        benchmark_returns,
        title=f'{target_name} vs {benchmark_name} 收益率对比',
        save_path=f'data/results/{target_symbol}_returns_comparison.png'
    )
    
    # 8.3 风险收益散点图
    print("正在生成风险收益散点图...")
    metrics_data = {
        target_name: target_metrics,
        benchmark_name: benchmark_metrics
    }
    
    chart_generator.plot_risk_return_scatter(
        metrics_data,
        title='风险收益散点图',
        save_path=f'data/results/{target_symbol}_risk_return_scatter.png'
    )
    
    # 8.4 回撤分析图
    print("正在生成回撤分析图...")
    chart_generator.plot_drawdown(
        target_returns,
        target_symbol,
        title=f'{target_name} 回撤分析',
        save_path=f'data/results/{target_symbol}_drawdown.png'
    )
    
    # 8.5 业绩指标汇总图
    print("正在生成业绩指标汇总图...")
    chart_generator.plot_performance_summary(
        target_metrics,
        target_symbol,
        title=f'{target_name} 业绩指标汇总',
        save_path=f'data/results/{target_symbol}_performance_summary.png'
    )
    
    # 8.6 滚动指标图
    print("正在生成滚动指标图...")
    rolling_data = performance_analyzer.rolling_metrics(target_returns, window=60)  # 60日滚动
    if len(rolling_data) > 0:
        chart_generator.plot_rolling_metrics(
            rolling_data,
            target_symbol,
            title=f'{target_name} 滚动风险指标',
            save_path=f'data/results/{target_symbol}_rolling_metrics.png'
        )
    
    print("\n8. 分析完成!")
    print("-" * 50)
    print(f"图表已保存至 data/results/ 目录")
    print(f"分析标的: {target_name} ({target_symbol})")
    print(f"基准指数: {benchmark_name} ({benchmark_symbol})")
    print(f"分析期间: {start_date} 至 {end_date}")
    
    # 9. 投资建议
    print("\n9. 投资建议分析:")
    print("-" * 30)
    
    # 根据分析结果给出建议
    annual_return = target_metrics.get('annual_return', 0)
    sharpe_ratio = target_metrics.get('sharpe_ratio', 0)
    max_drawdown = abs(target_metrics.get('max_drawdown', 0))
    
    if annual_return > 0.1 and sharpe_ratio > 1.0 and max_drawdown < 0.3:
        risk_level = "低风险"
        recommendation = "建议配置"
    elif annual_return > 0.05 and sharpe_ratio > 0.5 and max_drawdown < 0.5:
        risk_level = "中等风险"
        recommendation = "可以考虑"
    else:
        risk_level = "高风险"
        recommendation = "谨慎对待"
    
    print(f"风险等级: {risk_level}")
    print(f"投资建议: {recommendation}")
    
    if comparison_results.get('alpha', 0) > 0:
        print(f"相对基准有超额收益 ({format_percentage(comparison_results.get('alpha', 0))})")
    else:
        print(f"相对基准表现较弱 ({format_percentage(comparison_results.get('alpha', 0))})")
    
    print("\n" + "=" * 60)
    print("分析完成！请查看生成的图表以获取更详细的视觉分析结果。")
    print("=" * 60)


def analyze_multiple_stocks():
    """多股票对比分析示例"""
    print("\n" + "=" * 60)
    print("多股票对比分析示例")
    print("=" * 60)
    
    # 初始化组件
    data_manager = DataManager()
    performance_analyzer = PerformanceAnalyzer()
    chart_generator = ChartGenerator()
    
    # 分析多个ETF
    symbols = ['510300', '510500', '159915']  # 沪深300ETF, 中证500ETF, 创业板ETF
    benchmark_symbol = '000300'  # 沪深300指数
    
    # 时间范围
    end_date = datetime.now().strftime('%Y-%m-%d')
    start_date = (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d')
    
    # 获取数据
    data_dict = data_manager.batch_get_data(symbols + [benchmark_symbol], start_date, end_date)
    
    if len(data_dict) < 2:
        print("数据获取不足，无法进行对比分析")
        return
    
    # 计算收益率
    returns_data = {}
    metrics_data = {}
    name_mapping = get_stock_name_mapping()
    
    for symbol, data in data_dict.items():
        if symbol == benchmark_symbol:
            continue
        
        returns = performance_analyzer.calculate_returns(data)
        metrics = performance_analyzer.risk_metrics(returns)
        
        name = name_mapping.get(symbol, symbol)
        returns_data[name] = returns
        metrics_data[name] = metrics
    
    # 基准数据
    benchmark_returns = None
    if benchmark_symbol in data_dict:
        benchmark_returns = performance_analyzer.calculate_returns(data_dict[benchmark_symbol])
    
    # 生成对比图表
    print("正在生成多股票对比图表...")
    
    # 使用新的综合对比图表（4个子图）
    chart_generator.plot_multi_stocks_comprehensive(
        returns_data,
        metrics_data,
        benchmark_returns,
        title='多只ETF综合对比分析',
        save_path='data/results/multi_stocks_comparison.png'
    )
    
    # 单独的风险收益散点图
    chart_generator.plot_risk_return_scatter(
        metrics_data,
        title='多只ETF风险收益对比',
        save_path='data/results/multi_stocks_risk_return.png'
    )
    
    # 输出对比结果
    print("\n对比分析结果:")
    print("-" * 80)
    print(f"{'ETF名称':<15} {'年化收益率':<12} {'年化波动率':<12} {'夏普比率':<10} {'最大回撤':<10}")
    print("-" * 80)
    
    for name, metrics in metrics_data.items():
        print(f"{name:<15} {format_percentage(metrics.get('annual_return', 0)):<12} "
              f"{format_percentage(metrics.get('volatility', 0)):<12} "
              f"{metrics.get('sharpe_ratio', 0):<10.2f} "
              f"{format_percentage(abs(metrics.get('max_drawdown', 0))):<10}")
    
    print("\n多股票对比分析完成！")


if __name__ == "__main__":
    # 运行基础分析
    main()
    
    # 运行多股票对比分析
    analyze_multiple_stocks() 