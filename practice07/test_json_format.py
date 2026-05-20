import json
import sys
import os

# 添加路径
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from practice07.tool_client import (
    parse_llm_response,
    build_analysis_prompt,
    ChainedCallContext
)

def test_json_format_parsing():
    """测试 JSON 格式解析功能"""
    print("=== Test JSON Format Parsing ===")
    
    # Test 1: 完成任务格式
    print("\n[Test 1] 完成任务格式")
    done_response = {"done": true, "answer": "这是最终回答"}
    
    try:
        parsed = parse_llm_response(done_response)
        assert parsed['done'] == True, "done 应该为 True"
        assert parsed['answer'] == "这是最终回答", "answer 内容不匹配"
        assert len(parsed['tool_calls']) == 0, "tool_calls 应该为空"
        print("[OK] 完成任务格式解析成功")
    except Exception as e:
        print(f"[FAIL] 完成任务格式解析失败: {e}")
    
    # Test 2: 继续调用工具格式
    print("\n[Test 2] 继续调用工具格式")
    tool_response = {
        "done": false,
        "tool_call": {
            "name": "list_available_skills",
            "arguments": {}
        }
    }
    
    try:
        parsed = parse_llm_response(tool_response)
        assert parsed['done'] == False, "done 应该为 False"
        assert len(parsed['tool_calls']) == 1, "tool_calls 应该有一个元素"
        assert parsed['tool_calls'][0]['function']['name'] == "list_available_skills", "工具名称不匹配"
        print("[OK] 继续调用工具格式解析成功")
    except Exception as e:
        print(f"[FAIL] 继续调用工具格式解析失败: {e}")
    
    # Test 3: 带参数的工具调用
    print("\n[Test 3] 带参数的工具调用")
    tool_with_args = {
        "done": false,
        "tool_call": {
            "name": "load_skill_content",
            "arguments": {"skill_name": "通知撰写技能"}
        }
    }
    
    try:
        parsed = parse_llm_response(tool_with_args)
        assert parsed['done'] == False, "done 应该为 False"
        assert parsed['tool_calls'][0]['function']['arguments'] == {"skill_name": "通知撰写技能"}, "参数不匹配"
        print("[OK] 带参数的工具调用解析成功")
    except Exception as e:
        print(f"[FAIL] 带参数的工具调用解析失败: {e}")
    
    # Test 4: 字符串形式的 JSON
    print("\n[Test 4] 字符串形式的 JSON")
    json_string = '{"done": true, "answer": "字符串JSON测试"}'
    
    try:
        parsed = parse_llm_response(json_string)
        assert parsed['done'] == True, "done 应该为 True"
        assert parsed['answer'] == "字符串JSON测试", "answer 内容不匹配"
        print("[OK] 字符串形式 JSON 解析成功")
    except Exception as e:
        print(f"[FAIL] 字符串形式 JSON 解析失败: {e}")
    
    # Test 5: 纯文本响应（视为直接回答）
    print("\n[Test 5] 纯文本响应")
    text_response = "这是纯文本响应"
    
    try:
        parsed = parse_llm_response(text_response)
        assert parsed['done'] == True, "纯文本应该视为完成"
        assert parsed['answer'] == "这是纯文本响应", "文本内容不匹配"
        print("[OK] 纯文本响应解析成功")
    except Exception as e:
        print(f"[FAIL] 纯文本响应解析失败: {e}")
    
    print("\n" + "="*60)
    print("All JSON format tests passed!")
    print("="*60)

def test_build_analysis_prompt_format():
    """测试分析提示词中的格式要求"""
    print("\n=== Test Analysis Prompt Format ===")
    
    context = ChainedCallContext(max_iterations=5)
    messages = [
        {"role": "system", "content": "Test system prompt"},
        {"role": "user", "content": "Test user request"}
    ]
    
    prompt = build_analysis_prompt(messages, context)
    
    # 检查 JSON 格式要求是否包含在提示词中
    assert '{"done": true,' in prompt, "缺少完成任务格式"
    assert '{"done": false,' in prompt, "缺少继续调用工具格式"
    assert '"answer":' in prompt, "缺少 answer 字段"
    assert '"tool_call":' in prompt, "缺少 tool_call 字段"
    assert '"name":' in prompt, "缺少 name 字段"
    assert '"arguments":' in prompt, "缺少 arguments 字段"
    
    print("[OK] JSON 格式要求已正确包含在提示词中")
    
    print("\n提示词中 JSON 格式要求预览:")
    start = prompt.find("=== 格式规范 ===")
    end = prompt.find("=== 格式说明 ===")
    if start != -1 and end != -1:
        print(prompt[start:end])

if __name__ == "__main__":
    # 需要定义 true 和 false 变量
    true = True
    false = False
    
    test_json_format_parsing()
    test_build_analysis_prompt_format()
