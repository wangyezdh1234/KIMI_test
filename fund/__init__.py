# -*- coding: utf-8 -*-
"""
基金模块
"""
from adata.fund.info.fund_info import all_etf_exchange_traded_info
from adata.fund.market.etf_market import etf_market

fund = {
    'all_etf_exchange_traded_info': all_etf_exchange_traded_info,
    'etf_market': etf_market
}
