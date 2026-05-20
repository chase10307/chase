"""
链式工具调用示例

本脚本展示链式工具调用的典型使用场景
"""

import os
import json

def example_1_file_analysis():
    """示例1：文件分析链"""
    print("=" * 60)
    print("示例1：文件分析链")
    print("=" * 60)
    print()
    print("场景：分析目录中的文件，找出最大的文件并读取其内容")
    print()
    print("用户输入：")
    print("  '列出 D:\\test 目录的文件，找出最大的文件并读取'")
    print()
    print("预期执行流程：")
    print("  步骤1: list_files('D:\\test')")
    print("    ↓")
    print("  返回: 文件列表及大小信息")
    print("    ↓")
    print("  步骤2: LLM 分析结果，找出最大文件")
    print("    ↓")
    print("  步骤3: read_file('D:\\test', 'largest_file.txt')")
    print("    ↓")
    print("  返回: 最大文件的内容")
    print("    ↓")
    print("  步骤4: LLM 总结分析结果")
    print()
    print("关键点：")
    print("- LLM 从 list_files 的结果中提取文件大小信息")
    print("- 自动找出最大的文件")
    print("- 将文件名作为 read_file 的参数")
    print()

def example_2_webpage_save():
    """示例2：网页保存链"""
    print("=" * 60)
    print("示例2：网页保存链")
    print("=" * 60)
    print()
    print("场景：访问网页并保存内容到本地文件")
    print()
    print("用户输入：")
    print("  '访问 https://www.example.com 并将内容保存到 D:\\test\\webpage.html'")
    print()
    print("预期执行流程：")
    print("  步骤1: fetch_webpage('https://www.example.com')")
    print("    ↓")
    print("  返回: 网页 HTML 内容")
    print("    ↓")
    print("  步骤2: LLM 提取网页内容")
    print("    ↓")
    print("  步骤3: create_file('D:\\test', 'webpage.html', '<html>...</html>')")
    print("    ↓")
    print("  返回: 文件创建成功")
    print("    ↓")
    print("  步骤4: LLM 确认操作完成")
    print()
    print("关键点：")
    print("- fetch_webpage 的输出作为 create_file 的 content 参数")
    print("- LLM 自动处理参数传递")
    print("- 完成多步骤自动化操作")
    print()

def example_3_multi_file_processing():
    """示例3：多文件处理链"""
    print("=" * 60)
    print("示例3：多文件处理链")
    print("=" * 60)
    print()
    print("场景：处理多个文件，合并内容")
    print()
    print("用户输入：")
    print("  '列出 D:\\test 目录的所有 .txt 文件，读取它们的内容并合并到一个新文件中'")
    print()
    print("预期执行流程：")
    print("  步骤1: list_files('D:\\test')")
    print("    ↓")
    print("  返回: 文件列表")
    print("    ↓")
    print("  步骤2: LLM 筛选 .txt 文件")
    print("    ↓")
    print("  步骤3: read_file('D:\\test', 'file1.txt')")
    print("    ↓")
    print("  步骤4: read_file('D:\\test', 'file2.txt')")
    print("    ↓")
    print("  步骤5: read_file('D:\\test', 'file3.txt')")
    print("    ↓")
    print("  步骤6: LLM 合并所有内容")
    print("    ↓")
    print("  步骤7: create_file('D:\\test', 'merged.txt', '合并后的内容')")
    print("    ↓")
    print("  步骤8: LLM 确认操作完成")
    print()
    print("关键点：")
    print("- 多次调用 read_file 处理不同文件")
    print("- LLM 维护中间状态")
    print("- 最终合并所有结果")
    print()

def example_4_conditional_chain():
    """示例4：条件分支链"""
    print("=" * 60)
    print("示例4：条件分支链")
    print("=" * 60)
    print()
    print("场景：根据文件类型执行不同操作")
    print()
    print("用户输入：")
    print("  '列出 D:\\test 目录的文件，如果是 .txt 文件就读取内容，如果是 .py 文件就统计行数'")
    print()
    print("预期执行流程：")
    print("  步骤1: list_files('D:\\test')")
    print("    ↓")
    print("  返回: 文件列表")
    print("    ↓")
    print("  步骤2: LLM 分析文件类型")
    print("    ↓")
    print("  步骤3: 根据文件类型选择不同工具")
    print("    - .txt 文件: read_file()")
    print("    - .py 文件: read_file() + 分析行数")
    print("    ↓")
    print("  步骤4: LLM 生成分类报告")
    print()
    print("关键点：")
    print("- LLM 根据中间结果动态选择工具")
    print("- 实现条件分支逻辑")
    print("- 灵活处理不同情况")
    print()

def example_5_error_handling():
    """示例5：错误处理链"""
    print("=" * 60)
    print("示例5：错误处理链")
    print("=" * 60)
    print()
    print("场景：处理可能失败的操作")
    print()
    print("用户输入：")
    print("  '尝试读取 D:\\test\\config.txt，如果不存在就创建一个默认配置文件'")
    print()
    print("预期执行流程：")
    print("  步骤1: read_file('D:\\test', 'config.txt')")
    print("    ↓")
    print("  可能的结果:")
    print("    - 成功: 返回文件内容")
    print("    - 失败: 返回错误信息")
    print("    ↓")
    print("  步骤2: LLM 判断结果")
    print("    - 如果成功: 显示配置内容")
    print("    - 如果失败: 创建默认配置")
    print("    ↓")
    print("  步骤3: 根据判断执行相应操作")
    print("    - 成功: 总结配置")
    print("    - 失败: create_file('D:\\test', 'config.txt', '默认配置')")
    print("    ↓")
    print("  步骤4: LLM 确认最终状态")
    print()
    print("关键点：")
    print("- 优雅处理工具执行失败")
    print("- 根据错误信息调整策略")
    print("- 实现容错机制")
    print()

def main():
    print("\n")
    print("*" * 60)
    print("链式工具调用示例")
    print("*" * 60)
    print()
    
    examples = [
        ("1", "文件分析链", example_1_file_analysis),
        ("2", "网页保存链", example_2_webpage_save),
        ("3", "多文件处理链", example_3_multi_file_processing),
        ("4", "条件分支链", example_4_conditional_chain),
        ("5", "错误处理链", example_5_error_handling),
    ]
    
    while True:
        print("\n请选择示例：")
        for num, name, _ in examples:
            print(f"{num}. {name}")
        print("6. 退出")
        print()
        
        choice = input("请输入选项 (1-6): ").strip()
        
        if choice == "1":
            example_1_file_analysis()
        elif choice == "2":
            example_2_webpage_save()
        elif choice == "3":
            example_3_multi_file_processing()
        elif choice == "4":
            example_4_conditional_chain()
        elif choice == "5":
            example_5_error_handling()
        elif choice == "6":
            print("\n退出示例")
            break
        else:
            print("\n无效选项，请重新选择")
        
        print("\n按 Enter 返回主菜单...")
        input()

if __name__ == "__main__":
    main()
