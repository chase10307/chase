#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试 parse_llm_response 函数的各种情况
验证注意事项的实现：
1. JSON 解析：支持 markdown 代码块
2. 响应格式：支持多种格式
3. 错误处理：处理 None、解析失败等情况
4. 防止无限循环：max_iterations 限制
"""

import os
import sys
import json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from tool_client import parse_llm_response, extract_json_from_markdown

def test_extract_json_from_markdown():
    """测试从 markdown 代码块中提取 JSON"""
    print("=" * 60)
    print("测试1: extract_json_from_markdown 函数")
    print("=" * 60)
    
    # 测试1: 标准 markdown 代码块
    content1 = '''```json
{"done": true, "answer": "任务完成"}
```'''
    result1 = extract_json_from_markdown(content1)
    print("测试1.1 - 标准 markdown:")
    print("  输入: %s" % repr(content1[:50]))
    print("  输出: %s" % result1)
    assert result1 == '{"done": true, "answer": "任务完成"}', "测试1.1 失败"
    print("  ✅ 通过")
    
    # 测试2: 无语言标记的代码块
    content2 = '''```
{"done": false, "tool_call": {"name": "test"}}
```'''
    result2 = extract_json_from_markdown(content2)
    print("\n测试1.2 - 无语言标记:")
    print("  输入: %s" % repr(content2[:50]))
    print("  输出: %s" % result2)
    assert result2 == '{"done": false, "tool_call": {"name": "test"}}', "测试1.2 失败"
    print("  ✅ 通过")
    
    # 测试3: 普通字符串（无代码块）
    content3 = '{"done": true, "answer": "直接JSON"}'
    result3 = extract_json_from_markdown(content3)
    print("\n测试1.3 - 普通字符串:")
    print("  输入: %s" % content3)
    print("  输出: %s" % result3)
    assert result3 == '{"done": true, "answer": "直接JSON"}', "测试1.3 失败"
    print("  ✅ 通过")
    
    print("\n测试1 全部通过!\n")

def test_parse_llm_response():
    """测试 parse_llm_response 函数的各种格式"""
    print("=" * 60)
    print("测试2: parse_llm_response 函数")
    print("=" * 60)
    
    # 测试1: None 输入
    print("\n测试2.1 - None 输入:")
    result = parse_llm_response(None)
    assert result is None, "应该返回 None"
    print("  结果: None")
    print("  ✅ 通过")
    
    # 测试2: 完成任务格式 - 直接 JSON
    print("\n测试2.2 - 完成任务格式（直接 JSON）:")
    response = {"done": True, "answer": "任务已完成"}
    result = parse_llm_response(response)
    assert result["type"] == "direct_answer", "类型应该是 direct_answer"
    assert result["content"] == "任务已完成", "内容不匹配"
    print("  结果: %s" % result)
    print("  ✅ 通过")
    
    # 测试3: 工具调用格式 - 直接 JSON
    print("\n测试2.3 - 工具调用格式（直接 JSON）:")
    response = {
        "done": False,
        "tool_call": {
            "name": "list_files",
            "arguments": {"directory": "./"}
        }
    }
    result = parse_llm_response(response)
    assert result["type"] == "tool_call", "类型应该是 tool_call"
    assert len(result["tool_calls"]) == 1, "应该有1个工具调用"
    assert result["tool_calls"][0]["name"] == "list_files", "工具名不匹配"
    print("  结果: %s" % result)
    print("  ✅ 通过")
    
    # 测试4: Markdown 代码块包裹的 JSON
    print("\n测试2.4 - Markdown 代码块包裹:")
    response = '''```json
{"done": true, "answer": "Markdown格式"}
```'''
    result = parse_llm_response(response)
    assert result["type"] == "direct_answer", "类型应该是 direct_answer"
    assert result["content"] == "Markdown格式", "内容不匹配"
    print("  结果: %s" % result)
    print("  ✅ 通过")
    
    # 测试5: OpenAI 标准 tool_calls 格式
    print("\n测试2.5 - OpenAI tool_calls 格式:")
    response = {
        "choices": [{
            "message": {
                "tool_calls": [{
                    "function": {
                        "name": "read_file",
                        "arguments": {"directory": "./", "file_name": "test.txt"}
                    }
                }]
            }
        }]
    }
    result = parse_llm_response(response)
    assert result["type"] == "tool_call", "类型应该是 tool_call"
    assert result["tool_calls"][0]["name"] == "read_file", "工具名不匹配"
    print("  结果: %s" % result)
    print("  ✅ 通过")
    
    # 测试6: 旧格式 {"tool_name": "...", "arguments": {...}}
    print("\n测试2.6 - 旧格式:")
    response = {
        "tool_name": "create_file",
        "arguments": {"directory": "./", "file_name": "test.txt", "content": "hello"}
    }
    result = parse_llm_response(response)
    assert result["type"] == "tool_call", "类型应该是 tool_call"
    assert result["tool_calls"][0]["name"] == "create_file", "工具名不匹配"
    print("  结果: %s" % result)
    print("  ✅ 通过")
    
    # 测试7: 非 JSON 字符串（作为直接回答）
    print("\n测试2.7 - 非 JSON 字符串:")
    response = "这是一个直接的回答，不是 JSON 格式"
    result = parse_llm_response(response)
    assert result["type"] == "direct_answer", "类型应该是 direct_answer"
    assert result["content"] == response, "内容应该保持不变"
    print("  结果: %s" % result)
    print("  ✅ 通过")
    
    # 测试8: 无效输入（字典但无 recognized 格式）
    print("\n测试2.8 - 无效格式:")
    response = {"unknown_field": "value"}
    result = parse_llm_response(response)
    assert result is None, "应该返回 None"
    print("  结果: None")
    print("  ✅ 通过")
    
    print("\n测试2 全部通过!\n")

def test_max_iterations():
    """测试最大迭代次数限制"""
    print("=" * 60)
    print("测试3: 最大迭代次数限制 (ChainedCallContext)")
    print("=" * 60)
    
    from tool_client import ChainedCallContext
    
    # 测试1: 正常情况
    print("\n测试3.1 - 正常迭代:")
    context = ChainedCallContext(max_iterations=3)
    context.start()
    
    for i in range(3):
        context.add_step(f"step_{i}", {}, '{"status": "success"}')
        print("  第 %d 步完成" % (i + 1))
    
    assert not context.is_exhausted(), "不应该耗尽"
    print("  状态: %s" % context.status)
    print("  当前迭代: %d/%d" % (context.current_iteration, context.max_iterations))
    print("  ✅ 通过")
    
    # 测试2: 超过最大迭代次数
    print("\n测试3.2 - 超过最大迭代次数:")
    context2 = ChainedCallContext(max_iterations=2)
    context2.start()
    
    for i in range(3):
        if context2.is_exhausted():
            print("  第 %d 步: 已达到最大迭代次数，停止" % (i + 1))
            break
        context2.add_step(f"step_{i}", {}, '{"status": "success"}')
        print("  第 %d 步完成" % (i + 1))
    
    assert context2.is_exhausted(), "应该耗尽"
    print("  状态: %s" % context2.status)
    print("  当前迭代: %d/%d" % (context2.current_iteration, context2.max_iterations))
    print("  ✅ 通过")
    
    print("\n测试3 全部通过!\n")

def test_error_handling():
    """测试错误处理"""
    print("=" * 60)
    print("测试4: 错误处理")
    print("=" * 60)
    
    # 测试1: JSON 解析错误
    print("\n测试4.1 - JSON 解析错误:")
    response = "{invalid json"
    result = parse_llm_response(response)
    assert result["type"] == "direct_answer", "应该作为直接回答"
    assert result["content"] == response, "内容应该保持不变"
    print("  结果: %s" % result)
    print("  ✅ 通过")
    
    # 测试2: 空字符串
    print("\n测试4.2 - 空字符串:")
    response = ""
    result = parse_llm_response(response)
    # 空字符串会作为直接回答返回
    assert result is not None, "不应该返回 None"
    print("  结果: %s" % result)
    print("  ✅ 通过")
    
    # 测试3: 复杂嵌套的 markdown
    print("\n测试4.3 - 复杂嵌套 markdown:")
    response = '''一些说明文字
```json
{
    "done": false,
    "tool_call": {
        "name": "fetch_webpage",
        "arguments": {"url": "https://example.com"}
    }
}
```
更多说明'''
    result = parse_llm_response(response)
    assert result["type"] == "tool_call", "类型应该是 tool_call"
    assert result["tool_calls"][0]["name"] == "fetch_webpage", "工具名不匹配"
    print("  结果: %s" % result)
    print("  ✅ 通过")
    
    print("\n测试4 全部通过!\n")

if __name__ == "__main__":
    try:
        print("\n" + "=" * 60)
        print("开始测试 parse_llm_response 函数")
        print("=" * 60 + "\n")
        
        test_extract_json_from_markdown()
        test_parse_llm_response()
        test_max_iterations()
        test_error_handling()
        
        print("=" * 60)
        print("所有测试通过!")
        print("=" * 60)
        
    except AssertionError as e:
        print("\n❌ 测试失败: %s" % str(e))
        import traceback
        traceback.print_exc()
    except Exception as e:
        print("\n❌ 测试异常: %s" % str(e))
        import traceback
        traceback.print_exc()