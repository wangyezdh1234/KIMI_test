# -*- coding: utf-8 -*-
"""
@desc: 请求频率限制器
@author: 1nchaos
@time: 2024
@log: 基于域名的请求频率限制，默认每分钟30次
"""

import threading
import time
from collections import defaultdict, deque
from urllib.parse import urlparse


class RateLimiter(object):
    """
    基于域名的请求频率限制器（单例模式）
    默认每分钟每个域名限制30次请求
    """
    _instance = None
    _instance_lock = threading.Lock()
    _initialized = False
    
    # 默认配置
    DEFAULT_REQUESTS_PER_MINUTE = 30
    DEFAULT_WINDOW_SECONDS = 60
    
    def __init__(self):
        # 只在第一次创建实例时初始化
        if RateLimiter._initialized:
            return
        
        # 每个域名的请求时间队列 {domain: deque([timestamp1, timestamp2, ...])}
        self._domain_requests = defaultdict(deque)
        # 每个域名的自定义限制配置 {domain: {'requests_per_minute': int, 'window_seconds': int}}
        self._domain_limits = {}
        # 锁，保证线程安全
        self._lock = threading.Lock()
        # 是否启用频率限制
        self._enabled = True
        
        RateLimiter._initialized = True
    
    def __new__(cls, *args, **kwargs):
        if RateLimiter._instance is None:
            with RateLimiter._instance_lock:
                if RateLimiter._instance is None:
                    RateLimiter._instance = object.__new__(cls)
        return RateLimiter._instance
    
    def _get_domain(self, url):
        """从URL中提取域名"""
        if not url:
            return 'unknown'
        try:
            parsed = urlparse(url)
            return parsed.netloc.lower() or 'unknown'
        except Exception:
            return 'unknown'
    
    def _get_limit_config(self, domain):
        """获取域名的限制配置"""
        config = self._domain_limits.get(domain, {})
        return {
            'requests_per_minute': config.get('requests_per_minute', self.DEFAULT_REQUESTS_PER_MINUTE),
            'window_seconds': config.get('window_seconds', self.DEFAULT_WINDOW_SECONDS)
        }
    
    def acquire(self, url=None, domain=None):
        """
        获取请求许可，如果超过频率限制则等待
        
        :param url: 请求URL（自动提取域名）
        :param domain: 直接指定域名（优先级高于url）
        :return: 实际等待时间（秒）
        """
        if not self._enabled:
            return 0
        
        target_domain = domain or self._get_domain(url)
        
        with self._lock:
            config = self._get_limit_config(target_domain)
            max_requests = config['requests_per_minute']
            window = config['window_seconds']
            
            now = time.time()
            request_queue = self._domain_requests[target_domain]
            
            # 清理窗口期外的请求记录
            while request_queue and request_queue[0] < now - window:
                request_queue.popleft()
            
            # 如果当前请求数未达到限制，直接放行
            if len(request_queue) < max_requests:
                request_queue.append(now)
                return 0
            
            # 需要等待的时间
            wait_time = request_queue[0] + window - now
            if wait_time > 0:
                # 释放锁后再等待，避免阻塞其他域名
                pass
        
        # 在锁外等待
        if wait_time > 0:
            time.sleep(wait_time)
            # 递归调用，重新检查
            return wait_time + self.acquire(url=url, domain=domain)
        
        return 0
    
    def set_limit(self, domain, requests_per_minute=None, window_seconds=None):
        """
        设置指定域名的频率限制
        
        :param domain: 域名，如 'quote.eastmoney.com'
        :param requests_per_minute: 每分钟最大请求数，默认30
        :param window_seconds: 时间窗口（秒），默认60
        """
        with self._lock:
            if domain not in self._domain_limits:
                self._domain_limits[domain] = {}
            
            if requests_per_minute is not None:
                self._domain_limits[domain]['requests_per_minute'] = max(1, int(requests_per_minute))
            if window_seconds is not None:
                self._domain_limits[domain]['window_seconds'] = max(1, int(window_seconds))
    
    def set_default_limit(self, requests_per_minute=None, window_seconds=None):
        """
        设置默认的频率限制（影响所有未单独配置的域名）
        
        :param requests_per_minute: 每分钟最大请求数
        :param window_seconds: 时间窗口（秒）
        """
        if requests_per_minute is not None:
            self.DEFAULT_REQUESTS_PER_MINUTE = max(1, int(requests_per_minute))
        if window_seconds is not None:
            self.DEFAULT_WINDOW_SECONDS = max(1, int(window_seconds))
    
    def enable(self):
        """启用频率限制"""
        self._enabled = True
    
    def disable(self):
        """禁用频率限制"""
        self._enabled = False
    
    def is_enabled(self):
        """检查是否启用了频率限制"""
        return self._enabled
    
    def get_status(self, domain=None):
        """
        获取频率限制状态
        
        :param domain: 指定域名，不传则返回全局状态
        :return: 状态字典
        """
        with self._lock:
            if domain:
                config = self._get_limit_config(domain)
                request_queue = self._domain_requests.get(domain, deque())
                now = time.time()
                # 清理过期记录
                valid_requests = [t for t in request_queue if t >= now - config['window_seconds']]
                return {
                    'domain': domain,
                    'enabled': self._enabled,
                    'requests_per_minute': config['requests_per_minute'],
                    'window_seconds': config['window_seconds'],
                    'current_requests': len(valid_requests),
                    'remaining': max(0, config['requests_per_minute'] - len(valid_requests))
                }
            else:
                return {
                    'enabled': self._enabled,
                    'default_requests_per_minute': self.DEFAULT_REQUESTS_PER_MINUTE,
                    'default_window_seconds': self.DEFAULT_WINDOW_SECONDS,
                    'configured_domains': list(self._domain_limits.keys()),
                    'tracked_domains': list(self._domain_requests.keys())
                }
    
    def reset(self, domain=None):
        """
        重置频率限制记录
        
        :param domain: 指定域名，不传则重置所有
        """
        with self._lock:
            if domain:
                if domain in self._domain_requests:
                    self._domain_requests[domain].clear()
            else:
                self._domain_requests.clear()


# 全局单例实例
rate_limiter = RateLimiter()
