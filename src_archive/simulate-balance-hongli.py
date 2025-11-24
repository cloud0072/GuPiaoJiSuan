from datetime import datetime, timedelta
import numpy as np
import pandas as pd

import matplotlib.pylab as mpl
import matplotlib.pyplot as plt

import sys
sys.path.append('src')
from core.data_manager import DataManager

"""
两个ETF之间来回切换的策略。
判断两个ETF收盘涨幅情况，如果一方上涨另一方下跌，则卖出上涨的一方买入下跌的一方。
"""


mpl.rcParams['font.sans-serif'] = ['FangSong']
mpl.rcParams['axes.unicode_minus'] = False

plt.switch_backend('TkAgg')

year_days = 244


def computed_int_count(total, price):
    count = total / price
    return int(count / 100) * 100


def computed_grow(start, end):
    return round((end - start) / start * 100, 2)


def computed_ratio(start, end):
    return round(start / end * 100, 2)



def read_akshare(codes):
    """读取ETF数据"""
    start = init_config.get('start')
    end = init_config.get('end')
    start_date = f"{start[:4]}-{start[4:6]}-{start[6:8]}"
    end_date = f"{end[:4]}-{end[4:6]}-{end[6:8]}" if end else None
    result = []
    data_manager = DataManager()
    for code in codes.split(','):
        # 获取ETF数据
        df = data_manager.get_etf_data(code, start_date, end_date)
        df.index = range(1, len(df['日期']) + 1)
        result.append(df)
    return result


def simulate_image():
    """运行策略并生成图表"""
    symbol1 = init_config.get('symbol1')
    symbol2 = init_config.get('symbol2')
    [df1, df2] = read_akshare(f"{symbol1},{symbol2}")
    df1 = df1[df1['日期'].isin(df2['日期'])]
    df2 = df2[df2['日期'].isin(df1['日期'])]
    account = Account(init_config, df1, df2)
    account.enable_log = True
    account.computed()
    account.render()
    start_date = init_config.get('start')
    end_date = init_config.get('end')
    initial_money = init_config.get('init_money')
    annual_grow = account.annual_grow()
    total_grow = computed_grow(account.z3[0], account.z3[-1])
    
    print("\n" + "="*60)
    print("🎯 ETF轮动策略回测结果")
    print("="*60)
    print(f"📈 交易标的: {symbol1} ⇄ {symbol2}")
    print(f"⏰ 交易周期: {start_date} ~ {end_date}")
    print(f"💰 初始资金: {initial_money:,.0f}元")
    print(f"💎 最终资产: {account.total_amount():,.2f}元")
    print(f"📊 总收益率: {total_grow:+.2f}%")
    print(f"📈 年化收益率: {annual_grow:+.2f}%")
    print(f"🔄 交易次数: {account.trade_count}次")
    print(f"📸 图表已保存: output/etf_switch_{symbol1}_{symbol2}_{start_date}.png")
    print("="*60)


class Account:

    def __init__(self, config, df1, df2):
        self.enable_log = False
        self.df1 = df1
        self.df2 = df2

        price1 = self.df1['收盘'].iloc[0]
        price2 = self.df2['收盘'].iloc[0]
        init_money = config.get('init_money')
        self.start = config.get('start')
        self.symbol1 = config.get('symbol1')
        self.symbol2 = config.get('symbol2')

        # 初始各50%仓位
        self.inventory1 = computed_int_count(init_money * 0.5, price1)  # 初始持仓数量
        self.money = init_money - self.inventory1 * price1  # 初始账户余额

        self.inventory2 = computed_int_count(self.money, price2)  # 初始持仓数量
        self.money = self.money - self.inventory2 * price2  # 初始账户余额

        self.index = 0  # 序号
        self.trade_count = 0  # 交易次数

        self.z1 = []  # 历史持仓比例
        self.z2 = []  # 历史总余额
        self.z3 = []  # 历史总资产

    def total_amount(self):
        """总市值"""
        price1 = self.df1['收盘'].iloc[self.index]
        price2 = self.df2['收盘'].iloc[self.index]
        return self.money + self.inventory1 * price1 + self.inventory2 * price2

    def annual_grow(self):
        """年化收益率"""
        years = (self.df1['日期'].iloc[-1] - self.df1['日期'].iloc[0]).days / 365.25
        return round(((self.z3[-1] / self.z3[0]) ** (1 / years) - 1) * 100, 2)

    def computed(self):
        """执行策略计算"""
        date_index = self.df1['日期']
        for d in date_index:
            self.etf_switch_strategy()
            self.index = self.index + 1
        self.index = self.index - 1

    def render(self):
        """生成图表"""
        symbol1 = init_config.get('symbol1')
        symbol2 = init_config.get('symbol2')
        df1 = self.df1
        df2 = self.df2
        date_index = df1['日期']
        symbol2_ratio = df1['收盘'].iloc[0] / df2['收盘'].iloc[0]
        amount_ratio = df1['收盘'].iloc[0] / self.z3[0]

        fig, ax1 = plt.subplots(figsize=(16, 8))
        ax1.plot_date(date_index, df1['收盘'], '-', label=f'{symbol1} 收盘价', color="red")
        ax1.plot_date(date_index, [x * symbol2_ratio for x in df2['收盘']], '-', label=f'{symbol2} 收盘价', color="orange")
        ax1.plot_date(date_index, [x * amount_ratio for x in self.z3], '-', label="总资产", color="darkred", linewidth=2)

        ax2 = ax1.twinx()
        ax2.plot_date(date_index, self.z1, '--', label=f"{symbol1} 持仓比例", color="darkblue")
        ax2.plot_date(date_index, [50 for x in date_index], '--', label="50%基准线", color="skyblue")

        ax1.set_title(f'ETF切换策略 - {symbol1} vs {symbol2}', fontsize=16, fontweight='bold')
        ax1.set_xlabel('日期', fontsize=12)
        ax1.set_ylabel('价格', fontsize=12)
        ax2.set_ylabel('持仓比例 (%)', fontsize=12)
        
        ax1.legend(loc='upper left')
        ax2.legend(loc='upper right')
        ax1.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(f'output/etf_switch_{symbol1}_{symbol2}_{self.start}.png', bbox_inches='tight', dpi=300)
        plt.close()


    def etf_switch_strategy(self):
        """
        正确的交易策略：
        - 卖出上涨的ETF，买入下跌的ETF
        - 每次交易包含卖出和买入两个操作
        - 计算价格以收盘价为准
        """
        date = self.df1['日期'].iloc[self.index]
        price1 = self.df1['收盘'].iloc[self.index]
        price2 = self.df2['收盘'].iloc[self.index]
        total_money = self.total_amount()

        # 第一天，按50%比例分配仓位
        if self.index == 0:
            ratio1 = computed_ratio(self.inventory1 * price1, total_money)
            self.z1.append(ratio1)
            self.z2.append(self.money)
            self.z3.append(total_money)
            
            # 记录初始持仓市值
            if self.enable_log:
                etf1_value = self.inventory1 * price1
                etf2_value = self.inventory2 * price2
                print(f"📊 初始持仓 ({date.strftime('%Y-%m-%d')})")
                print(f"   ETF1 ({self.symbol1}): {self.inventory1:,}股 × {price1:.3f}元 = {etf1_value:,.2f}元")
                print(f"   ETF2 ({self.symbol2}): {self.inventory2:,}股 × {price2:.3f}元 = {etf2_value:,.2f}元")
                print(f"   现金余额: {self.money:,.2f}元")
                print(f"   总资产: {etf1_value + etf2_value + self.money:,.2f}元")
                print("-" * 60)
            return

        # 计算前一天的价格
        prev_price1 = self.df1['收盘'].iloc[self.index - 1]
        prev_price2 = self.df2['收盘'].iloc[self.index - 1]
        
        # 计算涨跌幅
        change1 = (price1 - prev_price1) / prev_price1
        change2 = (price2 - prev_price2) / prev_price2
        
        # 记录交易前的持仓
        old_inventory1 = self.inventory1
        old_inventory2 = self.inventory2
        
        delta_count1 = 0
        delta_count2 = 0
        
        # 判断是否需要进行轮动交易
        should_trade = False
        trade_description = ""
        
        if change1 > 0 and change2 < 0:
            # ETF1上涨，ETF2下跌：卖出ETF1，买入ETF2
            should_trade = True
            trade_description = "上涨卖出下跌买入(ETF1→ETF2)"
        elif change1 < 0 and change2 > 0:
            # ETF1下跌，ETF2上涨：卖出ETF2，买入ETF1
            should_trade = True
            trade_description = "上涨卖出下跌买入(ETF2→ETF1)"
        
        # if should_trade:
        if False:
            self.trade_count += 1
            sell_ratio = 1
            if change1 > 0 and change2 < 0:
                # 卖出ETF1，买入ETF2
                if self.inventory1 > 0:
                    # 卖出一定比例的ETF1
                    sell_count1 = int(self.inventory1 * sell_ratio / 100) * 100
                    if sell_count1 > 0:
                        sell_amount = sell_count1 * price1
                        self.money += sell_amount
                        self.inventory1 -= sell_count1
                        delta_count1 -= sell_count1
                        
                        # 用卖出的资金买入ETF2
                        buy_count2 = computed_int_count(sell_amount, price2)
                        if buy_count2 > 0:
                            self.money -= buy_count2 * price2
                            self.inventory2 += buy_count2
                            delta_count2 += buy_count2
            
            elif change1 < 0 and change2 > 0:
                # 卖出ETF2，买入ETF1
                if self.inventory2 > 0:
                    # 卖出一定比例的ETF2
                    sell_count2 = int(self.inventory2 * sell_ratio / 100) * 100
                    if sell_count2 > 0:
                        sell_amount = sell_count2 * price2
                        self.money += sell_amount
                        self.inventory2 -= sell_count2
                        delta_count2 -= sell_count2
                        
                        # 用卖出的资金买入ETF1
                        buy_count1 = computed_int_count(sell_amount, price1)
                        if buy_count1 > 0:
                            self.money -= buy_count1 * price1
                            self.inventory1 += buy_count1
                            delta_count1 += buy_count1

        # 记录交易日志
        if self.enable_log and (delta_count1 != 0 or delta_count2 != 0):
            # 计算交易后的持仓市值
            etf1_value = self.inventory1 * price1
            etf2_value = self.inventory2 * price2
            total_value = etf1_value + etf2_value + self.money
            
            print(f"🔄 交易执行 ({date.strftime('%Y-%m-%d')})")
            print(f"   策略触发: {trade_description}")
            print(f"   ETF1涨跌幅: {change1*100:+.2f}%  ETF2涨跌幅: {change2*100:+.2f}%")
            print(f"   当日价格: ETF1 {price1:.3f}元  ETF2 {price2:.3f}元")
            
            if delta_count1 != 0:
                action1 = "买入" if delta_count1 > 0 else "卖出"
                print(f"   ETF1操作: {action1} {abs(delta_count1):,}股 ({old_inventory1:,}→{self.inventory1:,})")
            
            if delta_count2 != 0:
                action2 = "买入" if delta_count2 > 0 else "卖出"
                print(f"   ETF2操作: {action2} {abs(delta_count2):,}股 ({old_inventory2:,}→{self.inventory2:,})")
            
            print(f"   交易后持仓: ETF1 {etf1_value:,.2f}元  ETF2 {etf2_value:,.2f}元")
            print(f"   现金余额: {self.money:,.2f}元  总资产: {total_value:,.2f}元")
            print("-" * 60)

        # 重新计算总资产
        total_money = self.total_amount()
        ratio1 = computed_ratio(self.inventory1 * price1, total_money)

        self.z1.append(ratio1)
        self.z2.append(self.money)
        self.z3.append(total_money)


init_config = {
    'init_money': 10000000,  # 1000万
    'start': '20240710',
    'end': '20250710',
    'symbol1': '159545',  # 第一个ETF
    'symbol2': '563020',  # 第二个ETF
}

if __name__ == '__main__':
    simulate_image()
