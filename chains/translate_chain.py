from langchain.chat_models import ChatOpenAI
from langchain.chains import LLMChain
from langchain.prompts import ChatPromptTemplate, SystemMessagePromptTemplate, HumanMessagePromptTemplate
from typing import Optional, Dict, Any
import time
import uuid

from ..config.settings import settings
from ..prompts.system_prompts import get_system_prompt
from ..prompts.translation_prompts import get_translation_prompt
from ..data_models.schemas import Checker, TranslationResult


class TranslateChain:
    """
    Checker翻译链，用于将原始Checker代码转换为testlib格式
    """
    
    def __init__(self):
        """初始化翻译链"""
        self.llm = ChatOpenAI(
            openai_api_key=settings.llm.api_key,
            base_url=settings.llm.api_base,
            model_name=settings.llm.model_name,
            temperature=settings.llm.temperature,
            max_tokens=settings.llm.max_tokens,
            timeout=settings.llm.timeout
        )
        
        # 创建系统提示词
        system_prompt = SystemMessagePromptTemplate.from_template(
            get_system_prompt("translator")
        )
        
        # 创建人类提示词模板
        human_prompt = HumanMessagePromptTemplate.from_template(
            "{translation_prompt}"
        )
        
        # 创建聊天提示词模板
        self.chat_prompt = ChatPromptTemplate.from_messages([
            system_prompt,
            human_prompt
        ])
        
        # 创建LLM链
        self.chain = LLMChain(
            llm=self.llm,
            prompt=self.chat_prompt,
            verbose=settings.langchain.verbose
        )
    
    def _get_translation_prompt_type(self, checker: Checker) -> str:
        """
        根据Checker类型获取相应的翻译提示词类型
        
        Args:
            checker: Checker对象
            
        Returns:
            翻译提示词类型字符串
        """
        if checker.type == "simple":
            return "simple_checker_translation"
        elif checker.type == "partial":
            return "partial_checker_translation"
        elif checker.type == "interactive":
            return "interactive_checker_translation"
        else:
            return "base_translation"
    
    def translate(self, checker: Checker) -> TranslationResult:
        """
        将原始Checker代码翻译为testlib格式
        
        Args:
            checker: Checker对象
            
        Returns:
            TranslationResult对象
        """
        start_time = time.time()
        
        try:
            # 根据Checker类型选择合适的提示词
            prompt_type = self._get_translation_prompt_type(checker)
            
            # 获取格式化的翻译提示词
            if prompt_type in ["simple_checker_translation", "interactive_checker_translation"]:
                translation_prompt = get_translation_prompt(
                    prompt_type,
                    language=checker.language,
                    code_language=checker.language,
                    code=checker.code
                )
            else:
                translation_prompt = get_translation_prompt(
                    prompt_type,
                    language=checker.language,
                    code_language=checker.language,
                    code=checker.code,
                    testlib_path=settings.testlib.testlib_path
                )
            
            # 执行翻译
            result = self.chain.run(translation_prompt=translation_prompt)
            
            # 提取翻译后的代码（移除可能的markdown格式）
            if result.startswith("```cpp"):
                translated_code = result[7:].split("```")[0].strip()
            else:
                translated_code = result.strip()
            
            # 创建翻译结果
            translation_result = TranslationResult(
                id=str(uuid.uuid4()),
                original_checker_id=checker.id,
                translated_code=translated_code,
                translation_time=time.time() - start_time,
                success=True
            )
            
            return translation_result
            
        except Exception as e:
            # 处理翻译失败情况
            translation_result = TranslationResult(
                id=str(uuid.uuid4()),
                original_checker_id=checker.id,
                translated_code="",
                translation_time=time.time() - start_time,
                success=False,
                error_message=str(e)
            )
            
            return translation_result
    
    def batch_translate(self, checkers: list[Checker]) -> list[TranslationResult]:
        """
        批量翻译多个Checker
        
        Args:
            checkers: Checker对象列表
            
        Returns:
            TranslationResult对象列表
        """
        results = []
        
        for checker in checkers:
            result = self.translate(checker)
            results.append(result)
        
        return results
