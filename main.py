#!/usr/bin/env python3
"""
Checker Translator 主程序
用于将各种类型的Checker转换为testlib格式并进行审核
"""

import sys
import os
import argparse
import logging
import dotenv

# 加载.env文件
dotenv.load_dotenv()

import uuid
from typing import Optional

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from checker_translator.agents.translator import TranslatorAgent
from checker_translator.agents.reviewer import ReviewerAgent
from checker_translator.tools.compiler_tool import CompilerTool
from checker_translator.data_models.schemas import Checker, CheckerType, CheckerLanguage
from checker_translator.config.settings import settings

# 配置日志
logging.basicConfig(
    level=getattr(logging, settings.logging.level),
    format=settings.logging.format,
    filename=settings.logging.file_path if settings.logging.file_path else None
)

logger = logging.getLogger(__name__)


def setup_parser() -> argparse.ArgumentParser:
    """
    设置命令行参数解析器
    
    Returns:
        argparse.ArgumentParser对象
    """
    parser = argparse.ArgumentParser(
        description="Checker Translator - 将各种类型的Checker转换为testlib格式"
    )
    
    # 输入参数
    parser.add_argument(
        "-f", "--file",
        type=str,
        required=True,
        help="原始Checker代码文件路径"
    )
    
    parser.add_argument(
        "-t", "--type",
        type=str,
        choices=[t.value for t in CheckerType],
        required=True,
        help="Checker类型: simple, partial, interactive, special"
    )
    
    parser.add_argument(
        "-l", "--language",
        type=str,
        choices=[l.value for l in CheckerLanguage],
        required=True,
        help="Checker编写语言: c, cpp, python, java"
    )
    
    # 可选参数
    parser.add_argument(
        "-n", "--name",
        type=str,
        help="Checker名称"
    )
    
    parser.add_argument(
        "-d", "--description",
        type=str,
        help="Checker功能描述"
    )
    
    parser.add_argument(
        "--no-cache",
        action="store_true",
        help="不使用缓存"
    )
    
    parser.add_argument(
        "--advanced-check",
        action="store_true",
        help="使用高级检查"
    )
    
    parser.add_argument(
        "--compile",
        action="store_true",
        help="编译生成的testlib checker"
    )
    
    parser.add_argument(
        "-o", "--output",
        type=str,
        help="输出文件路径，默认输出到控制台"
    )
    
    return parser


def read_checker_file(file_path: str) -> str:
    """
    读取Checker代码文件
    
    Args:
        file_path: 文件路径
        
    Returns:
        文件内容字符串
    """
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        logger.error(f"无法读取文件 {file_path}: {e}")
        sys.exit(1)


def write_output_file(output_path: str, content: str) -> None:
    """
    将内容写入输出文件
    
    Args:
        output_path: 输出文件路径
        content: 要写入的内容
    """
    try:
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(content)
        logger.info(f"输出已写入文件: {output_path}")
    except Exception as e:
        logger.error(f"无法写入文件 {output_path}: {e}")
        sys.exit(1)


def display_results(translation_result, review_result=None, compile_result=None):
    """
    显示结果
    
    Args:
        translation_result: 翻译结果
        review_result: 审核结果（可选）
        compile_result: 编译结果（可选）
    """
    print("=" * 60)
    print("Checker Translator 结果")
    print("=" * 60)
    
    # 翻译结果
    print("\n1. 翻译结果:")
    print(f"   状态: {'成功' if translation_result.success else '失败'}")
    if translation_result.success:
        print(f"   耗时: {translation_result.translation_time:.2f}秒")
        print("\n   翻译后的代码:")
        print("   " + "=" * 50)
        print(translation_result.translated_code)
        print("   " + "=" * 50)
    else:
        print(f"   错误信息: {translation_result.error_message}")
    
    # 审核结果
    if review_result:
        print("\n2. 审核结果:")
        print(f"   状态: {'一致' if review_result.consistent else '不一致'}")
        print(f"   置信度: {review_result.confidence:.2f}")
        print(f"   耗时: {review_result.review_time:.2f}秒")
        print(f"   需要人工审核: {'是' if review_result.needs_manual_review else '否'}")
        
        if review_result.comments:
            print("   审核意见:")
            for comment in review_result.comments:
                print(f"     - {comment}")
    
    # 编译结果
    if compile_result:
        print("\n3. 编译结果:")
        print(f"   状态: {'成功' if compile_result['success'] else '失败'}")
        if compile_result['success']:
            print(f"   耗时: {compile_result['compile_time']:.2f}秒")
            print(f"   可执行文件: {compile_result['output_file']}")
        else:
            print(f"   错误信息: {compile_result['error']}")
            if compile_result['stderr']:
                print("   编译错误:")
                print(compile_result['stderr'])


def main():
    """
    主函数
    """
    logger.info("Checker Translator 启动")
    
    # 解析命令行参数
    parser = setup_parser()
    args = parser.parse_args()
    
    # 读取原始Checker代码
    original_code = read_checker_file(args.file)
    
    # 创建Checker对象
    checker = Checker(
        id=str(uuid.uuid4()),
        name=args.name or os.path.basename(args.file),
        type=CheckerType(args.type),
        language=CheckerLanguage(args.language),
        code=original_code,
        description=args.description
    )
    
    # 初始化智能体
    translator = TranslatorAgent()
    reviewer = ReviewerAgent()
    
    # 执行翻译
    translation_result = translator.translate(checker, use_cache=not args.no_cache)
    
    # 执行审核
    review_result = None
    if translation_result.success:
        review_result = reviewer.review(checker, translation_result, use_advanced_check=args.advanced_check)
    
    # 编译（如果请求）
    compile_result = None
    if args.compile and translation_result.success:
        compiler = CompilerTool()
        compile_result = compiler.compile(translation_result.translated_code)
    
    # 显示结果
    display_results(translation_result, review_result, compile_result)
    
    # 输出到文件（如果请求）
    if args.output and translation_result.success:
        write_output_file(args.output, translation_result.translated_code)
    
    # 检查是否需要人工审核
    if review_result and review_result.needs_manual_review:
        print("\n⚠️  警告: 翻译结果需要人工审核")
        sys.exit(2)
    
    logger.info("Checker Translator 执行完成")
    
    # 根据结果设置退出码
    if not translation_result.success:
        sys.exit(1)
    elif review_result and not review_result.consistent:
        sys.exit(1)
    elif compile_result and not compile_result['success']:
        sys.exit(1)
    else:
        sys.exit(0)


if __name__ == "__main__":
    main()
