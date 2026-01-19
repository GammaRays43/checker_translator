import os
import tempfile
import subprocess
import shutil
from typing import Dict, Any, Optional
import time
import resource

from ..config.settings import settings
from ..data_models.schemas import JudgmentResult


class RunnerTool:
    """
    运行器工具，用于运行测试用例验证编译后的checker功能
    """
    
    def __init__(self):
        """初始化运行器工具"""
        self.temp_dir = tempfile.mkdtemp(prefix="checker_runner_")
        self.timeout = settings.runner.timeout
        self.memory_limit = settings.runner.memory_limit
    
    def __del__(self):
        """清理临时目录"""
        try:
            shutil.rmtree(self.temp_dir)
        except Exception:
            pass
    
    def _save_data_to_file(self, data: str, filename: str) -> str:
        """
        将测试用例数据保存到临时文件
        
        Args:
            data: 要保存的数据字符串
            filename: 文件名
            
        Returns:
            保存后的文件路径
        """
        file_path = os.path.join(self.temp_dir, filename)
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(data)
        return file_path
    
    def _set_resource_limits(self):
        """
        设置资源限制（仅在支持resource模块的系统上生效）"""
        try:
            # 设置CPU时间限制
            resource.setrlimit(
                resource.RLIMIT_CPU,
                (self.timeout, self.timeout + 1)
            )
            
            # 设置内存限制
            resource.setrlimit(
                resource.RLIMIT_AS,
                (self.memory_limit, self.memory_limit)
            )
            
            # 设置栈大小限制
            resource.setrlimit(
                resource.RLIMIT_STACK,
                (settings.runner.stack_size, settings.runner.stack_size)
            )
        except Exception:
            # 如果不支持resource模块（如Windows），跳过资源限制设置
            pass
    
    def _prepare_run_command(self, checker_path: str, input_file: str, output_file: str, answer_file: Optional[str] = None) -> list[str]:
        """
        准备checker运行命令
        
        Args:
            checker_path: checker可执行文件路径
            input_file: 输入文件路径
            output_file: 输出文件路径
            answer_file: 标准答案文件路径（可选）
            
        Returns:
            运行命令列表
        """
        command = [
            checker_path,
            input_file,
            output_file
        ]
        
        if answer_file:
            command.append(answer_file)
        
        return command
    
    def _parse_checker_output(self, stdout: str, stderr: str, returncode: int) -> Dict[str, Any]:
        """
        解析checker的输出结果
        
        Args:
            stdout: 标准输出
            stderr: 标准错误
            returncode: 退出码
            
        Returns:
            解析后的结果字典
        """
        # 根据testlib退出码判断结果
        if returncode == 0:
            judgment = JudgmentResult.AC
        elif returncode == 1:
            judgment = JudgmentResult.WA
        elif returncode == 2:
            judgment = JudgmentResult.PE
        elif returncode == 3:
            judgment = JudgmentResult.FAIL
        elif returncode == 4:
            judgment = JudgmentResult.DIRT
        elif returncode == 7:
            judgment = JudgmentResult.POINTS  # 部分分
        elif returncode == 8:
            judgment = JudgmentResult.TLE  # 超时
        else:
            judgment = JudgmentResult.RE  # 运行时错误
        
        # 获取输出消息
        output = stderr  # testlib checker输出到stderr
        if not output:
            output = stdout
        
        return {
            "judgment": judgment,
            "message": output.strip(),
            "returncode": returncode
        }
    
    def run(self, checker_path: str, input_data: str, output_data: str, answer_data: Optional[str] = None) -> Dict[str, Any]:
        """
        运行checker验证测试用例
        
        Args:
            checker_path: checker可执行文件路径
            input_data: 输入数据
            output_data: 输出数据
            answer_data: 标准答案数据（可选）
            
        Returns:
            运行结果字典，包含judgment、message、execution_time等字段
        """
        start_time = time.time()
        
        try:
            # 保存测试用例数据到临时文件
            input_file = self._save_data_to_file(input_data, "input.txt")
            output_file = self._save_data_to_file(output_data, "output.txt")
            answer_file = self._save_data_to_file(answer_data, "answer.txt") if answer_data else None
            
            # 准备运行命令
            command = self._prepare_run_command(checker_path, input_file, output_file, answer_file)
            
            # 执行checker
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=self.timeout,
                preexec_fn=self._set_resource_limits if hasattr(resource, "setrlimit") else None
            )
            
            execution_time = time.time() - start_time
            
            # 解析运行结果
            parsed_result = self._parse_checker_output(
                result.stdout,
                result.stderr,
                result.returncode
            )
            
            return {
                "success": True,
                "judgment": parsed_result["judgment"],
                "message": parsed_result["message"],
                "execution_time": execution_time,
                "returncode": parsed_result["returncode"],
                "stdout": result.stdout,
                "stderr": result.stderr,
                "error": None
            }
            
        except subprocess.TimeoutExpired:
            execution_time = time.time() - start_time
            return {
                "success": False,
                "judgment": JudgmentResult.TLE,
                "message": "Checker execution timed out",
                "execution_time": execution_time,
                "returncode": -1,
                "stdout": "",
                "stderr": "",
                "error": "Checker execution timed out"
            }
            
        except subprocess.CalledProcessError as e:
            execution_time = time.time() - start_time
            parsed_result = self._parse_checker_output(e.stdout, e.stderr, e.returncode)
            return {
                "success": False,
                "judgment": parsed_result["judgment"],
                "message": parsed_result["message"],
                "execution_time": execution_time,
                "returncode": parsed_result["returncode"],
                "stdout": e.stdout,
                "stderr": e.stderr,
                "error": f"Checker execution failed with return code {e.returncode}"
            }
            
        except Exception as e:
            execution_time = time.time() - start_time
            return {
                "success": False,
                "judgment": JudgmentResult.RE,
                "message": f"Error running checker: {str(e)}",
                "execution_time": execution_time,
                "returncode": -1,
                "stdout": "",
                "stderr": "",
                "error": str(e)
            }
    
    def run_from_files(self, checker_path: str, input_file: str, output_file: str, answer_file: Optional[str] = None) -> Dict[str, Any]:
        """
        使用现有文件运行checker
        
        Args:
            checker_path: checker可执行文件路径
            input_file: 输入文件路径
            output_file: 输出文件路径
            answer_file: 标准答案文件路径（可选）
            
        Returns:
            运行结果字典
        """
        start_time = time.time()
        
        try:
            # 准备运行命令
            command = self._prepare_run_command(checker_path, input_file, output_file, answer_file)
            
            # 执行checker
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=self.timeout,
                preexec_fn=self._set_resource_limits if hasattr(resource, "setrlimit") else None
            )
            
            execution_time = time.time() - start_time
            
            # 解析运行结果
            parsed_result = self._parse_checker_output(
                result.stdout,
                result.stderr,
                result.returncode
            )
            
            return {
                "success": True,
                "judgment": parsed_result["judgment"],
                "message": parsed_result["message"],
                "execution_time": execution_time,
                "returncode": parsed_result["returncode"],
                "stdout": result.stdout,
                "stderr": result.stderr,
                "error": None
            }
            
        except subprocess.TimeoutExpired:
            execution_time = time.time() - start_time
            return {
                "success": False,
                "judgment": JudgmentResult.TLE,
                "message": "Checker execution timed out",
                "execution_time": execution_time,
                "returncode": -1,
                "stdout": "",
                "stderr": "",
                "error": "Checker execution timed out"
            }
            
        except Exception as e:
            execution_time = time.time() - start_time
            return {
                "success": False,
                "judgment": JudgmentResult.RE,
                "message": f"Error running checker: {str(e)}",
                "execution_time": execution_time,
                "returncode": -1,
                "stdout": "",
                "stderr": "",
                "error": str(e)
            }
