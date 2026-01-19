#!/usr/bin/env python3
"""
简单的测试Checker，用于测试Checker Translator
"""

import sys


def main():
    """
    简单的检查器，比较两个整数是否相等
    """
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
