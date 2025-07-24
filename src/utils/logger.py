"""
日志工具模块
"""

import logging
import os
from datetime import datetime
from typing import Optional


def setup_logger(name: str = 'stock_analysis', level: str = 'INFO', 
                log_file: Optional[str] = None, console_output: bool = True) -> logging.Logger:
    """
    设置日志记录器
    
    Args:
        name: 日志记录器名称
        level: 日志级别 ('DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL')
        log_file: 日志文件路径，None表示不写入文件
        console_output: 是否输出到控制台
        
    Returns:
        配置好的日志记录器
    """
    # 创建日志记录器
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper()))
    
    # 清除现有的处理器
    logger.handlers.clear()
    
    # 创建格式化器
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # 控制台输出
    if console_output:
        console_handler = logging.StreamHandler()
        console_handler.setLevel(getattr(logging, level.upper()))
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
    
    # 文件输出
    if log_file:
        # 确保日志目录存在
        log_dir = os.path.dirname(log_file)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(getattr(logging, level.upper()))
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger


def get_default_logger() -> logging.Logger:
    """
    获取默认的日志记录器
    
    Returns:
        默认配置的日志记录器
    """
    log_file = f'logs/stock_analysis_{datetime.now().strftime("%Y%m%d")}.log'
    return setup_logger('stock_analysis', 'INFO', log_file, True)


def log_function_call(func_name: str, args: dict, logger: Optional[logging.Logger] = None):
    """
    记录函数调用
    
    Args:
        func_name: 函数名称
        args: 函数参数
        logger: 日志记录器，None表示使用默认记录器
    """
    if logger is None:
        logger = get_default_logger()
    
    args_str = ', '.join([f'{k}={v}' for k, v in args.items()])
    logger.info(f'调用函数: {func_name}({args_str})')


def log_error(error_msg: str, exception: Optional[Exception] = None, 
              logger: Optional[logging.Logger] = None):
    """
    记录错误信息
    
    Args:
        error_msg: 错误消息
        exception: 异常对象
        logger: 日志记录器，None表示使用默认记录器
    """
    if logger is None:
        logger = get_default_logger()
    
    if exception:
        logger.error(f'{error_msg}: {str(exception)}', exc_info=True)
    else:
        logger.error(error_msg)


def log_performance(func_name: str, execution_time: float, 
                   logger: Optional[logging.Logger] = None):
    """
    记录性能信息
    
    Args:
        func_name: 函数名称
        execution_time: 执行时间（秒）
        logger: 日志记录器，None表示使用默认记录器
    """
    if logger is None:
        logger = get_default_logger()
    
    logger.info(f'函数 {func_name} 执行时间: {execution_time:.4f}秒') 