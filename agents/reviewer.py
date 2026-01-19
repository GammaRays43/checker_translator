from typing import Dict, Any, Optional, List
import logging
import uuid

from ..chains.review_chain import ReviewChain
from ..data_models.schemas import Checker, TranslationResult, ReviewResult, ReviewRequest
from ..config.settings import settings


logger = logging.getLogger(__name__)


class ReviewerAgent:
    """
    审核智能体，用于检查翻译后的testlib格式Checker与原始Checker的逻辑一致性
    """
    
    def __init__(self):
        """初始化审核智能体"""
        self.review_chain = ReviewChain()
        logger.info("ReviewerAgent initialized")
    
    def review(self, original_checker: Checker, translation_result: TranslationResult, use_advanced_check: bool = False) -> ReviewResult:
        """
        审核翻译后的Checker与原始Checker的逻辑一致性
        
        Args:
            original_checker: 原始Checker对象
            translation_result: 翻译结果对象
            use_advanced_check: 是否使用高级检查
            
        Returns:
            ReviewResult对象
        """
        logger.info(f"Reviewing translation for checker: {original_checker.id}")
        
        # 检查翻译是否成功
        if not translation_result.success:
            logger.warning(f"Translation failed, skipping review: {translation_result.error_message}")
            return ReviewResult(
                id=str(uuid.uuid4()),
                translation_result_id=translation_result.id,
                consistent=False,
                review_time=0.0,
                confidence=0.0,
                comments=["翻译失败，无法进行审核"],
                needs_manual_review=True
            )
        
        # 执行审核
        review_result = self.review_chain.review(original_checker, translation_result)
        
        # 高级检查
        if use_advanced_check and not review_result.needs_manual_review:
            advanced_check_result = self._perform_advanced_check(original_checker, translation_result)
            if advanced_check_result:
                review_result.confidence *= 0.9  # 降低置信度
                review_result.comments.extend(advanced_check_result.get("comments", []))
                if advanced_check_result.get("needs_manual_review", False):
                    review_result.needs_manual_review = True
        
        logger.info(f"Review completed for translation: {translation_result.id}, consistent: {review_result.consistent}, needs manual review: {review_result.needs_manual_review}")
        return review_result
    
    def batch_review(self, review_pairs: List[Dict[str, Any]], use_advanced_check: bool = False) -> List[ReviewResult]:
        """
        批量审核多个翻译结果
        
        Args:
            review_pairs: 审核对列表，每个元素包含original_checker和translation_result
            use_advanced_check: 是否使用高级检查
            
        Returns:
            ReviewResult对象列表
        """
        logger.info(f"Batch reviewing {len(review_pairs)} translation results")
        
        results = []
        for pair in review_pairs:
            original_checker = pair["original_checker"]
            translation_result = pair["translation_result"]
            result = self.review(original_checker, translation_result, use_advanced_check)
            results.append(result)
        
        logger.info(f"Batch review completed: {len(results)} results")
        return results
    
    def _perform_advanced_check(self, original_checker: Checker, translation_result: TranslationResult) -> Optional[Dict[str, Any]]:
        """
        执行高级检查
        
        Args:
            original_checker: 原始Checker对象
            translation_result: 翻译结果对象
            
        Returns:
            高级检查结果字典，或None
        """
        # TODO: 实现高级检查逻辑
        # 可以包括：
        # 1. 编译检查
        # 2. 简单测试用例运行
        # 3. 边界情况分析
        return None
    
    def process_review_request(self, request: ReviewRequest) -> ReviewResult:
        """
        处理审核请求
        
        Args:
            request: ReviewRequest对象
            
        Returns:
            ReviewResult对象
        """
        return self.review(
            original_checker=request.original_checker,
            translation_result=request.translation_result,
            use_advanced_check=request.use_advanced_check
        )
    
    def get_manual_review_queue(self, review_results: List[ReviewResult]) -> List[ReviewResult]:
        """
        获取需要人工审核的队列
        
        Args:
            review_results: 审核结果列表
            
        Returns:
            需要人工审核的审核结果列表
        """
        return [result for result in review_results if result.needs_manual_review]
