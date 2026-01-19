import os
import tempfile
import subprocess
import shutil
from typing import Dict, Any, Optional
import time

from ..config.settings import settings


class CompilerTool:
    """
    编译器工具，用于编译生成的testlib格式Checker代码
    """
    
    def __init__(self):
        """初始化编译器工具"""
        self.temp_dir = tempfile.mkdtemp(prefix="checker_compiler_")
        self.cpp_compiler = settings.compiler.cpp_compiler
        self.cpp_flags = settings.compiler.cpp_flags
        self.timeout = settings.compiler.timeout
    
    def __del__(self):
        """清理临时目录"""
        try:
            shutil.rmtree(self.temp_dir)
        except Exception:
            pass
    
    def _save_code_to_file(self, code: str, filename: str) -> str:
        """
        将代码保存到临时文件
        
        Args:
            code: 要保存的代码字符串
            filename: 文件名
            
        Returns:
            保存后的文件路径
        """
        file_path = os.path.join(self.temp_dir, filename)
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(code)
        return file_path
    
    def _prepare_compile_command(self, source_file: str, output_file: str) -> list[str]:
        """
        准备编译命令
        
        Args:
            source_file: 源文件路径
            output_file: 输出文件路径
            
        Returns:
            编译命令列表
        """
        # 获取testlib.h所在目录
        testlib_dir = os.path.dirname(settings.testlib.testlib_path)
        
        command = [
            self.cpp_compiler,
            *self.cpp_flags,
            f"-I{testlib_dir}",  # 添加testlib.h所在目录到包含路径
            source_file,
            "-o", output_file
        ]
        
        return command
    
    def compile(self, code: str, filename: str = "checker.cpp") -> Dict[str, Any]:
        """
        编译C++代码
        
        Args:
            code: 要编译的C++代码
            filename: 源文件名
            
        Returns:
            编译结果字典，包含success、output_file、compile_time、error等字段
        """
        start_time = time.time()
        
        try:
            # 保存代码到临时文件
            source_file = self._save_code_to_file(code, filename)
            output_file = os.path.join(self.temp_dir, "checker")
            
            # 准备编译命令
            command = self._prepare_compile_command(source_file, output_file)
            
            # 执行编译
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=self.timeout
            )
            
            compile_time = time.time() - start_time
            
            if result.returncode == 0:
                # 编译成功
                return {
                    "success": True,
                    "output_file": output_file,
                    "compile_time": compile_time,
                    "command": " ".join(command),
                    "stdout": result.stdout,
                    "stderr": result.stderr,
                    "error": None
                }
            else:
                # 编译失败
                return {
                    "success": False,
                    "output_file": None,
                    "compile_time": compile_time,
                    "command": " ".join(command),
                    "stdout": result.stdout,
                    "stderr": result.stderr,
                    "error": "Compilation failed with return code {}".format(result.returncode)
                }
                
        except subprocess.TimeoutExpired:
            compile_time = time.time() - start_time
            return {
                "success": False,
                "output_file": None,
                "compile_time": compile_time,
                "command": " ".join(command),
                "stdout": "",
                "stderr": "",
                "error": "Compilation timed out"
            }
            
        except Exception as e:
            compile_time = time.time() - start_time
            return {
                "success": False,
                "output_file": None,
                "compile_time": compile_time,
                "command": "",
                "stdout": "",
                "stderr": "",
                "error": str(e)
            }
    
    def compile_from_translation(self, translated_code: str) -> Dict[str, Any]:
        """
        从翻译结果编译Checker代码
        
        Args:
            translated_code: 翻译后的testlib格式Checker代码
            
        Returns:
            编译结果字典
        """
        return self.compile(translated_code)
    
    def get_supported_languages(self) -> list[str]:
        """
        获取支持的编译语言
        
        Returns:
            支持的语言列表
        """
        return ["cpp", "c++"]
    
    def check_compiler_available(self) -> bool:
        """
        检查编译器是否可用
        
        Returns:
            编译器是否可用
        """
        try:
            result = subprocess.run(
                [self.cpp_compiler, "--version"],
                capture_output=True,
                text=True,
                timeout=5
            )
            return result.returncode == 0
        except Exception:
            return False
