import json
import sys
import os

# 添加路径
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from practice07.tool_client import (
    parse_llm_response,
    ChainedCallContext
)

def test_markdown_code_block():
    """测试1：处理markdown代码块标记"""
    print("=== Test 1: Markdown Code Block Handling ===")
    
    # 测试带markdown代码块的响应
    markdown_response = """```json
{"done": true, "answer": "这是测试回答"}
```"""
    
    parsed = parse_llm_response(markdown_response)
    assert parsed is not None, "解析失败"
    assert parsed['done'] == True, "done应该为True"
    assert parsed['answer'] == "这是测试回答", "answer内容不匹配"
    print("[OK] Markdown代码块解析成功")
    
    # 测试带json标记的代码块
    markdown_with_json = """```json
{"done": false, "tool_call": {"name": "list_directory", "arguments": {}}}
```"""
    
    parsed = parse_llm_response(markdown_with_json)
    assert parsed is not None, "解析失败"
    assert parsed['done'] == False, "done应该为False"
    assert len(parsed['tool_calls']) == 1, "应该有一个工具调用"
    assert parsed['tool_calls'][0]['function']['name'] == "list_directory", "工具名称不匹配"
    print("[OK] 带json标记的代码块解析成功")

def test_response_formats():
    """测试2：支持多种响应格式"""
    print("\n=== Test 2: Response Format Support ===")
    
    # 测试OpenAI标准格式（tool_calls）
    openai_format = {
        "choices": [{
            "message": {
                "content": None,
                "tool_calls": [{
                    "id": "call_123",
                    "type": "function",
                    "function": {
                        "name": "read_file",
                        "arguments": {"path": "/test.txt"}
                    }
                }]
            }
        }]
    }
    
    parsed = parse_llm_response(openai_format)
    assert parsed['done'] == False, "done应该为False"
    assert len(parsed['tool_calls']) == 1, "应该有一个工具调用"
    print("[OK] OpenAI tool_calls格式解析成功")
    
    # 测试OpenAI格式（带content）
    openai_content = {
        "choices": [{
            "message": {
                "content": "直接回答用户的问题"
            }
        }]
    }
    
    parsed = parse_llm_response(openai_content)
    assert parsed['done'] == True, "done应该为True"
    assert parsed['answer'] == "直接回答用户的问题", "answer内容不匹配"
    print("[OK] OpenAI content格式解析成功")
    
    # 测试自定义JSON格式（完成任务）
    custom_done = {"done": true, "answer": "任务完成"}
    parsed = parse_llm_response(custom_done)
    assert parsed['done'] == True, "done应该为True"
    assert parsed['answer'] == "任务完成", "answer内容不匹配"
    print("[OK] 自定义JSON完成格式解析成功")
    
    # 测试自定义JSON格式（调用工具）
    custom_tool = {"done": false, "tool_call": {"name": "list_files", "arguments": {}}}
    parsed = parse_llm_response(custom_tool)
    assert parsed['done'] == False, "done应该为False"
    assert len(parsed['tool_calls']) == 1, "应该有一个工具调用"
    print("[OK] 自定义JSON工具调用格式解析成功")

def test_error_handling():
    """测试3：错误处理"""
    print("\n=== Test 3: Error Handling ===")
    
    # 测试None响应
    parsed = parse_llm_response(None)
    assert parsed is None, "None响应应该返回None"
    print("[OK] None响应处理成功")
    
    # 测试无效JSON
    invalid_json = "这不是有效的JSON"
    parsed = parse_llm_response(invalid_json)
    assert parsed is not None, "无效JSON应该返回纯文本响应"
    assert parsed['done'] == True, "应该视为直接回答"
    assert parsed['answer'] == "这不是有效的JSON", "应该返回原文本"
    print("[OK] 无效JSON处理成功")
    
    # 测试空字符串
    empty_string = ""
    parsed = parse_llm_response(empty_string)
    assert parsed is not None, "空字符串应该返回响应"
    assert parsed['done'] == True, "应该视为直接回答"
    print("[OK] 空字符串处理成功")

def test_max_iterations():
    """测试4：防止无限循环（max_iterations）"""
    print("\n=== Test 4: Max Iterations Limit ===")
    
    # 创建上下文，设置最大迭代次数为3
    context = ChainedCallContext(max_iterations=3)
    
    # 测试迭代计数
    assert context.current_iteration == 0, "初始迭代应该为0"
    assert context.increment_iteration(), "第一次迭代应该成功"
    assert context.current_iteration == 1, "迭代应该为1"
    assert context.increment_iteration(), "第二次迭代应该成功"
    assert context.current_iteration == 2, "迭代应该为2"
    assert context.increment_iteration(), "第三次迭代应该成功"
    assert context.current_iteration == 3, "迭代应该为3"
    
    # 测试达到最大迭代次数
    assert not context.increment_iteration(), "第四次迭代应该失败"
    assert context.is_max_iterations_reached(), "应该达到最大迭代次数"
    print("[OK] 最大迭代次数限制测试成功")

def test_tool_execution_error():
    """测试5：工具执行异常处理"""
    print("\n=== Test 5: Tool Execution Error Handling ===")
    
    # 测试上下文错误处理
    context = ChainedCallContext()
    context.set_error("测试错误")
    
    assert context.error is not None, "错误应该被设置"
    assert "测试错误" in context.error, "错误信息不匹配"
    print("[OK] 错误设置测试成功")
    
    # 测试上下文完成标记
    context.mark_finished()
    assert context.finished == True, "完成标记应该为True"
    print("[OK] 完成标记测试成功")

if __name__ == "__main__":
    # 定义true和false变量
    true = True
    false = False
    
    test_markdown_code_block()
    test_response_formats()
    test_error_handling()
    test_max_iterations()
    test_tool_execution_error()
    
    print("\n" + "="*60)
    print("All edge case tests passed!")
    print("="*60)
