from typing import Dict, Any, List


TRANSLATION_PROMPTS: Dict[str, str] = {
    "base_translation": """
    请将以下%s语言的Checker代码转换为testlib格式的C++代码：

    原始Checker代码：
    ```%s
    %s
    ```

    testlib.h头文件路径：%s

    转换要求：
    1. 保持原始Checker的所有功能不变
    2. 使用testlib的标准输入输出函数（inf、ouf、ans）
    3. 使用quitf函数给出明确的判决结果
    4. 确保代码可编译且无警告
    5. 遵循testlib的最佳实践和编码规范

    请直接输出转换后的代码，不要包含任何解释或说明。
    """,

    "simple_checker_translation": """
    请将以下%s语言的简单比较型Checker代码转换为testlib格式的C++代码：

    原始Checker代码：
    ```%s
    %s
    ```

    转换要求：
    1. 比较选手输出和标准答案
    2. 处理各种格式错误和内容错误
    3. 使用testlib的inf.readX()、ouf.readX()、ans.readX()函数
    4. 使用quitf给出判决：AC表示正确，WA表示答案错误，PE表示格式错误
    5. 确保代码简洁高效

    请直接输出转换后的代码，不要包含任何解释或说明。
    """,

    "partial_checker_translation": """
    请将以下%s语言的部分分Checker代码转换为testlib格式的C++代码：

    原始Checker代码：
    ```%s
    %s
    ```

    转换要求：
    1. 实现部分分逻辑
    2. 根据选手答案的正确性给出不同分数
    3. 使用quitf(_pc(points), message)函数返回部分分
    4. 确保分数计算逻辑与原始代码完全一致
    5. 处理各种错误情况

    请直接输出转换后的代码，不要包含任何解释或说明。
    """,

    "interactive_checker_translation": """
    请将以下%s语言的交互式Checker代码转换为testlib格式的C++代码：

    原始Checker代码：
    ```%s
    %s
    ```

    转换要求：
    1. 使用registerInteraction注册交互式Checker
    2. 使用tout与选手程序通信
    3. 使用ouf读取选手程序输出
    4. 使用inf读取输入文件
    5. 使用quitf给出最终判决
    6. 正确处理各种交互场景和错误情况

    请直接输出转换后的代码，不要包含任何解释或说明。
    """,

    "code_analysis": """
    请分析以下%s语言的Checker代码，并提供详细的功能描述：

    Checker代码：
    ```%s
    %s
    ```

    分析要求：
    1. 代码的核心功能和用途
    2. 输入输出格式
    3. 主要算法和逻辑流程
    4. 错误处理机制
    5. 边界情况处理

    请以清晰、结构化的方式提供分析结果。
    """,

    "logic_comparison": """
    请比较以下两个Checker代码的逻辑是否一致：

    原始Checker代码（%s）：
    ```%s
    %s
    ```

    翻译后的Checker代码（testlib格式）：
    ```cpp
    %s
    ```

    比较要求：
    1. 输入输出处理逻辑
    2. 核心功能实现
    3. 错误处理机制
    4. 边界情况处理
    5. 性能效率

    请提供详细的比较结果，包括一致性判断、差异点和改进建议。
    """
}


def get_translation_prompt(prompt_type: str, **kwargs) -> str:
    """获取指定类型的翻译提示词
    
    Args:
        prompt_type: 提示词类型
        **kwargs: 提示词参数
        
    Returns:
        格式化后的提示词字符串
    """
    prompt_template = TRANSLATION_PROMPTS.get(prompt_type, TRANSLATION_PROMPTS["base_translation"])
    return prompt_template % tuple(kwargs.values())


def get_review_prompt(original_code: str, translated_code: str, original_language: str) -> str:
    """获取审核提示词
    
    Args:
        original_code: 原始代码
        translated_code: 翻译后的代码
        original_language: 原始代码语言
        
    Returns:
        审核提示词字符串
    """
    return TRANSLATION_PROMPTS["logic_comparison"] % (
        original_language,
        original_language,
        original_code,
        translated_code
    )
