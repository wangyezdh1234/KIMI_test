# -*- coding: utf-8 -*-
"""
股票模块
"""
from adata.stock.info.stock_code import all_code
from adata.stock.info.stock_info import stock_info
from adata.stock.market.stock_market.stock_market import get_market

stock = {
    'all_code': all_code,
    'stock_info': stock_info,
    'get_market': get_market
}
