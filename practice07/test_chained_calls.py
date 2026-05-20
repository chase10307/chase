"""
链式工具调用测试脚本

本脚本用于测试 practice07 的链式工具调用功能
"""

import os
import sys
import json
import time

def test_chained_calls():
    """测试链式工具调用"""
    print("=" * 60)
    print("链式工具调用测试")
    print("=" * 60)
    print()
    
    test_cases = [
        {
            "name": "测试1：简单的文件分析链",
            "description": "列出目录文件，找出最大的文件",
            "prompt": "列出当前目录的文件，找出最大的文件",
            "expected_tools": ["list_files"]
        },
        {
            "name": "测试2：文件读取链",
            "description": "列出文件并读取指定文件",
            "prompt": "列出当前目录的文件，然后读取 README.md 文件的内容",
            "expected_tools": ["list_files", "read_file"]
        },
        {
            "name": "测试3：网页访问链",
            "description": "访问网页并分析内容",
            "prompt": "访问 https://www.example.com 并告诉我网页的标题",
            "expected_tools": ["fetch_webpage"]
        },
        {
            "name": "测试4：复杂的多步骤操作",
            "description": "列出文件、读取内容、创建新文件",
            "prompt": "列出当前目录的文件，读取 tool_client.py 的前100行内容，然后创建一个新文件保存这些内容",
            "expected_tools": ["list_files", "read_file", "create_file"]
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{'=' * 60}")
        print(f"{test_case['name']}")
        print(f"{'=' * 60}")
        print(f"描述: {test_case['description']}")
        print(f"提示词: {test_case['prompt']}")
        print(f"预期工具: {', '.join(test_case['expected_tools'])}")
        print()
        print("请在交互界面中输入上述提示词进行测试")
        print(f"按 Enter 继续...")
        input()
    
    print("\n" + "=" * 60)
    print("测试说明")
    print("=" * 60)
    print("1. 运行 tool_client.py 启动交互界面")
    print("2. 依次输入上述测试提示词")
    print("3. 观察链式调用的执行过程")
    print("4. 检查输出是否符合预期")
    print()
    print("观察要点：")
    print("- 链式调用的深度")
    print("- 每个工具的执行结果")
    print("- LLM 的决策过程")
    print("- 最终回复的准确性")
    print()

def test_edge_cases():
    """测试边界情况"""
    print("=" * 60)
    print("边界情况测试")
    print("=" * 60)
    print()
    
    edge_cases = [
        {
            "name": "测试1：超过最大链长度",
            "description": "测试链式调用是否会在达到最大深度时停止",
            "prompt": "列出目录，读取文件，创建文件，列出目录，读取文件，创建文件",
            "note": "应该在第5步停止（默认MAX_CHAIN_LENGTH=5）"
        },
        {
            "name": "测试2：工具执行失败",
            "description": "测试工具失败时的处理",
            "prompt": "读取不存在的文件 /nonexistent/file.txt",
            "note": "应该优雅地处理错误"
        },
        {
            "name": "测试3：不需要链式调用",
            "description": "测试简单请求是否不会触发链式调用",
            "prompt": "你好，请介绍一下你自己",
            "note": "应该直接回复，不调用任何工具"
        },
        {
            "name": "测试4：空参数",
            "description": "测试空参数的处理",
            "prompt": "列出空目录的内容",
            "note": "应该正确处理空目录"
        }
    ]
    
    for i, test_case in enumerate(edge_cases, 1):
        print(f"\n{'=' * 60}")
        print(f"{test_case['name']}")
        print(f"{'=' * 60}")
        print(f"描述: {test_case['description']}")
        print(f"提示词: {test_case['prompt']}")
        print(f"注意: {test_case['note']}")
        print()
    
    print()

def test_performance():
    """性能测试"""
    print("=" * 60)
    print("性能测试")
    print("=" * 60)
    print()
    
    print("测试项目：")
    print("1. 单次工具调用的响应时间")
    print("2. 链式调用的总响应时间")
    print("3. 不同链长度的性能对比")
    print("4. Token 消耗统计")
    print()
    print("请手动记录以下指标：")
    print("- 每个工具的执行时间")
    print("- LLM 响应时间")
    print("- 总体响应时间")
    print("- Token 使用量")
    print()

def main():
    print("\n")
    print("*" * 60)
    print("链式工具调用测试套件")
    print("*" * 60)
    print()
    
    while True:
        print("\n请选择测试类型：")
        print("1. 功能测试")
        print("2. 边界情况测试")
        print("3. 性能测试")
        print("4. 退出")
        print()
        
        choice = input("请输入选项 (1-4): ").strip()
        
        if choice == "1":
            test_chained_calls()
        elif choice == "2":
            test_edge_cases()
        elif choice == "3":
            test_performance()
        elif choice == "4":
            print("\n退出测试")
            break
        else:
            print("\n无效选项，请重新选择")
        
        print("\n按 Enter 返回主菜单...")
        input()

if __name__ == "__main__":
    main()
