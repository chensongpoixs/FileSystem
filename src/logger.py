"""
@author chensong
@date 2025-04-26
@brief 日志系统模块（Logging System Module）

提供完整的日志记录功能，支持日志级别、文件轮转、自动清理等功能。
默认保存7天的日志文件，自动清理过期日志。
"""

import logging
import logging.handlers
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path


class Logger:
    """
    @author chensong
    @date 2025-04-26
    @brief 日志系统类（Logger Class）
    
    提供完整的日志记录功能，包括：
    1. 多级别日志：DEBUG、INFO、WARNING、ERROR、CRITICAL
    2. 日志文件轮转：按天轮转，自动创建新文件
    3. 自动清理：删除超过保留天数的日志文件
    4. 双重输出：同时输出到控制台和文件
    5. 格式化输出：包含时间、级别、模块、行号等信息
    
    日志配置：
    - 日志目录：logs/
    - 日志文件格式：server_YYYY-MM-DD.log 或 client_YYYY-MM-DD.log
    - 默认保留天数：7天
    - 日志级别：INFO（可在初始化时配置）
    
    @note 使用Python标准库logging实现
    @note 支持线程安全的日志记录
    """
    
    def __init__(self, name: str = 'server', log_dir: str = 'logs', 
                 level: int = logging.INFO, backup_count: int = 7):
        """
        @author chensong
        @date 2025-04-26
        @brief 初始化日志系统（Initialize Logger）
        
        创建日志记录器，配置日志格式、文件处理器和控制台处理器。
        
        @param name str 日志记录器名称，用于区分服务器和客户端（默认 'server'）
        @param log_dir str 日志文件保存目录（默认 'logs'）
        @param level int 日志级别（默认 logging.INFO）
        @param backup_count int 日志文件保留天数（默认 7天）
        
        @note 日志文件命名格式：{name}_YYYY-MM-DD.log
        @note 会自动创建日志目录（如果不存在）
        @note 启动时会清理过期的日志文件
        
        使用示例：
        @code
        # 服务器日志
        logger = Logger('server', log_dir='logs', level=logging.INFO, backup_count=7)
        logger.info("服务器启动")
        
        # 客户端日志
        logger = Logger('client', log_dir='logs', level=logging.DEBUG, backup_count=7)
        logger.debug("调试信息")
        @endcode
        """
        self.name = name
        self.log_dir = log_dir
        self.level = level
        self.backup_count = backup_count
        
        # 创建日志目录
        os.makedirs(log_dir, exist_ok=True)
        
        # 创建日志记录器
        self.logger = logging.getLogger(name)
        self.logger.setLevel(level)
        
        # 避免重复添加处理器
        if self.logger.handlers:
            return
        
        # 日志格式
        formatter = logging.Formatter(
            '[%(asctime)s] [%(levelname)-8s] [%(name)s:%(lineno)d] %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # 文件处理器（按天轮转）
        log_file = os.path.join(log_dir, f'{name}_{datetime.now().strftime("%Y-%m-%d")}.log')
        file_handler = logging.handlers.TimedRotatingFileHandler(
            filename=log_file,
            when='midnight',  # 每天午夜轮转
            interval=1,       # 间隔1天
            backupCount=backup_count,  # 保留天数
            encoding='utf-8',
            delay=False
        )
        file_handler.setLevel(level)
        file_handler.setFormatter(formatter)
        file_handler.suffix = '%Y-%m-%d'  # 日志文件后缀格式
        self.logger.addHandler(file_handler)
        
        # 控制台处理器
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(level)
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)
        
        # 清理过期日志
        self._cleanup_old_logs()
    
    def _cleanup_old_logs(self):
        """
        @author chensong
        @date 2025-04-26
        @brief 清理过期日志文件（Cleanup Old Log Files）
        
        删除超过保留天数的日志文件。检查日志目录中所有匹配的日志文件，
        删除创建时间超过保留天数的文件。
        
        @note 该方法在日志系统初始化时自动调用
        @note 只删除匹配当前日志名称格式的文件
        """
        try:
            if not os.path.exists(self.log_dir):
                return
            
            cutoff_date = datetime.now() - timedelta(days=self.backup_count)
            cutoff_timestamp = cutoff_date.timestamp()
            
            # 遍历日志目录
            for filename in os.listdir(self.log_dir):
                if filename.startswith(f'{self.name}_') and filename.endswith('.log'):
                    filepath = os.path.join(self.log_dir, filename)
                    try:
                        # 获取文件修改时间
                        file_mtime = os.path.getmtime(filepath)
                        if file_mtime < cutoff_timestamp:
                            os.remove(filepath)
                            self.logger.info(f"已删除过期日志文件: {filename}")
                    except Exception as e:
                        self.logger.warning(f"删除日志文件失败 {filename}: {e}")
        except Exception as e:
            print(f"[日志系统] 清理过期日志失败: {e}")
    
    def debug(self, message: str, *args, **kwargs):
        """
        @author chensong
        @date 2025-04-26
        @brief 记录DEBUG级别日志（Log Debug Message）
        
        @param message str 日志消息
        @param *args 额外的位置参数
        @param **kwargs 额外的关键字参数
        """
        self.logger.debug(message, *args, **kwargs)
    
    def info(self, message: str, *args, **kwargs):
        """
        @author chensong
        @date 2025-04-26
        @brief 记录INFO级别日志（Log Info Message）
        
        @param message str 日志消息
        @param *args 额外的位置参数
        @param **kwargs 额外的关键字参数
        """
        self.logger.info(message, *args, **kwargs)
    
    def warning(self, message: str, *args, **kwargs):
        """
        @author chensong
        @date 2025-04-26
        @brief 记录WARNING级别日志（Log Warning Message）
        
        @param message str 日志消息
        @param *args 额外的位置参数
        @param **kwargs 额外的关键字参数
        """
        self.logger.warning(message, *args, **kwargs)
    
    def error(self, message: str, *args, **kwargs):
        """
        @author chensong
        @date 2025-04-26
        @brief 记录ERROR级别日志（Log Error Message）
        
        @param message str 日志消息
        @param *args 额外的位置参数
        @param **kwargs 额外的关键字参数
        """
        self.logger.error(message, *args, **kwargs)
    
    def critical(self, message: str, *args, **kwargs):
        """
        @author chensong
        @date 2025-04-26
        @brief 记录CRITICAL级别日志（Log Critical Message）
        
        @param message str 日志消息
        @param *args 额外的位置参数
        @param **kwargs 额外的关键字参数
        """
        self.logger.critical(message, *args, **kwargs)
    
    def exception(self, message: str, *args, exc_info=True, **kwargs):
        """
        @author chensong
        @date 2025-04-26
        @brief 记录异常日志（Log Exception）
        
        记录异常信息，包括完整的堆栈跟踪。
        
        @param message str 日志消息
        @param *args 额外的位置参数
        @param exc_info bool 是否包含异常信息（默认True）
        @param **kwargs 额外的关键字参数
        """
        self.logger.error(message, *args, exc_info=exc_info, **kwargs)
    
    def get_logger(self):
        """
        @author chensong
        @date 2025-04-26
        @brief 获取底层Logger对象（Get Underlying Logger Object）
        
        返回底层的logging.Logger对象，用于高级用法。
        
        @return logging.Logger 底层Logger对象
        """
        return self.logger


# 全局日志实例（延迟初始化）
_server_logger = None
_client_logger = None


def get_server_logger(log_dir: str = 'logs', level: int = logging.INFO, backup_count: int = 7):
    """
    @author chensong
    @date 2025-04-26
    @brief 获取服务器日志记录器（Get Server Logger）
    
    获取或创建服务器日志记录器实例（单例模式）。
    
    @param log_dir str 日志文件保存目录（默认 'logs'）
    @param level int 日志级别（默认 logging.INFO）
    @param backup_count int 日志文件保留天数（默认 7天）
    
    @return Logger 服务器日志记录器实例
    
    使用示例：
    @code
    logger = get_server_logger()
    logger.info("服务器启动")
    @endcode
    """
    global _server_logger
    if _server_logger is None:
        _server_logger = Logger('server', log_dir, level, backup_count)
    return _server_logger


def get_client_logger(log_dir: str = 'logs', level: int = logging.INFO, backup_count: int = 7):
    """
    @author chensong
    @date 2025-04-26
    @brief 获取客户端日志记录器（Get Client Logger）
    
    获取或创建客户端日志记录器实例（单例模式）。
    
    @param log_dir str 日志文件保存目录（默认 'logs'）
    @param level int 日志级别（默认 logging.INFO）
    @param backup_count int 日志文件保留天数（默认 7天）
    
    @return Logger 客户端日志记录器实例
    
    使用示例：
    @code
    logger = get_client_logger()
    logger.info("客户端连接")
    @endcode
    """
    global _client_logger
    if _client_logger is None:
        _client_logger = Logger('client', log_dir, level, backup_count)
    return _client_logger

