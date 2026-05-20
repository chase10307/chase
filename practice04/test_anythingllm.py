import json
from anythingllm_client import load_env, anythingllm_query

if __name__ == "__main__":
    print("测试AnythingLLM查询功能")
    print("=" * 60)
    
    # 加载环境变量
    env_vars = load_env()
    print("环境变量加载成功")
    print(f"ANYTHINGLLM_API_KEY: {env_vars['ANYTHINGLLM_API_KEY']}")
    print(f"ANYTHINGLLM_WORKSPACE_SLUG: {env_vars['ANYTHINGLLM_WORKSPACE_SLUG']}")
    print("=" * 60)
    
    # 测试查询
    test_message = "你好，AnythingLLM！"
    print(f"测试查询: {test_message}")
    
    response = anythingllm_query(test_message, env_vars)
    
    print("\n响应结果:")
    try:
        print(json.dumps(response, indent=2, ensure_ascii=False))
    except UnicodeEncodeError:
        # 处理编码问题，替换无法编码的字符
        response_str = json.dumps(response, indent=2, ensure_ascii=True)
        print(response_str)
    print("=" * 60)
    
    # 测试中文查询
    test_message_chinese = "什么是机器学习？"
    print(f"测试中文查询: {test_message_chinese}")
    
    response_chinese = anythingllm_query(test_message_chinese, env_vars)
    
    print("\n响应结果:")
    try:
        print(json.dumps(response_chinese, indent=2, ensure_ascii=False))
    except UnicodeEncodeError:
        # 处理编码问题，替换无法编码的字符
        response_str = json.dumps(response_chinese, indent=2, ensure_ascii=True)
        print(response_str)
    print("=" * 60)
    
    print("测试完成！")
