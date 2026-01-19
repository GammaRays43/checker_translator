from langchain.chat_models import ChatOpenAI
from langchain.chains import LLMChain
from langchain.prompts import ChatPromptTemplate, SystemMessagePromptTemplate, HumanMessagePromptTemplate
from typing import Optional, Dict, Any, List
import time
import uuid
import re

from ..config.settings import settings
from ..prompts.system_prompts import get_system_prompt
from ..prompts.translation_prompts import get_review_prompt
from ..data_models.schemas import Checker, TranslationResult, ReviewResult


class ReviewChain:
    """
    Checker审核链，用于检查翻译后的testlib格式Checker与原始Checker的逻辑一致性
    """
    
    def __init__(self):
        """初始化审核链"""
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
            get_system_prompt("reviewer")
        )
        
        # 创建人类提示词模板
        human_prompt = HumanMessagePromptTemplate.from_template(
            "{review_prompt}"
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
    
    def _parse_review_result(self, review_output: str) -> Dict[str, Any]:
        """
        解析LLM审核输出结果
        
        Args:
            review_output: LLM审核输出字符串
            
        Returns:
            解析后的审核结果字典
        """
        result = {
            "consistent": False,
            "confidence": 0.0,
            "comments": [],
            "needs_manual_review": True
        }
        
        # 提取一致性判断
        if re.search(r"一致", review_output, re.IGNORECASE):
            result["consistent"] = True
        elif re.search(r"不一致", review_output, re.IGNORECASE):
            result["consistent"] = False
        
        # 提取置信度
        confidence_match = re.search(r"置信度[:：]\s*([0-9.]+)", review_output)
        if confidence_match:
            result["confidence"] = float(confidence_match.group(1))
        
        # 提取审核意见
        comments = []
        comment_lines = re.findall(r"(?:意见|建议|问题)[:：]?\s*(.+?)(?=\n|$)", review_output, re.DOTALL)
        for line in review_output.split("\n"):
            line = line.strip()
            if line and (line.startswith("-") or line.startswith("*") or line.startswith("•")):
                comments.append(line[1:].strip())
        if not comments and comment_lines:
            comments = comment_lines
        result["comments"] = comments
        
        # 判断是否需要人工审核
        if result["confidence"] < settings.manual_review_threshold or not result["consistent"]:
            result["needs_manual_review"] = True
        else:
            result["needs_manual_review"] = False
        
        return result
    
    def review(self, original_checker: Checker, translation_result: TranslationResult) -> ReviewResult:
        """
        审核翻译后的Checker与原始Checker的逻辑一致性
        
        Args:
            original_checker: 原始Checker对象
            translation_result: 翻译结果对象
            
        Returns:
            ReviewResult对象
        """
        start_time = time.time()
        
        try:
            # 获取格式化的审核提示词
            review_prompt = get_review_prompt(
                original_code=original_checker.code,
                translated_code=translation_result.translated_code,
                original_language=original_checker.language
            )
            
            # 执行审核
            result = self.chain.run(review_prompt=review_prompt)
            
            # 解析审核结果
            parsed_result = self._parse_review_result(result)
            
            # 创建审核结果
            review_result = ReviewResult(
                id=str(uuid.uuid4()),
                translation_result_id=translation_result.id,
                consistent=parsed_result["consistent"],
                review_time=time.time() - start_time,
                confidence=parsed_result["confidence"],
                comments=parsed_result["comments"],
                needs_manual_review=parsed_result["needs_manual_review"]
            )
            
            return review_result
            
        except Exception as e:
            # 处理审核失败情况
            review_result = ReviewResult(
                id=str(uuid.uuid4()),
                translation_result_id=translation_result.id,
                consistent=False,
                review_time=time.time() - start_time,
                confidence=0.0,
                comments=[f"审核过程中发生错误: {str(e)}"],
                needs_manual_review=True
            )
            
            return review_result
    
    def batch_review(self, review_pairs: List[Dict[str, Any]]) -> List[ReviewResult]:
        """
        批量审核多个翻译结果
        
        Args:
            review_pairs: 审核对列表，每个元素包含original_checker和translation_result
            
        Returns:
            ReviewResult对象列表
        """
        results = []
        
        for pair in review_pairs:
            original_checker = pair["original_checker"]
            translation_result = pair["translation_result"]
            
            result = self.review(original_checker, translation_result)
            results.append(result)
        
        return results
