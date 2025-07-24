"""
数据管理器 - 股票数据获取和缓存公共类
"""

import os
import hashlib
from datetime import datetime, timedelta
from typing import Optional, List, Union
import pandas as pd
import akshare as ak
from pathlib import Path


class DataManager:
    """股票数据获取和缓存管理器"""
    
    def __init__(self, cache_dir: str = 'data/cache'):
        """
        初始化数据管理器
        
        Args:
            cache_dir: 缓存目录路径
        """
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.cache_expiry = 24 * 60 * 60  # 24小时缓存过期时间
        
    def _get_cache_filename(self, symbol: str, data_type: str, start_date: str, end_date: str) -> Path:
        """
        生成缓存文件名
        
        Args:
            symbol: 股票代码
            data_type: 数据类型 (stock/etf/index)
            start_date: 开始日期
            end_date: 结束日期
            
        Returns:
            缓存文件路径
        """
        # 使用哈希避免文件名过长
        cache_key = f"{symbol}_{data_type}_{start_date}_{end_date}"
        hash_key = hashlib.md5(cache_key.encode()).hexdigest()
        return self.cache_dir / f"{symbol}_{data_type}_{hash_key}.xlsx"
    
    def _is_cache_valid(self, cache_file: Path) -> bool:
        """
        检查缓存是否有效
        
        Args:
            cache_file: 缓存文件路径
            
        Returns:
            缓存是否有效
        """
        if not cache_file.exists():
            return False
        
        # 检查文件修改时间
        file_time = os.path.getmtime(cache_file)
        current_time = datetime.now().timestamp()
        return (current_time - file_time) < self.cache_expiry
    
    def _load_from_cache(self, cache_file: Path) -> Optional[pd.DataFrame]:
        """
        从缓存加载数据
        
        Args:
            cache_file: 缓存文件路径
            
        Returns:
            DataFrame或None
        """
        try:
            if self._is_cache_valid(cache_file):
                print(f"从缓存加载数据: {cache_file.name}")
                return pd.read_excel(cache_file)
        except Exception as e:
            print(f"加载缓存失败: {e}")
        return None
    
    def _save_to_cache(self, data: pd.DataFrame, cache_file: Path) -> None:
        """
        保存数据到缓存
        
        Args:
            data: 要保存的数据
            cache_file: 缓存文件路径
        """
        try:
            data.to_excel(cache_file, index=False)
            print(f"数据已缓存: {cache_file.name}")
        except Exception as e:
            print(f"缓存保存失败: {e}")
    
    def _is_etf(self, symbol: str) -> bool:
        """
        判断代码是否为ETF
        
        Args:
            symbol: 股票代码
            
        Returns:
            是否为ETF
        """
        return symbol.startswith('5')
    
    def _is_index(self, symbol: str) -> bool:
        """
        判断代码是否为指数
        
        Args:
            symbol: 代码
            
        Returns:
            是否为指数
        """
        # 常见指数代码特征
        index_prefixes = ['000', '399']
        return any(symbol.startswith(prefix) for prefix in index_prefixes) and len(symbol) == 6
    
    def get_stock_data(self, symbol: str, start_date: str, end_date: Optional[str] = None, 
                      use_cache: bool = True) -> Optional[pd.DataFrame]:
        """
        获取股票历史数据（带缓存）
        
        Args:
            symbol: 股票代码
            start_date: 开始日期 'YYYY-MM-DD'
            end_date: 结束日期 'YYYY-MM-DD'，默认为今天
            use_cache: 是否使用缓存
            
        Returns:
            股票历史数据DataFrame
        """
        if end_date is None:
            end_date = datetime.now().strftime('%Y-%m-%d')
        
        cache_file = self._get_cache_filename(symbol, 'stock', start_date, end_date)
        
        # 尝试从缓存加载
        if use_cache:
            cached_data = self._load_from_cache(cache_file)
            if cached_data is not None:
                return cached_data
        
        try:
            print(f"正在获取股票 {symbol} 的历史数据...")
            # 转换日期格式为akshare所需的格式 (YYYYMMDD)
            start_date_ak = start_date.replace('-', '')
            df = ak.stock_zh_a_hist(symbol=symbol, period="daily", start_date=start_date_ak)
            
            if df is None or df.empty:
                print(f"警告：未获取到股票 {symbol} 的数据")
                return None
            
            # 过滤日期范围
            df['日期'] = pd.to_datetime(df['日期'])
            df = df[df['日期'] >= start_date]
            if end_date:
                df = df[df['日期'] <= end_date]
            
            # 保存到缓存
            if use_cache:
                self._save_to_cache(df, cache_file)
            
            print(f"成功获取 {len(df)} 条股票数据")
            return df
            
        except Exception as e:
            print(f"获取股票 {symbol} 数据时发生错误: {str(e)}")
            return None
    
    def get_etf_data(self, symbol: str, start_date: str, end_date: Optional[str] = None,
                    use_cache: bool = True) -> Optional[pd.DataFrame]:
        """
        获取ETF历史数据（带缓存）
        
        Args:
            symbol: ETF代码
            start_date: 开始日期 'YYYY-MM-DD'
            end_date: 结束日期 'YYYY-MM-DD'，默认为今天
            use_cache: 是否使用缓存
            
        Returns:
            ETF历史数据DataFrame
        """
        if end_date is None:
            end_date = datetime.now().strftime('%Y-%m-%d')
        
        cache_file = self._get_cache_filename(symbol, 'etf', start_date, end_date)
        
        # 尝试从缓存加载
        if use_cache:
            cached_data = self._load_from_cache(cache_file)
            if cached_data is not None:
                return cached_data
        
        try:
            print(f"正在获取ETF {symbol} 的历史数据...")
            # 转换日期格式为akshare所需的格式 (YYYYMMDD)
            start_date_ak = start_date.replace('-', '')
            end_date_ak = end_date.replace('-', '') if end_date else None
            df = ak.fund_etf_hist_em(symbol=symbol, start_date=start_date_ak, end_date=end_date_ak)
            
            if df is None or df.empty:
                print(f"警告：未获取到ETF {symbol} 的数据")
                return None
            
            # 过滤日期范围
            df['日期'] = pd.to_datetime(df['日期'])
            df = df[df['日期'] >= start_date]
            if end_date:
                df = df[df['日期'] <= end_date]
            
            # 保存到缓存
            if use_cache:
                self._save_to_cache(df, cache_file)
            
            print(f"成功获取 {len(df)} 条ETF数据")
            return df
            
        except Exception as e:
            print(f"获取ETF {symbol} 数据时发生错误: {str(e)}")
            return None
    
    def get_index_data(self, symbol: str, start_date: str, end_date: Optional[str] = None,
                      use_cache: bool = True) -> Optional[pd.DataFrame]:
        """
        获取指数历史数据（带缓存）
        
        Args:
            symbol: 指数代码
            start_date: 开始日期 'YYYY-MM-DD'
            end_date: 结束日期 'YYYY-MM-DD'，默认为今天
            use_cache: 是否使用缓存
            
        Returns:
            指数历史数据DataFrame
        """
        if end_date is None:
            end_date = datetime.now().strftime('%Y-%m-%d')
        
        cache_file = self._get_cache_filename(symbol, 'index', start_date, end_date)
        
        # 尝试从缓存加载
        if use_cache:
            cached_data = self._load_from_cache(cache_file)
            if cached_data is not None:
                return cached_data
        
        try:
            print(f"正在获取指数 {symbol} 的历史数据...")
            df = ak.stock_zh_index_daily(symbol=f"sh{symbol}")
            
            if df is None or df.empty:
                print(f"警告：未获取到指数 {symbol} 的数据")
                return None
            
            # 过滤日期范围
            df['date'] = pd.to_datetime(df['date'])
            df = df[(df['date'] >= start_date) & (df['date'] <= end_date)]
            
            # 重命名列名为中文
            df = df.rename(columns={
                'date': '日期',
                'open': '开盘',
                'high': '最高',
                'low': '最低',
                'close': '收盘',
                'volume': '成交量'
            })
            
            # 保存到缓存
            if use_cache:
                self._save_to_cache(df, cache_file)
            
            print(f"成功获取 {len(df)} 条指数数据")
            return df
            
        except Exception as e:
            print(f"获取指数 {symbol} 数据时发生错误: {str(e)}")
            return None
    
    def get_data(self, symbol: str, start_date: str, end_date: Optional[str] = None,
                use_cache: bool = True) -> Optional[pd.DataFrame]:
        """
        自动识别股票/ETF/指数并获取数据
        
        Args:
            symbol: 代码
            start_date: 开始日期 'YYYY-MM-DD'
            end_date: 结束日期 'YYYY-MM-DD'，默认为今天
            use_cache: 是否使用缓存
            
        Returns:
            历史数据DataFrame
        """
        if self._is_index(symbol):
            return self.get_index_data(symbol, start_date, end_date, use_cache)
        elif self._is_etf(symbol):
            return self.get_etf_data(symbol, start_date, end_date, use_cache)
        else:
            return self.get_stock_data(symbol, start_date, end_date, use_cache)
    
    def batch_get_data(self, symbols: List[str], start_date: str, end_date: Optional[str] = None) -> dict:
        """
        批量获取数据
        
        Args:
            symbols: 股票代码列表
            start_date: 开始日期 'YYYY-MM-DD'
            end_date: 结束日期 'YYYY-MM-DD'，默认为今天
            
        Returns:
            字典，键为股票代码，值为DataFrame
        """
        result = {}
        for symbol in symbols:
            print(f"\n正在处理 {symbol}...")
            data = self.get_data(symbol, start_date, end_date)
            if data is not None:
                result[symbol] = data
            else:
                print(f"跳过 {symbol}，数据获取失败")
        return result
    
    def update_cache(self, symbol: str, data_type: str = 'auto') -> None:
        """
        更新缓存数据
        
        Args:
            symbol: 股票代码
            data_type: 数据类型 ('auto', 'stock', 'etf', 'index')
        """
        end_date = datetime.now().strftime('%Y-%m-%d')
        start_date = (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d')
        
        if data_type == 'auto':
            self.get_data(symbol, start_date, end_date, use_cache=False)
        elif data_type == 'stock':
            self.get_stock_data(symbol, start_date, end_date, use_cache=False)
        elif data_type == 'etf':
            self.get_etf_data(symbol, start_date, end_date, use_cache=False)
        elif data_type == 'index':
            self.get_index_data(symbol, start_date, end_date, use_cache=False)
    
    def clear_cache(self, symbol: Optional[str] = None) -> None:
        """
        清理缓存
        
        Args:
            symbol: 指定股票代码，None表示清理所有缓存
        """
        if symbol is None:
            # 清理所有缓存
            for cache_file in self.cache_dir.glob("*.xlsx"):
                cache_file.unlink()
            print("已清理所有缓存文件")
        else:
            # 清理指定股票的缓存
            for cache_file in self.cache_dir.glob(f"{symbol}_*.xlsx"):
                cache_file.unlink()
            print(f"已清理股票 {symbol} 的缓存文件") 