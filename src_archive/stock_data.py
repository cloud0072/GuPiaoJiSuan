import os
from datetime import datetime
import akshare as ak
import pandas as pd


def get_history(symbol, start_date=None, end_date=None):
    """
    获取股票或ETF历史行情数据
    
    Args:
        symbol: 股票代码或ETF代码（6位数字）
        start_date: 开始日期，格式：'YYYY-MM-DD'，默认为当年1月1日
        end_date: 结束日期，格式：'YYYY-MM-DD'，默认为当前日期
    
    Returns:
        DataFrame: 历史行情数据
    """
    if start_date is None:
        start_date = datetime.now().strftime('%Y-01-01')
    
    if end_date is None:
        end_date = datetime.now().strftime('%Y-%m-%d')
    
    # 确保akshare目录存在
    akshare_dir = os.path.join('data', 'akshare')
    if not os.path.exists(akshare_dir):
        os.makedirs(akshare_dir)
    
    try:
        # 判断是股票还是ETF
        if is_etf(symbol):
            # ETF数据
            print(f"正在获取ETF {symbol} 的历史数据...")
            df = ak.fund_etf_hist_em(symbol=symbol, start_date=start_date)
            data_type = "ETF"
        else:
            # 股票数据
            print(f"正在获取股票 {symbol} 的历史数据...")
            df = ak.stock_zh_a_hist(symbol=symbol, period="daily", start_date=start_date)
            data_type = "股票"
        
        if df is None or df.empty:
            print(f"警告：未获取到 {symbol} 的数据")
            return None
        
        # 如果指定了结束日期，进行过滤
        if end_date:
            df['日期'] = pd.to_datetime(df['日期'])
            df = df[df['日期'] <= end_date]
            if df.empty:
                print(f"警告：在指定日期范围内未找到 {symbol} 的数据")
                return None
        
        # 保存数据到akshare目录
        filename = f"{symbol}.xlsx"
        filepath = os.path.join(akshare_dir, filename)
        df.to_excel(filepath, index=False)
        print(f"数据已保存到: {filepath}")
        
        # 显示数据基本信息
        print(f"获取到 {len(df)} 条数据")
        print(f"数据时间范围: {df.iloc[0]['日期']} 至 {df.iloc[-1]['日期']}")
        print(df.head())
        
        return df
        
    except Exception as e:
        print(f"获取 {symbol} 数据时发生错误: {str(e)}")
        return None


def is_etf(symbol):
    """
    判断代码是否为ETF
    
    Args:
        symbol: 6位股票/ETF代码
    
    Returns:
        bool: True为ETF，False为股票
    """
    # 简单判断：以5开头的通常是ETF
    # 更准确的判断需要查询具体的ETF列表
    return symbol.startswith('5')


def get_etf_list():
    """
    获取ETF列表
    
    Returns:
        DataFrame: ETF基本信息
    """
    try:
        print("正在获取ETF列表...")
        df = ak.fund_etf_fund_info_em()
        
        # 保存ETF列表
        akshare_dir = os.path.join('data', 'akshare')
        if not os.path.exists(akshare_dir):
            os.makedirs(akshare_dir)
        
        filepath = os.path.join(akshare_dir, 'etf_list.xlsx')
        df.to_excel(filepath, index=False)
        print(f"ETF列表已保存到: {filepath}")
        
        return df
        
    except Exception as e:
        print(f"获取ETF列表时发生错误: {str(e)}")
        return None


if __name__ == "__main__":
    # 测试股票数据获取
    print("=== 测试股票数据获取 ===")
    get_history('000001')  # 平安银行
    
    print("\n=== 测试ETF数据获取 ===")
    get_history('510300')  # 沪深300ETF
    
