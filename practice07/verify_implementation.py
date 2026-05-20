#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
验证注意事项的实现
"""

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from tool_client import parse_llm_response, extract_json_from_markdown, ChainedCallContext

def main():
    print("=" * 60)
    print("验证注意事项的实现")
    print("=" * 60)
    
    # 1. 验证 JSON 解析（支持 markdown 代码块）
    print("\n(1) JSON 解析 - 支持 markdown 代码块")
    print("-" * 40)
    
    # 测试 markdown 代码块
    md_content = "```json\n{\"done\": true, \"answer\": \"任务完成\"}\n```"
    extracted = extract_json_from_markdown(md_content)
    print("Markdown 输入: %s" % repr(md_content[:40]))
    print("提取结果: %s" % extracted)
    
    # 测试 parse_llm_response
    result = parse_llm_response(md_content)
    print("解析结果: %s" % result)
    assert result and result.get("type") == "direct_answer"
    print("[PASS] Markdown JSON 解析成功")
    
    # 2. 验证响应格式支持
    print("\n(2) 响应格式支持")
    print("-" * 40)
    
    # 格式1: 新格式 {"done": true, "answer": "..."}
    result1 = parse_llm_response({"done": True, "answer": "test"})
    print("新格式 (done=true): %s" % result1.get("type"))
    assert result1.get("type") == "direct_answer"
    
    # 格式2: 新格式 {"done": false, "tool_call": {...}}
    result2 = parse_llm_response({
        "done": False,
        "tool_call": {"name": "test", "arguments": {}}
    })
    print("新格式 (done=false): %s" % result2.get("type"))
    assert result2.get("type") == "tool_call"
    
    # 格式3: OpenAI tool_calls
    result3 = parse_llm_response({
        "choices": [{"message": {"tool_calls": [{"function": {"name": "test"}}]}}]
    })
    print("OpenAI tool_calls: %s" % result3.get("type"))
    assert result3.get("type") == "tool_call"
    
    # 格式4: 旧格式 {"tool_name": "..."}
    result4 = parse_llm_response({"tool_name": "test", "arguments": {}})
    print("旧格式: %s" % result4.get("type"))
    assert result4.get("type") == "tool_call"
    
    print("[PASS] 所有响应格式支持正常")
    
    # 3. 验证错误处理
    print("\n(3) 错误处理")
    print("-" * 40)
    
    # None 输入
    result_none = parse_llm_response(None)
    print("None 输入: %s" % result_none)
    assert result_none is None
    
    # 无效 JSON
    result_invalid = parse_llm_response("{invalid")
    print("无效 JSON: %s" % result_invalid.get("type"))
    assert result_invalid.get("type") == "direct_answer"
    
    # 无法识别的格式
    result_unknown = parse_llm_response({"unknown": "value"})
    print("未知格式: %s" % result_unknown)
    assert result_unknown is None
    
    print("[PASS] 错误处理正常")
    
    # 4. 验证防止无限循环
    print("\n(4) 防止无限循环 (max_iterations)")
    print("-" * 40)
    
    context = ChainedCallContext(max_iterations=3)
    context.start()
    
    # 模拟迭代
    for i in range(5):  # 尝试5次，但应该最多3次
        if context.is_exhausted():
            print("第 %d 次: 已耗尽，停止" % (i + 1))
            break
        context.add_step("step_%d" % i, {}, '{"status": "success"}')
        print("第 %d 次: 已执行" % (i + 1))
    
    print("总迭代次数: %d/%d" % (context.current_iteration, context.max_iterations))
    assert context.current_iteration == 3
    assert context.is_exhausted()
    
    print("[PASS] 最大迭代次数限制正常")
    
    print("\n" + "=" * 60)
    print("所有验证通过!")
    print("=" * 60)

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("\n[FAIL] 验证失败: %s" % str(e))
        import traceback
        traceback.print_exc()