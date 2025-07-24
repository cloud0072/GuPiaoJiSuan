import json
import os
from datetime import datetime, timedelta

import pysnowball as ball
import pandas as pd
import numpy as np
import requests
from indexes import all_stocks, example_color, etfs

import matplotlib.dates as mpd
import matplotlib.pylab as mpl
import matplotlib.pyplot as plt

# 获取项目根目录路径
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data')
OUTPUT_DIR = os.path.join(BASE_DIR, 'output')

mpl.rcParams['font.sans-serif'] = ['FangSong']
mpl.rcParams['axes.unicode_minus'] = False
plt.switch_backend('TkAgg')

"""
雪球接口封装
https://github.com/uname-yang/pysnowball、

# 设置token Cookie中的xq_a_token
ball.set_token("xq_a_toke=638fe55fac624a9f4b79ab777fe1f244e9597baa;u=3376125439;")

# 实时行情
data = ball.quote_detail('SH600938')

# k线，历史x天
kline = ball.kline('SH600938', 300)
[
    "timestamp", 时间戳
    "open", 开盘
    "high", 最高
    "low", 最低
    "close", 收盘
    "chg", 涨跌额
    "percent", 涨跌幅
    "turnoverrate", 换手率
    "volume", 成交量
    "amount", 成交额
    "pe", 市盈率
    "pb", 市净率
    "ps", 市销率
    "pcf", 市现率
    "market_capital", 总市值
]

# 利润表 is_annals 只获取年报,默认为1 count 多少条
income = ball.income(symbol='SH600938', is_annals=1, count=10)
"""

ball.set_token("xq_a_token=9f8778eb9b5bc71d3b50c70b8182e61b758dc5e0;u=3376125439;")

example_symbols = [
    ('SH510050', '上证50ETF'),
    ('SH000300', '沪深300'),
    ('SH511010', '国债ETF'),
    ('SH512100', '中证1000ETF'),
    ('SH512890', '红利低波ETF',),
    ('SH513630', '港股红利指数ETF'),
    ('SH515080', '中证红利ETF',),
    ('SH515100', '红利低波100ETF'),
    ('SH563300', '中证2000ETF'),
    ('SH600938', '中国海油'),
    ('01810', '小米集团'),
]

message_found = """\n%s(%s) 昨日收盘%s，昨日涨幅%s，近一年涨幅%s，180日均线偏离值%s"""


def render_message(symbol, df):
    close_last_year = df['close'].iloc[0]
    close = df['close'].iloc[-2]
    avg = df['avg'].iloc[-2]
    percent = df['percent'].iloc[-2]
    plz = round((close - avg) / avg * 100, 2)
    change = round((close - close_last_year) / close_last_year * 100, 2)
    return message_found % (
        symbol[1], symbol[0], f"{close}", f"{percent}%", f"{change}%", f"{plz}%",)


def download_data(symbols, start_date):
    start = datetime.strptime(start_date, '%Y%m%d')
    interval = (datetime.now() - start).days
    dfs = []
    for symbol in symbols:
        try:
            kline = ball.kline(symbol, days=interval).get('data')
        except Exception as e:
            raw_data = e.args[0]
            msg = raw_data.decode('utf-8') if isinstance(raw_data, bytes) else str(raw_data)
            print(msg)
            return
        df = pd.DataFrame(kline.get('item'), columns=kline.get('column'))
        df['日期Date'] = [datetime.fromtimestamp(t / 1000).strftime('%Y%m%d') for t in df['timestamp']]
        df['收盘Close'] = df['close']
        df['开盘Open'] = df['open']
        df['最高High'] = df['high']
        df['最低Low'] = df['low']
        df['涨跌幅PRT'] = df['percent']
        df['指数代码Index Code'] = [symbol for i in df['close']]
        dfs.append(df)
        with pd.ExcelWriter(os.path.join(DATA_DIR, f'download_{symbol}.xlsx')) as writer:
            columns = ['日期Date', '指数代码Index Code', '收盘Close', '开盘Open', '最高High', '最低Low', '涨跌幅PRT']
            df.to_excel(writer, index=False, sheet_name='Data', columns=columns)
            print(f'download success {symbol}')
    return dfs

def get_index_data(symbols, start_date):
    start = datetime.strptime(start_date, '%Y%m%d')
    start_timestamp = start.timestamp() * 1000
    interval = (datetime.now() - start).days
    dfs = []
    for symbol in symbols:
        try:
            kline = ball.kline(symbol, days=interval).get('data')
            df = pd.DataFrame(kline.get('item'), columns=kline.get('column'))
            df['日期Date'] = [datetime.fromtimestamp(t / 1000).strftime('%Y%m%d') for t in df['timestamp']]
            df['收盘Close'] = df['close']
            df['开盘Open'] = df['open']
            df['最高High'] = df['high']
            df['最低Low'] = df['low']
            df['涨跌幅PRT'] = df['percent']
            df['指数代码Index Code'] = [symbol for i in df['close']]
            df = df[df['timestamp'] >= start_timestamp]
            # df.set_index('日期Date', inplace=True)
            dfs.append(df)
        except Exception as e:
            print(str(e))
    return dfs


def download_etfs():
    url = 'https://stock.xueqiu.com/v5/stock/screener/fund/list.json?page=1&size=1210&order=desc&order_by=percent&type=18&parent_type=1'
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Cookie': 'xq_a_token=9f8778eb9b5bc71d3b50c70b8182e61b758dc5e0;u=3376125439;'
    }
    response = requests.get(url, headers=headers)
    data = response.json()
    
    result = []
    # 提取基金列表数据
    if 'data' in data and 'list' in data['data']:
        fund_list = data['data']['list']
        for fund in fund_list:
            result.append({
                'symbol': fund['symbol'],
                'name': fund['name'],
            })
        # 转换为DataFrame
        df = pd.DataFrame(fund_list)
        
        # 保存为CSV文件
        csv_filename = os.path.join(DATA_DIR, f'etf_list_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv')
        df.to_csv(csv_filename, index=False, encoding='utf-8-sig')
        
        print(f'ETF数据已保存到: {csv_filename}')
        print(f'共获取 {len(fund_list)} 只ETF基金数据')
        
        return result
    else:
        print('获取ETF数据失败，响应格式不符合预期')
        print(f'响应数据: {data}')
        return None
    

def render(symbols, start_date, dfs, avg=180):
    start = datetime.strptime(start_date, '%Y%m%d')
    start_timestamp = start.timestamp() * 1000
    # 时间对齐
    dfs = [df[df['timestamp'] >= start_timestamp] for df in dfs]
    # 起点对齐
    start_value = dfs[0]['close'].iloc[0]
    ratios = [start_value / df['close'].iloc[0] for df in dfs]

    plt.figure(figsize=(5 * 4, 5))
    message = "今天是%s，昨日股市表现如下" % (datetime.now().strftime('%Y年%m月%d日'))
    for i, df in enumerate(dfs):
        date_axis = pd.to_datetime(df['date'], format='%Y-%m-%d')
        symbol = None
        for s in all_stocks:
            if s[0]['symbol'] == symbols[i]:
                symbol = s
                break
        label = symbol[1] if symbol else symbols[i]
        df['avg'] = df['close'].rolling(window=avg).mean()
        plt.plot_date(date_axis, [x * ratios[i] for x in df['close']], '-', color=example_color[i], label=label)
        plt.plot_date(date_axis, [x * ratios[i] for x in df['avg']], '--', color=example_color[i], label=f'{label}_avg')
        message = message + render_message(symbol, df)

    plt.xlabel('交易日')
    plt.ylabel('收盘价')
    plt.legend(loc='upper left')
    plt.grid(True)
    # plt.show()
    plt.savefig(os.path.join(OUTPUT_DIR, f'render_dataframe_{start_date}.png'), bbox_inches='tight')


# start_time = '20190101'
start_time = '20200101'
# start_time = '20220101'
# start_time = '20230101'
# start_time = '20240101'
# start_time = '20240901'
# end_time = '20220101'
end_time = None
# start_time = (datetime.now() - timedelta(days=366)).strftime('%Y%m%d')
symbol_list = [
    'SH510050',  # 上证50ETF
    'SH510300',  # 沪深300ETF
    'SH510500',  # 中证500ETF
    'SH512100',  # 中证1000ETF
    'SH563300',  # 中证2000ETF
    'SH588000',  # 科创50
    'SZ159915',  # 创业板ETF
    'SZ159593',  # 中证A50指数ETF
    'SZ159338',  # 中证A500ETF
    'SH512760',  # 芯片ETF
    'SH516160',  # 新能源ETF
    'SZ159928',  # 消费ETF
    'SH512800',  # 银行ETF
    'SH512890',  # 红利ETF
    'SH515080',  # 中证红利ETF
    'SH515100',  # 红利低波100ETF
    'SH563020',  # 红利低波动ETF
    'SZ159545',  # 恒生红利低波
    "SH513630",  # 港股红利指数ETF
    "SH511010",  # 国债ETF
]

# download_data(symbol_list, '20100101')

# download_data([symbol[0] for symbol in etfs], '20100101')

download_etfs()
