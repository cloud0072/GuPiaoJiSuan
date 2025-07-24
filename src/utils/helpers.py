"""
辅助函数模块
"""

import pandas as pd
import re
from datetime import datetime
from typing import Optional, Union


def format_date(date: Union[str, datetime]) -> str:
    """
    格式化日期为标准格式
    
    Args:
        date: 日期字符串或datetime对象
        
    Returns:
        格式化后的日期字符串 'YYYY-MM-DD'
    """
    if isinstance(date, str):
        # 尝试解析常见的日期格式
        date_formats = ['%Y-%m-%d', '%Y/%m/%d', '%Y%m%d', '%Y-%m-%d %H:%M:%S']
        for fmt in date_formats:
            try:
                parsed_date = datetime.strptime(date, fmt)
                return parsed_date.strftime('%Y-%m-%d')
            except ValueError:
                continue
        # 如果无法解析，返回原始字符串
        return date
    elif isinstance(date, datetime):
        return date.strftime('%Y-%m-%d')
    else:
        return str(date)


def validate_symbol(symbol: str) -> bool:
    """
    验证股票代码格式
    
    Args:
        symbol: 股票代码
        
    Returns:
        是否为有效的股票代码
    """
    if not isinstance(symbol, str):
        return False
    
    # 移除空格
    symbol = symbol.strip()
    
    # 检查长度
    if len(symbol) != 6:
        return False
    
    # 检查是否为数字
    if not symbol.isdigit():
        return False
    
    return True


def clean_symbol(symbol: str) -> str:
    """
    清理股票代码
    
    Args:
        symbol: 原始股票代码
        
    Returns:
        清理后的股票代码
    """
    if not isinstance(symbol, str):
        return str(symbol)
    
    # 移除空格和特殊字符
    symbol = re.sub(r'[^\d]', '', symbol)
    
    # 确保长度为6位
    if len(symbol) < 6:
        symbol = symbol.zfill(6)
    elif len(symbol) > 6:
        symbol = symbol[:6]
    
    return symbol


def get_stock_name_mapping() -> dict:
    """
    获取常见股票代码到名称的映射
    
    Returns:
        股票代码到名称的字典
    """
    return {
        # 主要指数
        '000001': '上证指数',
        '000300': '沪深300',
        '000905': '中证500',
        '399001': '深证成指',
        '399006': '创业板指',
        
        # 热门ETF
        '510300': '沪深300ETF',
        '510500': '中证500ETF',
        '159915': '创业板ETF',
        '510050': '上证50ETF',
        '159919': '沪深300ETF',
        
        # 热门股票
        '000002': '万科A',
        '000858': '五粮液',
        '600036': '招商银行',
        '600519': '贵州茅台',
        '000001': '平安银行',
    }


def format_percentage(value: float, decimal_places: int = 2) -> str:
    """
    格式化百分比
    
    Args:
        value: 数值
        decimal_places: 小数位数
        
    Returns:
        格式化的百分比字符串
    """
    return f"{value * 100:.{decimal_places}f}%"


def format_number(value: float, decimal_places: int = 2) -> str:
    """
    格式化数字
    
    Args:
        value: 数值
        decimal_places: 小数位数
        
    Returns:
        格式化的数字字符串
    """
    return f"{value:.{decimal_places}f}"


def calculate_period_return(data: pd.DataFrame, start_date: str, end_date: str, 
                          price_column: str = '收盘') -> Optional[float]:
    """
    计算指定期间的收益率
    
    Args:
        data: 价格数据DataFrame
        start_date: 开始日期
        end_date: 结束日期
        price_column: 价格列名
        
    Returns:
        期间收益率
    """
    try:
        # 确保日期列为datetime类型
        if '日期' in data.columns:
            data = data.copy()
            data['日期'] = pd.to_datetime(data['日期'])
            data = data.set_index('日期')
        
        # 过滤日期范围
        start_date = pd.to_datetime(start_date)
        end_date = pd.to_datetime(end_date)
        
        filtered_data = data[(data.index >= start_date) & (data.index <= end_date)]
        
        if len(filtered_data) < 2:
            return None
        
        start_price = filtered_data[price_column].iloc[0]
        end_price = filtered_data[price_column].iloc[-1]
        
        return (end_price - start_price) / start_price
        
    except Exception:
        return None


def align_data_by_date(*dataframes: pd.DataFrame) -> list:
    """
    按日期对齐多个DataFrame
    
    Args:
        *dataframes: 多个DataFrame
        
    Returns:
        对齐后的DataFrame列表
    """
    if not dataframes:
        return []
    
    # 确保所有DataFrame都有日期索引
    aligned_dfs = []
    for df in dataframes:
        if '日期' in df.columns:
            df = df.copy()
            df['日期'] = pd.to_datetime(df['日期'])
            df = df.set_index('日期')
        aligned_dfs.append(df)
    
    # 找到共同的日期范围
    common_dates = aligned_dfs[0].index
    for df in aligned_dfs[1:]:
        common_dates = common_dates.intersection(df.index)
    
    # 按共同日期过滤所有DataFrame
    result = []
    for df in aligned_dfs:
        result.append(df.loc[common_dates].sort_index())
    
    return result 