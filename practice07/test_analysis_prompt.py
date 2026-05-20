import json
import sys
import os

# 添加路径
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from practice07.tool_client import (
    build_analysis_prompt,
    ChainedCallContext
)

def test_build_analysis_prompt():
    """测试分析提示词构建函数"""
    print("=== Test build_analysis_prompt Function ===")
    
    # 创建上下文
    context = ChainedCallContext(max_iterations=5)
    
    # 创建消息历史
    messages = [
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "请帮我撰写一份五一节放假通知"}
    ]
    
    # 添加一些调用历史
    context.add_call(
        "list_available_skills",
        {},
        '{"status": "success", "data": [{"name": "通知撰写技能", "description": "撰写通知"}]}'
    )
    
    context.add_call(
        "load_skill_content",
        {"skill_name": "通知撰写技能"},
        '{"status": "success", "data": {"name": "通知撰写技能", "content": "通知格式要求..."}}'
    )
    
    # 设置一些变量
    context.set_variable("available_skills", [{"name": "通知撰写技能"}])
    context.set_variable("current_skill_content", "通知格式要求...")
    
    # 构建提示词
    prompt = build_analysis_prompt(messages, context)
    
    print("\n[Generated Analysis Prompt]")
    print("-" * 80)
    print(prompt)
    print("-" * 80)
    
    # 验证提示词内容
    print("\n[Validation Check]")
    
    # 1. 检查用户原始请求
    assert "用户原始请求" in prompt, "缺少用户原始请求部分"
    assert "请帮我撰写一份五一节放假通知" in prompt, "用户请求内容未包含"
    print("[OK] 用户原始请求已包含")
    
    # 2. 检查工具调用历史
    assert "已执行的工具调用历史" in prompt, "缺少工具调用历史部分"
    assert "list_available_skills" in prompt, "工具名称未包含"
    assert "load_skill_content" in prompt, "工具名称未包含"
    print("[OK] 工具调用历史已包含")
    
    # 3. 检查决策规则
    assert "决策规则说明" in prompt, "缺少决策规则部分"
    assert "完成任务" in prompt, "决策选项未包含"
    assert "继续调用工具" in prompt, "决策选项未包含"
    assert "终止并总结" in prompt, "决策选项未包含"
    print("[OK] 决策规则说明已包含")
    
    # 4. 检查JSON输出格式要求
    assert "输出格式要求" in prompt, "缺少输出格式要求部分"
    assert '"decision":' in prompt, "JSON格式要求未包含decision字段"
    assert '"tool_name":' in prompt, "JSON格式要求未包含tool_name字段"
    assert '"arguments":' in prompt, "JSON格式要求未包含arguments字段"
    assert '"reason":' in prompt, "JSON格式要求未包含reason字段"
    assert '"summary":' in prompt, "JSON格式要求未包含summary字段"
    print("[OK] JSON输出格式要求已包含")
    
    # 5. 检查迭代信息
    assert "当前迭代: 0" in prompt, "迭代信息未包含"
    assert "最大迭代: 5" in prompt, "最大迭代次数未包含"
    assert "已执行工具: 2 个" in prompt, "已执行工具数量未包含"
    print("[OK] 迭代信息已包含")
    
    # 6. 检查上下文变量
    assert "当前上下文变量" in prompt, "缺少上下文变量部分"
    assert "available_skills" in prompt, "变量名未包含"
    assert "current_skill_content" in prompt, "变量名未包含"
    print("[OK] 上下文变量已包含")
    
    print("\n" + "="*60)
    print("All validation checks passed!")
    print("="*60)
    
    # 输出提示词长度信息
    print(f"\n提示词总长度: {len(prompt)} 字符")
    print(f"提示词行数: {prompt.count('\\n') + 1} 行")

if __name__ == "__main__":
    test_build_analysis_prompt()
