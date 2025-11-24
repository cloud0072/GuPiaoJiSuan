import os
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import matplotlib.dates as mpd
import matplotlib.pylab as mpl
import warnings

# 获取项目根目录路径
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data')
OUTPUT_DIR = os.path.join(BASE_DIR, 'output')

warnings.filterwarnings('ignore')

# 设置中文字体
mpl.rcParams['font.sans-serif'] = ['FangSong']
mpl.rcParams['axes.unicode_minus'] = False
plt.switch_backend('TkAgg')

def calc_pct_change(current_price, previous_price):
    """计算涨跌幅"""
    if previous_price == 0:
        return 0
    return round((current_price - previous_price) / previous_price * 100, 2)

def load_stock_data(symbol):
    """加载股票数据并计算每日涨跌幅"""
    try:
        # 读取Excel文件
        df = pd.read_excel(os.path.join(DATA_DIR, f'download_{symbol}.xlsx'))
        
        # 转换日期格式
        df['date'] = pd.to_datetime(df['日期Date'], format='%Y%m%d')
        
        # 按日期排序
        df = df.sort_values('date')
        
        # 计算每日涨跌幅（相对于前一日收盘价）
        df['涨跌幅'] = df['收盘Close'].pct_change() * 100
        
        # 删除第一行（无法计算涨跌幅）
        df = df.dropna()
        
        # 设置日期为索引
        df.set_index('date', inplace=True)
        
        return df[['开盘Open', '收盘Close', '最高High', '最低Low', '涨跌幅']]
        
    except Exception as e:
        print(f"读取{symbol}数据时出错: {e}")
        return None

def compare_stocks(symbol1, symbol2, start_date=None, end_date=None):
    """对比两只股票的涨跌关系"""
    
    # 加载数据
    print(f"正在加载 {symbol1} 和 {symbol2} 的数据...")
    df1 = load_stock_data(symbol1)
    df2 = load_stock_data(symbol2)
    
    if df1 is None or df2 is None:
        print("数据加载失败")
        return None
    
    # 合并数据
    merged_df = pd.merge(df1[['涨跌幅']], df2[['涨跌幅']], 
                        left_index=True, right_index=True, 
                        suffixes=(f'_{symbol1}', f'_{symbol2}'))
    
    # 过滤日期范围
    if start_date:
        merged_df = merged_df[merged_df.index >= start_date]
    if end_date:
        merged_df = merged_df[merged_df.index <= end_date]
    
    if len(merged_df) == 0:
        print("指定日期范围内没有数据")
        return None
    
    # 计算涨跌情况
    symbol1_col = f'涨跌幅_{symbol1}'
    symbol2_col = f'涨跌幅_{symbol2}'
    
    # 添加涨跌标志
    merged_df[f'{symbol1}_涨跌'] = merged_df[symbol1_col].apply(lambda x: 1 if x > 0 else (-1 if x < 0 else 0))
    merged_df[f'{symbol2}_涨跌'] = merged_df[symbol2_col].apply(lambda x: 1 if x > 0 else (-1 if x < 0 else 0))
    
    # 统计各种情况
    total_days = len(merged_df)
    
    # 同时上涨（两只股票都上涨）
    both_up = len(merged_df[(merged_df[f'{symbol1}_涨跌'] == 1) & (merged_df[f'{symbol2}_涨跌'] == 1)])
    
    # 同时下跌（两只股票都下跌）
    both_down = len(merged_df[(merged_df[f'{symbol1}_涨跌'] == -1) & (merged_df[f'{symbol2}_涨跌'] == -1)])
    
    # 不同涨跌（一涨一跌）
    different_trend = len(merged_df[(merged_df[f'{symbol1}_涨跌'] * merged_df[f'{symbol2}_涨跌']) == -1])
    
    # symbol1上涨天数
    symbol1_up_days = len(merged_df[merged_df[f'{symbol1}_涨跌'] == 1])
    
    # symbol1下跌天数
    symbol1_down_days = len(merged_df[merged_df[f'{symbol1}_涨跌'] == -1])
    
    # symbol2上涨天数
    symbol2_up_days = len(merged_df[merged_df[f'{symbol2}_涨跌'] == 1])
    
    # symbol2下跌天数
    symbol2_down_days = len(merged_df[merged_df[f'{symbol2}_涨跌'] == -1])
    
    # 平盘天数
    symbol1_flat_days = len(merged_df[merged_df[f'{symbol1}_涨跌'] == 0])
    symbol2_flat_days = len(merged_df[merged_df[f'{symbol2}_涨跌'] == 0])
    
    # 计算相关系数
    correlation = merged_df[symbol1_col].corr(merged_df[symbol2_col])
    
    # 输出统计结果
    print(f"\n=== {symbol1} 与 {symbol2} 涨跌关系分析 ===")
    print(f"分析时间范围: {merged_df.index.min().strftime('%Y-%m-%d')} 至 {merged_df.index.max().strftime('%Y-%m-%d')}")
    print(f"总交易天数: {total_days}")
    print(f"\n--- 涨跌统计 ---")
    print(f"{symbol1} 上涨天数: {symbol1_up_days} ({symbol1_up_days/total_days*100:.1f}%)")
    print(f"{symbol1} 下跌天数: {symbol1_down_days} ({symbol1_down_days/total_days*100:.1f}%)")
    print(f"{symbol1} 平盘天数: {symbol1_flat_days} ({symbol1_flat_days/total_days*100:.1f}%)")
    print(f"{symbol2} 上涨天数: {symbol2_up_days} ({symbol2_up_days/total_days*100:.1f}%)")
    print(f"{symbol2} 下跌天数: {symbol2_down_days} ({symbol2_down_days/total_days*100:.1f}%)")
    print(f"{symbol2} 平盘天数: {symbol2_flat_days} ({symbol2_flat_days/total_days*100:.1f}%)")
    
    print(f"\n--- 联动分析 ---")
    print(f"同时上涨天数: {both_up} ({both_up/total_days*100:.1f}%)")
    print(f"同时下跌天数: {both_down} ({both_down/total_days*100:.1f}%)")
    print(f"不同涨跌天数: {different_trend} ({different_trend/total_days*100:.1f}%)")
    print(f"同向变动天数: {both_up + both_down} ({(both_up + both_down)/total_days*100:.1f}%)")
    
    print(f"\n--- 相关性分析 ---")
    print(f"涨跌幅相关系数: {correlation:.4f}")
    
    # 绘制散点图
    plt.figure(figsize=(12, 8))
    
    # 子图1：涨跌幅散点图
    plt.subplot(2, 2, 1)
    plt.scatter(merged_df[symbol1_col], merged_df[symbol2_col], alpha=0.6, s=20)
    plt.xlabel(f'{symbol1} 涨跌幅 (%)')
    plt.ylabel(f'{symbol2} 涨跌幅 (%)')
    plt.title(f'{symbol1} vs {symbol2} 涨跌幅散点图')
    plt.grid(True, alpha=0.3)
    
    # 添加趋势线
    z = np.polyfit(merged_df[symbol1_col], merged_df[symbol2_col], 1)
    p = np.poly1d(z)
    plt.plot(merged_df[symbol1_col], p(merged_df[symbol1_col]), "r--", alpha=0.8)
    
    # 子图2：时间序列对比
    plt.subplot(2, 2, 2)
    plt.plot(merged_df.index, merged_df[symbol1_col], label=symbol1, alpha=0.7)
    plt.plot(merged_df.index, merged_df[symbol2_col], label=symbol2, alpha=0.7)
    plt.xlabel('日期')
    plt.ylabel('涨跌幅 (%)')
    plt.title('涨跌幅时间序列对比')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    # 子图3：涨跌关系统计柱状图
    plt.subplot(2, 2, 3)
    categories = ['同时上涨', '同时下跌', '不同涨跌']
    values = [both_up, both_down, different_trend]
    colors = ['red', 'green', 'orange']
    plt.bar(categories, values, color=colors, alpha=0.7)
    plt.ylabel('天数')
    plt.title('涨跌关系统计')
    for i, v in enumerate(values):
        plt.text(i, v + total_days*0.01, f'{v}\n({v/total_days*100:.1f}%)', 
                ha='center', va='bottom')
    
    # 子图4：相关系数可视化
    plt.subplot(2, 2, 4)
    plt.text(0.5, 0.7, f'相关系数', ha='center', va='center', fontsize=14, fontweight='bold')
    plt.text(0.5, 0.5, f'{correlation:.4f}', ha='center', va='center', fontsize=24, fontweight='bold')
    
    corr_strength = ""
    if abs(correlation) >= 0.7:
        corr_strength = "强相关"
    elif abs(correlation) >= 0.3:
        corr_strength = "中等相关"
    else:
        corr_strength = "弱相关"
    
    plt.text(0.5, 0.3, corr_strength, ha='center', va='center', fontsize=12)
    plt.xlim(0, 1)
    plt.ylim(0, 1)
    plt.axis('off')
    
    plt.tight_layout()
    
    # 保存图片
    output_filename = os.path.join(OUTPUT_DIR, f'compare_pct_hl_{symbol1}_vs_{symbol2}.png')
    plt.savefig(output_filename, dpi=300, bbox_inches='tight')
    print(f"\n图表已保存至: {output_filename}")
    
    plt.show()
    
    # 保存详细数据到Excel
    output_excel = os.path.join(OUTPUT_DIR, f'compare_pct_hl_{symbol1}_vs_{symbol2}.xlsx')
    with pd.ExcelWriter(output_excel) as writer:
        merged_df.to_excel(writer, sheet_name='涨跌对比数据')
        
        # 创建统计摘要
        summary_data = {
            '项目': ['总交易天数', f'{symbol1}上涨天数', f'{symbol1}下跌天数', f'{symbol1}平盘天数',
                    f'{symbol2}上涨天数', f'{symbol2}下跌天数', f'{symbol2}平盘天数',
                    '同时上涨天数', '同时下跌天数', '不同涨跌天数', '同向变动天数', '相关系数'],
            '数值': [total_days, symbol1_up_days, symbol1_down_days, symbol1_flat_days,
                    symbol2_up_days, symbol2_down_days, symbol2_flat_days,
                    both_up, both_down, different_trend, both_up + both_down, correlation],
            '百分比': [100, symbol1_up_days/total_days*100, symbol1_down_days/total_days*100, symbol1_flat_days/total_days*100,
                     symbol2_up_days/total_days*100, symbol2_down_days/total_days*100, symbol2_flat_days/total_days*100,
                     both_up/total_days*100, both_down/total_days*100, different_trend/total_days*100, 
                     (both_up + both_down)/total_days*100, correlation*100]
        }
        summary_df = pd.DataFrame(summary_data)
        summary_df.to_excel(writer, sheet_name='统计摘要', index=False)
    
    print(f"详细数据已保存至: {output_excel}")
    
    return merged_df

def main():
    """主函数"""
    # 要对比的两只股票
    # symbol1 = 'SH510500'  # 中证500ETF
    # symbol1 = 'SH510300'  # 中证500ETF
    symbol1 = 'SH510050'  # 中证500ETF
    # symbol2 = 'SH563020'  # 
    symbol2 = 'SH512890'  # 
    
    # 设置日期范围（可选）
    start_date = '2019-01-01'
    end_date = '2026-01-01'
    # start_date = None  # 不限制开始日期
    # end_date = None    # 不限制结束日期
    
    # 进行对比分析
    result = compare_stocks(symbol1, symbol2, start_date, end_date)
    
    if result is not None:
        print("\n分析完成！")
    else:
        print("\n分析失败，请检查数据文件是否存在。")

if __name__ == "__main__":
    main()
