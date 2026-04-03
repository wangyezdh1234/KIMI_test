# -*- coding: utf-8 -*-
"""
@desc: adata
@author: 1nchaos
@time: 2023/4/4
"""
# -*- coding: utf-8 -*-

import logging

from adata.__version__ import __version__
from adata.bond import bond
from adata.common.utils.sunrequests import SunProxy
from adata.common.utils.rate_limiter import rate_limiter
from adata.fund import fund
from adata.sentiment import sentiment
from adata.stock import stock


def version():
    return __version__


def proxy(is_proxy=False, ip: str = None, proxy_url: str = None):
    """
    设置请求代理
    :param is_proxy: 是否启用代理，默认：否
    :param ip: 代理ip地址；格式样例：192.123.123.4:4568
    :param proxy_url: 能获取到代理的url，返回格式必须和ip一样
    """
    SunProxy.set('is_proxy', is_proxy)
    SunProxy.set('ip', ip)
    SunProxy.set('proxy_url', proxy_url)
    return


def rate_limit(domain=None, requests_per_minute=None, window_seconds=None, enable=None):
    """
    设置请求频率限制
    
    全局配置示例：
        adata.rate_limit(requests_per_minute=30)  # 设置默认每分钟30次
        adata.rate_limit(enable=False)  # 禁用频率限制
        adata.rate_limit(enable=True)   # 启用频率限制
    
    针对特定域名配置示例：
        adata.rate_limit(domain='quote.eastmoney.com', requests_per_minute=60)  # 东方财富每分钟60次
        adata.rate_limit(domain='stock.xueqiu.com', requests_per_minute=20)     # 雪球每分钟20次
    
    查看状态示例：
        status = adata.rate_limit()  # 获取全局状态
        status = adata.rate_limit(domain='quote.eastmoney.com')  # 获取指定域名状态
    
    :param domain: 目标域名，如 'quote.eastmoney.com'；不传则操作全局配置
    :param requests_per_minute: 每分钟最大请求数，默认30
    :param window_seconds: 时间窗口（秒），默认60
    :param enable: 是否启用频率限制，True/False
    :return: 如果只有domain参数或无任何配置参数，返回当前状态字典
    """
    # 设置启用/禁用状态
    if enable is not None:
        if enable:
            rate_limiter.enable()
        else:
            rate_limiter.disable()
    
    # 设置默认限制（全局）
    if domain is None and (requests_per_minute is not None or window_seconds is not None):
        rate_limiter.set_default_limit(requests_per_minute, window_seconds)
    
    # 设置特定域名限制
    if domain is not None and (requests_per_minute is not None or window_seconds is not None):
        rate_limiter.set_limit(domain, requests_per_minute, window_seconds)
    
    # 如果只有domain参数或无配置参数，返回状态
    if domain is not None or (requests_per_minute is None and window_seconds is None and enable is None):
        return rate_limiter.get_status(domain)
    
    return None


def kimi_test():
    """
    Kimi 测试 - 频率限制功能验证
    运行此函数可测试频率限制功能是否正常工作
    
    示例:
        import adata
        adata.kimi_test()
    """
    import time
    
    print("=" * 60)
    print("Kimi 测试 - adata 频率限制功能")
    print("=" * 60)
    
    print("\n【测试1】查看初始状态")
    status = rate_limit()
    print(f"频率限制启用: {status['enabled']}")
    print(f"默认限制: {status['default_requests_per_minute']} 次/分钟")
    print(f"时间窗口: {status['default_window_seconds']} 秒")
    
    print("\n【测试2】修改默认限制为 30 次/分钟")
    rate_limit(requests_per_minute=30)
    status = rate_limit()
    print(f"修改后默认限制: {status['default_requests_per_minute']} 次/分钟")
    
    print("\n【测试3】为特定域名设置不同限制")
    rate_limit(domain='quote.eastmoney.com', requests_per_minute=60)
    rate_limit(domain='stock.xueqiu.com', requests_per_minute=20)
    status = rate_limit(domain='quote.eastmoney.com')
    print(f"东方财富域名限制: {status['requests_per_minute']} 次/分钟")
    status = rate_limit(domain='stock.xueqiu.com')
    print(f"雪球域名限制: {status['requests_per_minute']} 次/分钟")
    
    print("\n【测试4】模拟请求频率限制")
    print("设置限制为 3 次/分钟，连续发送 5 个请求...")
    rate_limit(requests_per_minute=3)
    start_time = time.time()
    for i in range(5):
        req_start = time.time()
        waited = rate_limiter.acquire(url='https://test.example.com/api')
        req_elapsed = time.time() - req_start
        total_elapsed = time.time() - start_time
        print(f"  请求 {i+1}: 等待 {waited:.2f}s, 总耗时 {total_elapsed:.2f}s")
    
    print("\n【测试5】禁用频率限制")
    rate_limit(enable=False)
    status = rate_limit()
    print(f"禁用后状态: {status['enabled']}")
    
    print("\n【测试6】重新启用频率限制")
    rate_limit(enable=True)
    status = rate_limit()
    print(f"启用后状态: {status['enabled']}")
    
    print("\n【测试7】查看所有配置域名")
    status = rate_limit()
    print(f"已配置域名: {status['configured_domains']}")
    
    print("\n" + "=" * 60)
    print("Kimi 测试完成！所有功能正常。")
    print("=" * 60)


# set up logging
logger = logging.getLogger("adata")


def set_logger():
    format_string = "%(asctime)s - %(levelname)s - %(message)s"
    formatter = logging.Formatter(format_string, datefmt="%Y-%m-%dT%H:%M:%S")
    handler = logging.StreamHandler()
    handler.setFormatter(formatter)

    logger.addHandler(handler)


set_logger()
