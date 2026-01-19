from pydantic_settings import BaseSettings
from typing import Optional, List
import os
import dotenv

# 加载.env文件
dotenv_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.env')
dotenv.load_dotenv(dotenv_path=dotenv_path)


class LLMSettings(BaseSettings):
    """语言模型配置"""
    api_key: str = ""  # API密钥
    api_base: str = "https://api.deepseek.com/v1"  # DeepSeek API端点
    provider: str = "deepseek"  # LLM提供商
    model_name: str = "deepseek-chat"  # DeepSeek默认模型
    temperature: float = 0.1
    max_tokens: int = 4096
    top_p: float = 1.0
    frequency_penalty: float = 0.0
    presence_penalty: float = 0.0
    timeout: int = 300  # 超时时间（秒）
    
    class Config:
        env_prefix = "LLM_"


class LangChainSettings(BaseSettings):
    """LangChain配置"""
    use_cache: bool = True
    cache_dir: str = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cache")
    verbose: bool = True
    chain_type: str = "stuff"
    
    class Config:
        env_prefix = "LANGCHAIN_"


class CompilerSettings(BaseSettings):
    """编译器配置"""
    cpp_compiler: str = "g++"
    cpp_flags: List[str] = ["-std=c++17", "-O2", "-Wall"]
    c_compiler: str = "gcc"
    c_flags: List[str] = ["-std=c11", "-O2", "-Wall"]
    timeout: int = 60  # 编译超时时间（秒）
    
    class Config:
        env_prefix = "COMPILER_"
        env_nested_delimiter = "_"
        
    @classmethod
    def parse_env_var(cls, field_name: str, raw_val: str):
        """自定义环境变量解析"""
        if field_name in ["cpp_flags", "c_flags"] and isinstance(raw_val, str):
            # 将空格分隔的标志转换为列表
            return [flag for flag in raw_val.split() if flag]
        return raw_val


class RunnerSettings(BaseSettings):
    """运行器配置"""
    timeout: int = 5  # 运行超时时间（秒）
    memory_limit: int = 256 * 1024 * 1024  # 内存限制（字节）
    stack_size: int = 8 * 1024 * 1024  # 栈大小（字节）
    
    class Config:
        env_prefix = "RUNNER_"


class TestlibSettings(BaseSettings):
    """Testlib配置"""
    testlib_path: str = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "testlib_env", "testlib.h")
    template_path: Optional[str] = None
    
    class Config:
        env_prefix = "TESTLIB_"


class CacheSettings(BaseSettings):
    """缓存配置"""
    vector_store_path: str = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "vector_store")
    cache_manager_path: str = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cache", "cache_manager.json")
    expiration_days: int = 30
    
    class Config:
        env_prefix = "CACHE_"


class LoggingSettings(BaseSettings):
    """日志配置"""
    level: str = "INFO"
    format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    file_path: Optional[str] = None
    
    class Config:
        env_prefix = "LOGGING_"


class AppSettings(BaseSettings):
    """应用主配置"""
    llm: LLMSettings = LLMSettings()
    langchain: LangChainSettings = LangChainSettings()
    compiler: CompilerSettings = CompilerSettings()
    runner: RunnerSettings = RunnerSettings()
    testlib: TestlibSettings = TestlibSettings()
    cache: CacheSettings = CacheSettings()
    logging: LoggingSettings = LoggingSettings()
    
    # 人工审核队列阈值
    manual_review_threshold: float = 0.8  # 置信度低于此值需要人工审核
    
    class Config:
        env_file = ".env"  # 支持从.env文件加载配置
        env_file_encoding = "utf-8"


# 创建全局配置实例
settings = AppSettings()
