from pydantic import BaseModel, Field
from enum import Enum
from typing import Optional, List


class CheckerType(str, Enum):
    SIMPLE = "simple"
    PARTIAL = "partial"
    INTERACTIVE = "interactive"
    SPECIAL = "special"


class CheckerLanguage(str, Enum):
    C = "c"
    CPP = "cpp"
    PYTHON = "python"
    JAVA = "java"


class JudgmentResult(str, Enum):
    AC = "AC"
    WA = "WA"
    PE = "PE"
    TLE = "TLE"
    MLE = "MLE"
    RE = "RE"
    FAIL = "FAIL"


class Checker(BaseModel):
    id: str = Field(..., description="Checker唯一标识符")
    name: str = Field(..., description="Checker名称")
    type: CheckerType = Field(..., description="Checker类型")
    language: CheckerLanguage = Field(..., description="Checker编写语言")
    code: str = Field(..., description="Checker源代码")
    description: Optional[str] = Field(None, description="Checker功能描述")
    test_cases: Optional[List[str]] = Field(None, description="测试用例列表")


class TranslationResult(BaseModel):
    id: str = Field(..., description="翻译结果唯一标识符")
    original_checker_id: str = Field(..., description="原始Checker的ID")
    translated_code: str = Field(..., description="翻译后的testlib格式Checker代码")
    translation_time: float = Field(..., description="翻译耗时（秒）")
    success: bool = Field(..., description="翻译是否成功")
    error_message: Optional[str] = Field(None, description="翻译失败时的错误信息")


class ReviewResult(BaseModel):
    id: str = Field(..., description="审核结果唯一标识符")
    translation_result_id: str = Field(..., description="翻译结果的ID")
    consistent: bool = Field(..., description="翻译前后逻辑是否一致")
    review_time: float = Field(..., description="审核耗时（秒）")
    confidence: float = Field(..., description="审核结果的置信度（0-1）")
    comments: Optional[List[str]] = Field(None, description="审核意见")
    needs_manual_review: bool = Field(..., description="是否需要人工审核")


class TestCase(BaseModel):
    id: str = Field(..., description="测试用例唯一标识符")
    input_data: str = Field(..., description="输入数据")
    output_data: str = Field(..., description="期望输出数据")
    answer_data: Optional[str] = Field(None, description="标准答案数据")


class ExecutionResult(BaseModel):
    id: str = Field(..., description="执行结果唯一标识符")
    checker_id: str = Field(..., description="Checker的ID")
    test_case_id: str = Field(..., description="测试用例的ID")
    judgment: JudgmentResult = Field(..., description="判决结果")
    execution_time: float = Field(..., description="执行耗时（秒）")
    memory_used: int = Field(..., description="内存使用量（字节）")
    message: Optional[str] = Field(None, description="执行结果消息")


class TranslationRequest(BaseModel):
    checker: Checker = Field(..., description="要翻译的Checker")
    use_cache: bool = Field(default=True, description="是否使用缓存")


class ReviewRequest(BaseModel):
    original_checker: Checker = Field(..., description="原始Checker")
    translation_result: TranslationResult = Field(..., description="翻译结果")
    use_advanced_check: bool = Field(default=False, description="是否使用高级检查")
