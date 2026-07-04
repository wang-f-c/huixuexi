"""
限流器模块 - 独立定义limiter实例，避免循环导入
"""
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
