# -*- coding: utf-8 -*-
"""
舆情模块
"""
from adata.sentiment.stock_lifting import stock_lifting_last_month
from adata.sentiment.securities_margin import securities_margin
from adata.sentiment.north_flow import north_flow
from adata.sentiment.hot import hot_rank
from adata.sentiment.mine_clearance import mine_clearance

sentiment = {
    'stock_lifting_last_month': stock_lifting_last_month,
    'securities_margin': securities_margin,
    'north_flow': north_flow,
    'hot_rank': hot_rank,
    'mine_clearance': mine_clearance
}
