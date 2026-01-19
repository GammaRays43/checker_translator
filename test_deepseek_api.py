#!/usr/bin/env python3
"""
测试DeepSeek API连接和翻译功能
"""

import sys
import os
import dotenv
# 设置正确的Python路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# 加载.env文件
dotenv_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env')
dotenv.load_dotenv(dotenv_path=dotenv_path)

# 使用绝对导入
from checker_translator.data_models.schemas import Checker, CheckerType, CheckerLanguage
from checker_translator.agents.translator import TranslatorAgent
from checker_translator.config.settings import settings

def test_deepseek_translation():
    """测试DeepSeek API翻译功能"""
    print("=== 测试DeepSeek API翻译功能 ===")
    print(f"LLM提供商: {settings.llm.provider}")
    print(f"模型名称: {settings.llm.model_name}")
    print(f"API端点: {settings.llm.api_base}")
    print(f"是否有API密钥: {'是' if settings.llm.api_key else '否'}")
    
    # 创建一个简单的Python Checker
    simple_checker = Checker(
        id="test-1",
        name="Simple Checker",
        type=CheckerType.SIMPLE,
        language=CheckerLanguage.PYTHON,
        code="""
def main():
    import sys
    
    if len(sys.argv) != 4:
        print("Usage: python checker.py input.txt output.txt answer.txt")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2]
    answer_file = sys.argv[3]
    
    try:
        # 读取输出
        with open(output_file, 'r') as f:
            output = int(f.read().strip())
        
        # 读取答案
        with open(answer_file, 'r') as f:
            answer = int(f.read().strip())
        
        # 比较
        if output == answer:
            print("AC")
            sys.exit(0)
        else:
            print(f"WA: Expected {answer}, got {output}")
            sys.exit(1)
    except ValueError:
        print("PE: Invalid number format")
        sys.exit(2)
    except Exception as e:
        print(f"FAIL: {e}")
        sys.exit(3)


if __name__ == "__main__":
    main()
"""
    )
    
    try:
        # 初始化翻译智能体
        translator = TranslatorAgent()
        
        # 执行翻译
        print("\n开始翻译...")
        translation_result = translator.translate(simple_checker)
        
        # 显示结果
        print("翻译结果:")
        print("- 是否成功:", translation_result.success)
        print("- 耗时(秒):", translation_result.translation_time)
        print("- 代码:")
        print(translation_result.translated_code)
        
        if translation_result.error_message:
            print("- 错误信息:", translation_result.error_message)
            
    except Exception as e:
        print(f"测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_deepseek_translation()
