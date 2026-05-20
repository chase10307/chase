#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试文件搜索链式调用功能
模拟用户请求："请查找 practice06 目录下所有包含'def'关键词的文件，并总结这些文件的主要内容"
"""

import os
import sys
import json

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from tool_client import (
    ChainedCallContext,
    execute_chained_tool_call,
    grep_files,
    read_file,
    list_files
)

def test_file_search_chain():
    """测试文件搜索链式调用"""
    print("=" * 80)
    print("测试1：文件搜索链式调用")
    print("=" * 80)
    
    # 用户请求
    user_request = "请查找 practice06 目录下所有包含'def'关键词的文件，并总结这些文件的主要内容"
    print(f"\n用户请求: {user_request}")
    
    # 创建上下文
    context = ChainedCallContext(max_iterations=5)
    context.start()
    
    # 链式调用流程模拟
    print("\n" + "=" * 60)
    print("步骤1: 搜索包含 'def' 关键词的文件")
    print("=" * 60)
    
    # 第一步：搜索文件
    directory = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'practice06')
    print(f"搜索目录: {directory}")
    
    grep_result = grep_files(directory, 'def')
    print(f"搜索结果: {grep_result[:200]}...")
    
    # 添加到上下文
    context.add_step(
        tool_name="grep_files",
        arguments={"directory": directory, "keyword": "def"},
        result=grep_result
    )
    
    # 解析搜索结果
    result_data = json.loads(grep_result)
    if result_data.get('status') == 'success':
        matching_files = result_data.get('data', [])
        print(f"\n找到 {len(matching_files)} 个包含 'def' 关键词的文件:")
        for item in matching_files:
            print(f"  - {item['file_name']}")
    
    # 第二步：读取第一个匹配的文件
    if matching_files:
        print("\n" + "=" * 60)
        print("步骤2: 读取匹配文件内容")
        print("=" * 60)
        
        summaries = []
        for i, item in enumerate(matching_files[:3], 1):  # 最多读取3个文件
            file_name = item['file_name']
            print(f"\n读取文件 {i}: {file_name}")
            
            read_result = read_file(directory, file_name)
            print(f"文件内容（前200字符）: {read_result[:200]}...")
            
            # 添加到上下文
            context.add_step(
                tool_name="read_file",
                arguments={"directory": directory, "file_name": file_name},
                result=read_result
            )
            
            # 提取文件摘要
            read_data = json.loads(read_result)
            if read_data.get('status') == 'success':
                content = read_data.get('data', '')
                # 简单分析：统计函数数量
                func_count = content.count('def ')
                line_count = len(content.split('\n'))
                summaries.append({
                    "file_name": file_name,
                    "function_count": func_count,
                    "line_count": line_count,
                    "preview": content[:100] + "..." if len(content) > 100 else content
                })
    
    # 第三步：总结结果
    print("\n" + "=" * 60)
    print("步骤3: 生成总结报告")
    print("=" * 60)
    
    final_answer = "已完成文件搜索任务！\n\n"
    final_answer += "搜索目录: %s\n" % directory
    final_answer += "搜索关键词: 'def'\n"
    final_answer += "找到匹配文件: %d 个\n\n" % len(matching_files)
    final_answer += "文件分析结果:\n"
    final_answer += "-" * 40 + "\n"
    
    for summary in summaries:
        final_answer += "\n[%s]\n" % summary['file_name']
        final_answer += "   - 函数数量: %d 个\n" % summary['function_count']
        final_answer += "   - 行数: %d 行\n" % summary['line_count']
        final_answer += "   - 内容预览: %s\n" % summary['preview']
    
    final_answer += "\n总结: practice06 目录下的文件包含多个函数定义，主要是工具函数的实现。"
    
    sys.stdout.buffer.write((final_answer + "\n").encode('utf-8'))
    
    # 更新上下文状态
    context.set_variable("summary", final_answer)
    context.final_result = final_answer
    context.stop()
    
    # 输出上下文摘要
    print("\n" + "=" * 60)
    print("上下文摘要")
    print("=" * 60)
    print(context.generate_summary())
    
    return {
        "success": True,
        "final_answer": final_answer,
        "context": context
    }

if __name__ == "__main__":
    try:
        result = test_file_search_chain()
        print("\n[测试完成]")
    except Exception as e:
        print("\n[测试失败]: %s" % str(e))
        import traceback
        traceback.print_exc()