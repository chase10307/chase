import os
import sys
import json

# 添加父目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from tool_client import load_env, list_available_skills, load_skill_content, call_llm

def test_notice_skill():
    # 加载环境变量
    load_env()

    print("=" * 60)
    print("测试1：不告知部门，撰写五一节放假通知")
    print("=" * 60)

    # 1. 获取技能列表
    print("\n[步骤1] 获取可用技能列表...")
    skills_result = list_available_skills()
    skills_data = json.loads(skills_result)
    print(f"可用技能数量: {len(skills_data.get('data', []))}")
    for skill in skills_data.get('data', []):
        print(f"  - {skill['name']}: {skill['description']}")

    # 2. 加载通知撰写技能
    print("\n[步骤2] 加载'通知撰写技能'内容...")
    skill_content_result = load_skill_content("通知撰写技能")
    skill_content_data = json.loads(skill_content_result)
    print(f"技能状态: {skill_content_data.get('status')}")
    if skill_content_data.get('status') == 'success':
        print(f"技能内容预览:\n{skill_content_data['data']['content'][:200]}...")

    # 3. 模拟用户请求（不告知部门）
    print("\n[步骤3] 模拟用户请求：撰写关于五一节放假的通知")
    user_request = "撰写关于五一节放假的通知"

    # 4. 构建系统提示词（包含技能内容）
    system_prompt = f"""你是一个专业的通知撰写助手。请根据以下技能要求撰写通知：

技能内容：
{skill_content_data['data']['content']}

用户请求：{user_request}

请撰写符合技能要求的通知。"""

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_request}
    ]

    print("\n[步骤4] 调用LLM生成通知...")
    response = call_llm(messages)
    if response and isinstance(response, dict):
        content = response.get('choices', [{}])[0].get('message', {}).get('content', '')
        print(f"\n[结果] LLM生成的通知:\n{content}")

        # 验证结果
        print("\n[验证] 检查输出是否以'XX部通知'开头...")
        if content.strip().startswith("XX部通知"):
            print("✅ 测试1通过！通知以'XX部通知'开头")
        elif content.strip().startswith("通知"):
            print("❌ 测试1失败！通知以'通知'开头（不符合要求）")
        else:
            first_line = content.strip().split('\n')[0]
            print(f"⚠️ 通知标题为: {first_line}")
    else:
        print(f"❌ LLM调用失败: {response}")

    print("\n")
    print("=" * 60)
    print("测试2：告知部门为'销售部'，撰写五一节放假通知")
    print("=" * 60)

    # 模拟用户请求（告知部门）
    print("\n[步骤1] 模拟用户请求：我是销售部，撰写关于五一节放假的通知")
    user_request_2 = "我是销售部，撰写关于五一节放假的通知"

    # 构建系统提示词
    system_prompt_2 = f"""你是一个专业的通知撰写助手。请根据以下技能要求撰写通知：

技能内容：
{skill_content_data['data']['content']}

用户请求：{user_request_2}

请撰写符合技能要求的通知。"""

    messages_2 = [
        {"role": "system", "content": system_prompt_2},
        {"role": "user", "content": user_request_2}
    ]

    print("\n[步骤2] 调用LLM生成通知...")
    response_2 = call_llm(messages_2)
    if response_2 and isinstance(response_2, dict):
        content_2 = response_2.get('choices', [{}])[0].get('message', {}).get('content', '')
        print(f"\n[结果] LLM生成的通知:\n{content_2}")

        # 验证结果
        print("\n[验证] 检查输出是否以'销售部通知'开头...")
        if content_2.strip().startswith("销售部通知"):
            print("✅ 测试2通过！通知以'销售部通知'开头")
        elif content_2.strip().startswith("通知"):
            print("❌ 测试2失败！通知以'通知'开头（不符合要求）")
        else:
            first_line = content_2.strip().split('\n')[0]
            print(f"⚠️ 通知标题为: {first_line}")
    else:
        print(f"❌ LLM调用失败: {response_2}")

if __name__ == "__main__":
    test_notice_skill()
