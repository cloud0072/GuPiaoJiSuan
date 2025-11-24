import pandas as pd
import numpy as np
import os
from datetime import datetime
from indexes import etfs
from snowball import download_data, download_etfs

# 获取项目根目录路径
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data')
OUTPUT_DIR = os.path.join(BASE_DIR, 'output')

def load_stock_data(symbol, start_date=None):
    """加载股票数据并计算每日涨跌幅"""
    try:
        # 读取Excel文件
        df = pd.read_excel(os.path.join(DATA_DIR, f'download_{symbol}.xlsx'))
        
        # 转换日期格式
        df['date'] = pd.to_datetime(df['日期Date'], format='%Y%m%d')

        if start_date:
            df = df[df['date'] >= start_date]
        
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

def load_etf_data(symbol, start_date=None):
    """加载ETF数据并计算每日涨跌幅"""
    try:
        # 首先检查是否存在已下载的数据文件
        try:
            df = pd.read_excel(os.path.join(DATA_DIR, f'download_{symbol}.xlsx'))
        except FileNotFoundError:
            # 如果文件不存在，则下载数据
            if start_date:
                dfs = download_data([symbol], start_date)
                if dfs and len(dfs) > 0:
                    df = dfs[0]
                else:
                    print(f"无法下载{symbol}的数据")
                    return None
            else:
                print(f"文件不存在且未提供开始日期: {symbol}")
                return None
       
        # 转换日期格式
        df['date'] = pd.to_datetime(df['日期Date'], format='%Y%m%d')

        if start_date:
            # 如果start_date是字符串，需要转换为datetime
            if isinstance(start_date, str):
                start_date = pd.to_datetime(start_date, format='%Y%m%d')
            df = df[df['date'] >= start_date]
        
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

def calculate_up_down_days(df):
    """计算上涨天数、下跌天数和比例"""
    if df is None or len(df) == 0:
        return None
        
    # 计算涨跌情况
    up_days = len(df[df['涨跌幅'] > 0])
    down_days = len(df[df['涨跌幅'] < 0])
    flat_days = len(df[df['涨跌幅'] == 0])
    total_days = len(df)
    
    up_ratio = up_days / total_days * 100 if total_days > 0 else 0
    down_ratio = down_days / total_days * 100 if total_days > 0 else 0
    
    return {
        'total_days': total_days,
        'up_days': up_days,
        'down_days': down_days,
        'flat_days': flat_days,
        'up_ratio': up_ratio,
        'down_ratio': down_ratio,
        'start_date': df.index.min(),
        'end_date': df.index.max()
    }

def main():
    print("=== ETF上涨下跌天数统计 ===")
    print(f"统计时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("-" * 100)
    
    # 存储所有结果
    results = []
    info = download_etfs()
    
    for item in info:
        symbol = item['symbol']
        name = item['name']
        print(f"正在处理: {symbol} - {name}")
        
        # 加载数据
        df = load_etf_data(symbol, '20190101')    
        
        if df is None:
            print(f"  跳过 {symbol} - 数据加载失败")
            continue
            
        # 计算统计信息
        stats = calculate_up_down_days(df)
        
        if stats is None:
            print(f"  跳过 {symbol} - 统计计算失败")
            continue
            
        # 添加到结果列表
        result = {
            'symbol': symbol,
            'name': name,
            **stats
        }
        results.append(result)
        
    if not results:
        print("没有成功处理的ETF数据")
        return
    
    # 创建DataFrame保存结果
    df_results = pd.DataFrame(results)
    
    # 保存到Excel
    output_file = os.path.join(OUTPUT_DIR, f'etf_up_down_statistics_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx')
    df_results.to_excel(output_file, index=False)
    print(f"\n详细结果已保存到: {output_file}")
    
    # 打印汇总统计
    print("\n=== 汇总统计 ===")
    print(f"成功处理的ETF数量: {len(results)}")
    print(f"平均上涨天数比例: {df_results['up_ratio'].mean():.1f}%")
    print(f"平均下跌天数比例: {df_results['down_ratio'].mean():.1f}%")
    
    # 找出上涨比例最高和最低的ETF
    max_up_ratio = df_results.loc[df_results['up_ratio'].idxmax()]
    min_up_ratio = df_results.loc[df_results['up_ratio'].idxmin()]
    
    print(f"\n上涨比例最高的ETF: {max_up_ratio['symbol']} - {max_up_ratio['name']} ({max_up_ratio['up_ratio']:.1f}%)")
    print(f"上涨比例最低的ETF: {min_up_ratio['symbol']} - {min_up_ratio['name']} ({min_up_ratio['up_ratio']:.1f}%)")
    
    # 按上涨比例排序显示前10名
    print(f"\n=== 上涨比例TOP 10 ===")
    top_10 = df_results.nlargest(10, 'up_ratio')
    print(f"{'排名':<4} {'ETF代码':<15} {'ETF名称':<25} {'上涨比例':<8}")
    print("-" * 60)
    for i, row in enumerate(top_10.itertuples(), 1):
        print(f"{i:<4} {row.symbol:<15} {row.name:<25} {row.up_ratio:<8.1f}%")

if __name__ == '__main__':
    main()