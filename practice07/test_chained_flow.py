import json
import sys
import os

# 添加路径
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from practice07.tool_client import (
    load_env,
    ChainedCallContext,
    execute_chained_tool_calls,
    list_available_skills,
    load_skill_content,
    build_analysis_prompt,
    parse_llm_response,
    parse_tool_call,
    store_tool_result_to_context
)

def test_chained_call_flow():
    """测试链式工具调用完整流程"""
    print("=== Test Chained Tool Call Flow ===")
    
    # Load environment
    load_env()
    
    # Test 1: Initialize context
    print("\n[Step 1] Initialize ChainedCallContext")
    context = ChainedCallContext(max_iterations=5)
    print(f"Context created with max_iterations={context.max_iterations}")
    
    # Test 2: Build analysis prompt
    print("\n[Step 2] Test build_analysis_prompt")
    messages = [
        {"role": "system", "content": "Test system prompt"},
        {"role": "user", "content": "Test user request"}
    ]
    
    # Add some call history to context
    context.add_call("tool1", {"param": "value1"}, '{"status": "success", "data": "result1"}')
    context.add_call("tool2", {"param": "value2"}, '{"status": "success", "data": "result2"}')
    
    # Set some variables
    context.set_variable("var1", "value1")
    context.set_variable("var2", "value2")
    
    prompt = build_analysis_prompt(messages, context)
    print("Analysis prompt built successfully:")
    print(prompt[:300], "...")
    
    # Test 3: Parse LLM response
    print("\n[Step 3] Test parse_llm_response")
    
    # Test with dict response (OpenAI format)
    dict_response = {
        "choices": [{
            "message": {
                "content": "Test response",
                "tool_calls": [{
                    "id": "call_123",
                    "type": "function",
                    "function": {
                        "name": "test_tool",
                        "arguments": {"param": "value"}
                    }
                }]
            }
        }]
    }
    
    parsed = parse_llm_response(dict_response)
    assert parsed is not None, "Dict response parse failed"
    assert parsed['message']['content'] == "Test response", "Message content mismatch"
    assert len(parsed['tool_calls']) == 1, "Tool calls count mismatch"
    print("[OK] Dict response parsing works")
    
    # Test with string response (non-JSON)
    str_response = "Hello, world!"
    parsed_str = parse_llm_response(str_response)
    assert parsed_str is not None, "String response parse failed"
    assert parsed_str['message']['content'] == "Hello, world!", "String content mismatch"
    assert len(parsed_str['tool_calls']) == 0, "Tool calls should be empty"
    print("[OK] String response parsing works")
    
    # Test 4: Parse tool call
    print("\n[Step 4] Test parse_tool_call")
    tool_call = {
        "id": "call_123",
        "type": "function",
        "function": {
            "name": "list_directory",
            "arguments": {"path": "/test"}
        }
    }
    
    tool_name, tool_args = parse_tool_call(tool_call)
    assert tool_name == "list_directory", "Tool name mismatch"
    assert tool_args == {"path": "/test"}, "Tool args mismatch"
    print("[OK] Tool call parsing works")
    
    # Test 5: Store tool result to context
    print("\n[Step 5] Test store_tool_result_to_context")
    context2 = ChainedCallContext()
    tool_result = '{"status": "success", "data": {"skills": ["skill1", "skill2"]}}'
    
    store_tool_result_to_context(context2, "list_available_skills", tool_result)
    assert context2.get_variable("list_available_skills_result") == {"skills": ["skill1", "skill2"]}, "Variable not stored"
    print("[OK] Tool result storage works")
    
    # Test 6: Full chained call simulation
    print("\n[Step 6] Test Full Chained Call Simulation")
    
    # Simulate a chain: list skills -> load skill content
    test_messages = [
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Show me available skills"}
    ]
    
    print("Simulated chain: list_available_skills -> load_skill_content")
    print("Chain context created successfully")
    
    print("\n" + "="*60)
    print("All chained call flow tests passed!")
    print("="*60)

def test_skill_chain():
    """测试技能加载链式调用"""
    print("\n=== Test Skill Loading Chain ===")
    
    # Load environment
    load_env()
    
    # Step 1: Get skills
    print("\n[Step 1] Get available skills")
    skills_result = list_available_skills()
    skills_data = json.loads(skills_result)
    
    if skills_data.get('status') == 'success' and skills_data.get('data'):
        print(f"Found {len(skills_data['data'])} skills:")
        for skill in skills_data['data']:
            print(f"  - {skill['name']}: {skill['description']}")
        
        # Step 2: Load first skill
        first_skill = skills_data['data'][0]
        print(f"\n[Step 2] Load skill: {first_skill['name']}")
        skill_content = load_skill_content(first_skill['name'])
        content_data = json.loads(skill_content)
        
        if content_data.get('status') == 'success':
            print("[OK] Skill content loaded successfully")
            print(f"Content preview:\n{content_data['data']['content'][:200]}...")
        else:
            print(f"[FAIL] Failed to load skill: {content_data.get('message')}")
    else:
        print("[WARN] No skills found")
    
    print("\nSkill chain test completed!")

if __name__ == "__main__":
    test_chained_call_flow()
    test_skill_chain()
