# 股票分析工具配置文件

# 数据源配置
DATA_SOURCE = 'akshare'
CACHE_DIR = 'data/cache'
CACHE_EXPIRY = 24 * 60 * 60  # 24小时（秒）

# 交易配置
DEFAULT_COMMISSION = 0.00008  # 万分之0.8

# 分析配置
RISK_FREE_RATE = 0.018       # 无风险利率（年化）
BENCHMARK_INDEX = '000300'   # 基准指数（沪深300）

# 日志配置
LOG_LEVEL = 'INFO'
LOG_FILE = 'logs/stock_analysis.log'
TRADING_LOG_DIR = 'logs/trading'

# 数据格式配置
DATE_FORMAT = '%Y-%m-%d'
STOCK_CODE_LENGTH = 6

# 图表配置
CHART_STYLE = 'seaborn'
CHART_DPI = 300
CHART_FIGSIZE = (12, 8)

# 缓存配置
CACHE_ENABLED = True
CACHE_FORMAT = 'xlsx'  # 或 'csv', 'parquet'
MAX_CACHE_SIZE = 1000  # MB

# 数据列名映射（中文到英文）
COLUMN_MAPPING = {
    '日期': 'date',
    '开盘': 'open',
    '收盘': 'close',
    '最高': 'high',
    '最低': 'low',
    '涨跌幅': 'pct_change',
    '涨跌额': 'change'
}

# 常用股票代码
COMMON_STOCKS = {
    '平安银行': '000001',
    '万科A': '000002',
    '中国平安': '601318',
    '贵州茅台': '600519',
    '五粮液': '000858',
}

# 常用ETF代码
COMMON_ETFS = {
    '沪深300ETF': '510300',
    '上证50ETF': '510050',
    '中证500ETF': '510500',
    '创业板ETF': '159915',
    '科创50ETF': '588000',
    '红利ETF': '510880',
}

# 常用指数代码
COMMON_INDICES = {
    '上证指数': '000001',
    '深证成指': '399001',
    '创业板指': '399006',
    '科创50': '000688',
    '沪深300': '000300',
    '中证500': '000905',
}

# 数据库配置（如果使用）
DATABASE_CONFIG = {
    'host': 'localhost',
    'port': 5432,
    'database': 'stock_analysis',
    'user': 'postgres',
    'password': 'password'
}

# 邮件通知配置（如果需要）
EMAIL_CONFIG = {
    'smtp_server': 'smtp.163.com',
    'smtp_port': 587,
    'username': '',
    'password': '',
    'from_email': '',
    'to_email': []
}

# 定时任务配置
SCHEDULER_CONFIG = {
    'timezone': 'Asia/Shanghai',
    'trading_hours': {
        'morning': ('09:30', '11:30'),
        'afternoon': ('13:00', '15:00')
    },
    'update_frequency': 'daily'  # daily, hourly, real-time
} 