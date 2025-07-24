"""
业绩分析器 - 计算各种投资业绩指标
"""

import numpy as np
import pandas as pd
from typing import Optional, Dict, List, Tuple
from datetime import datetime


class PerformanceAnalyzer:
    """业绩分析工具"""
    
    def __init__(self, risk_free_rate: float = 0.03):
        """
        初始化业绩分析器
        
        Args:
            risk_free_rate: 无风险利率（年化）
        """
        self.risk_free_rate = risk_free_rate
    
    def calculate_returns(self, data: pd.DataFrame, price_column: str = '收盘') -> pd.Series:
        """
        计算收益率
        
        Args:
            data: 价格数据DataFrame
            price_column: 价格列名
            
        Returns:
            收益率Series
        """
        prices = data[price_column].copy()
        returns = prices.pct_change().dropna()
        return returns
    
    def calculate_cumulative_returns(self, returns: pd.Series) -> pd.Series:
        """
        计算累计收益率
        
        Args:
            returns: 日收益率Series
            
        Returns:
            累计收益率Series
        """
        return (1 + returns).cumprod() - 1
    
    def calculate_volatility(self, returns: pd.Series, annualize: bool = True) -> float:
        """
        计算波动率
        
        Args:
            returns: 收益率Series
            annualize: 是否年化
            
        Returns:
            波动率
        """
        vol = returns.std()
        if annualize:
            vol *= np.sqrt(252)  # 假设一年252个交易日
        return vol
    
    def calculate_sharpe_ratio(self, returns: pd.Series, risk_free_rate: Optional[float] = None) -> float:
        """
        计算夏普比率
        
        Args:
            returns: 收益率Series
            risk_free_rate: 无风险利率（年化），None则使用默认值
            
        Returns:
            夏普比率
        """
        if risk_free_rate is None:
            risk_free_rate = self.risk_free_rate
        
        # 将年化无风险利率转换为日频率
        daily_rf = risk_free_rate / 252
        
        excess_returns = returns - daily_rf
        if excess_returns.std() == 0:
            return 0
        
        sharpe = excess_returns.mean() / excess_returns.std() * np.sqrt(252)
        return sharpe
    
    def calculate_max_drawdown(self, returns: pd.Series) -> Dict[str, float]:
        """
        计算最大回撤
        
        Args:
            returns: 收益率Series
            
        Returns:
            包含最大回撤信息的字典
        """
        cumulative = self.calculate_cumulative_returns(returns)
        rolling_max = cumulative.expanding().max()
        drawdown = (cumulative - rolling_max) / (1 + rolling_max)
        
        max_dd = drawdown.min()
        max_dd_end = drawdown.idxmin()
        max_dd_start = cumulative[:max_dd_end].idxmax()
        
        return {
            'max_drawdown': max_dd,
            'max_drawdown_start': max_dd_start,
            'max_drawdown_end': max_dd_end,
            'drawdown_duration': (max_dd_end - max_dd_start).days if hasattr(max_dd_end, 'days') else None
        }
    
    def calculate_var(self, returns: pd.Series, confidence_level: float = 0.05) -> float:
        """
        计算风险价值 (VaR)
        
        Args:
            returns: 收益率Series
            confidence_level: 置信水平
            
        Returns:
            VaR值
        """
        return np.percentile(returns, confidence_level * 100)
    
    def calculate_cvar(self, returns: pd.Series, confidence_level: float = 0.05) -> float:
        """
        计算条件风险价值 (CVaR)
        
        Args:
            returns: 收益率Series
            confidence_level: 置信水平
            
        Returns:
            CVaR值
        """
        var = self.calculate_var(returns, confidence_level)
        return returns[returns <= var].mean()
    
    def calculate_calmar_ratio(self, returns: pd.Series) -> float:
        """
        计算卡尔马比率
        
        Args:
            returns: 收益率Series
            
        Returns:
            卡尔马比率
        """
        annual_return = (1 + returns.mean()) ** 252 - 1
        max_dd_info = self.calculate_max_drawdown(returns)
        max_dd = abs(max_dd_info['max_drawdown'])
        
        if max_dd == 0:
            return np.inf
        
        return annual_return / max_dd
    
    def calculate_sortino_ratio(self, returns: pd.Series, risk_free_rate: Optional[float] = None) -> float:
        """
        计算索提诺比率
        
        Args:
            returns: 收益率Series
            risk_free_rate: 无风险利率（年化），None则使用默认值
            
        Returns:
            索提诺比率
        """
        if risk_free_rate is None:
            risk_free_rate = self.risk_free_rate
        
        daily_rf = risk_free_rate / 252
        excess_returns = returns - daily_rf
        
        # 只考虑负超额收益的标准差（下行风险）
        downside_returns = excess_returns[excess_returns < 0]
        if len(downside_returns) == 0:
            return np.inf
        
        downside_std = downside_returns.std()
        if downside_std == 0:
            return np.inf
        
        return excess_returns.mean() / downside_std * np.sqrt(252)
    
    def calculate_information_ratio(self, returns: pd.Series, benchmark_returns: pd.Series) -> float:
        """
        计算信息比率
        
        Args:
            returns: 投资组合收益率Series
            benchmark_returns: 基准收益率Series
            
        Returns:
            信息比率
        """
        active_returns = returns - benchmark_returns
        tracking_error = active_returns.std()
        
        if tracking_error == 0:
            return 0
        
        return active_returns.mean() / tracking_error * np.sqrt(252)
    
    def calculate_beta(self, returns: pd.Series, benchmark_returns: pd.Series) -> float:
        """
        计算贝塔系数
        
        Args:
            returns: 投资组合收益率Series
            benchmark_returns: 基准收益率Series
            
        Returns:
            贝塔系数
        """
        aligned_data = pd.concat([returns, benchmark_returns], axis=1).dropna()
        if len(aligned_data) < 2:
            return 1.0
        
        portfolio_returns = aligned_data.iloc[:, 0]
        benchmark_returns = aligned_data.iloc[:, 1]
        
        covariance = np.cov(portfolio_returns, benchmark_returns)[0, 1]
        benchmark_variance = np.var(benchmark_returns)
        
        if benchmark_variance == 0:
            return 1.0
        
        return covariance / benchmark_variance
    
    def calculate_alpha(self, returns: pd.Series, benchmark_returns: pd.Series, 
                       risk_free_rate: Optional[float] = None) -> float:
        """
        计算阿尔法系数
        
        Args:
            returns: 投资组合收益率Series
            benchmark_returns: 基准收益率Series
            risk_free_rate: 无风险利率（年化），None则使用默认值
            
        Returns:
            阿尔法系数（年化）
        """
        if risk_free_rate is None:
            risk_free_rate = self.risk_free_rate
        
        daily_rf = risk_free_rate / 252
        
        beta = self.calculate_beta(returns, benchmark_returns)
        
        portfolio_annual_return = (1 + returns.mean()) ** 252 - 1
        benchmark_annual_return = (1 + benchmark_returns.mean()) ** 252 - 1
        
        expected_return = risk_free_rate + beta * (benchmark_annual_return - risk_free_rate)
        alpha = portfolio_annual_return - expected_return
        
        return alpha
    
    def benchmark_comparison(self, portfolio_returns: pd.Series, benchmark_returns: pd.Series) -> Dict:
        """
        基准对比分析
        
        Args:
            portfolio_returns: 投资组合收益率Series
            benchmark_returns: 基准收益率Series
            
        Returns:
            对比分析结果字典
        """
        # 对齐数据
        aligned_data = pd.concat([portfolio_returns, benchmark_returns], axis=1).dropna()
        if len(aligned_data) < 2:
            return {}
        
        portfolio_ret = aligned_data.iloc[:, 0]
        benchmark_ret = aligned_data.iloc[:, 1]
        
        results = {
            'portfolio_metrics': self.risk_metrics(portfolio_ret),
            'benchmark_metrics': self.risk_metrics(benchmark_ret),
            'beta': self.calculate_beta(portfolio_ret, benchmark_ret),
            'alpha': self.calculate_alpha(portfolio_ret, benchmark_ret),
            'information_ratio': self.calculate_information_ratio(portfolio_ret, benchmark_ret),
            'tracking_error': (portfolio_ret - benchmark_ret).std() * np.sqrt(252),
            'correlation': portfolio_ret.corr(benchmark_ret)
        }
        
        return results
    
    def risk_metrics(self, returns: pd.Series) -> Dict:
        """
        计算风险指标汇总
        
        Args:
            returns: 收益率Series
            
        Returns:
            风险指标字典
        """
        if len(returns) == 0:
            return {}
        
        annual_return = (1 + returns.mean()) ** 252 - 1
        volatility = self.calculate_volatility(returns)
        sharpe_ratio = self.calculate_sharpe_ratio(returns)
        max_dd_info = self.calculate_max_drawdown(returns)
        calmar_ratio = self.calculate_calmar_ratio(returns)
        sortino_ratio = self.calculate_sortino_ratio(returns)
        var_5 = self.calculate_var(returns, 0.05)
        cvar_5 = self.calculate_cvar(returns, 0.05)
        
        return {
            'annual_return': annual_return,
            'volatility': volatility,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_dd_info['max_drawdown'],
            'calmar_ratio': calmar_ratio,
            'sortino_ratio': sortino_ratio,
            'var_5%': var_5,
            'cvar_5%': cvar_5,
            'total_return': self.calculate_cumulative_returns(returns).iloc[-1] if len(returns) > 0 else 0,
            'win_rate': (returns > 0).sum() / len(returns) if len(returns) > 0 else 0,
            'avg_win': returns[returns > 0].mean() if (returns > 0).any() else 0,
            'avg_loss': returns[returns < 0].mean() if (returns < 0).any() else 0
        }
    
    def rolling_metrics(self, returns: pd.Series, window: int = 252) -> pd.DataFrame:
        """
        计算滚动风险指标
        
        Args:
            returns: 收益率Series
            window: 滚动窗口大小
            
        Returns:
            滚动指标DataFrame
        """
        rolling_sharpe = returns.rolling(window).apply(
            lambda x: self.calculate_sharpe_ratio(x), raw=False
        )
        
        rolling_vol = returns.rolling(window).std() * np.sqrt(252)
        
        rolling_return = returns.rolling(window).apply(
            lambda x: (1 + x.mean()) ** 252 - 1, raw=False
        )
        
        result = pd.DataFrame({
            'rolling_return': rolling_return,
            'rolling_volatility': rolling_vol,
            'rolling_sharpe': rolling_sharpe
        }, index=returns.index)
        
        return result.dropna() 