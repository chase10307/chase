#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试网页处理链式调用功能
模拟用户请求："访问 https://www.nsu.edu.cn/HTML/news/2024/06/article_3974.html
并总结页面内容，保存到 practice07/summary.txt"
"""

import os
import sys
import json

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from tool_client import (
    ChainedCallContext,
    fetch_webpage,
    create_file
)

def test_webpage_chain():
    """测试网页处理链式调用"""
    print("=" * 80)
    print("测试3：网页处理链式调用")
    print("=" * 80)
    
    # 用户请求
    url = "https://www.nsu.edu.cn/HTML/news/2024/06/article_3974.html"
    user_request = "访问 %s 并总结页面内容，保存到 practice07/summary.txt" % url
    print("\n用户请求: %s" % user_request)
    
    # 创建上下文
    context = ChainedCallContext(max_iterations=5)
    context.start()
    
    directory = os.path.dirname(os.path.abspath(__file__))
    
    print("\n" + "=" * 60)
    print("步骤1: 访问网页")
    print("=" * 60)
    print("URL: %s" % url)
    
    # 第一步：访问网页
    webpage_result = fetch_webpage(url)
    result_data = json.loads(webpage_result)
    
    if result_data.get('status') == 'success':
        content = result_data.get('data', '')
        content_length = len(content)
        print("网页获取成功！")
        print("内容长度: %d 字符" % content_length)
        print("内容预览（前300字符）:")
        print("-" * 40)
        preview = content[:300].replace('\n', ' ')
        # 使用缓冲区输出避免编码问题
        try:
            sys.stdout.buffer.write((preview + "\n").encode('utf-8', errors='replace'))
        except:
            print("[内容包含特殊字符，已跳过预览]")
        print("-" * 40)
        
        # 添加到上下文
        context.add_step(
            tool_name="fetch_webpage",
            arguments={"url": url},
            result=webpage_result
        )
        context.set_variable("webpage_content", content[:1000])  # 存储前1000字符
    else:
        error_msg = result_data.get('message', '未知错误')
        print("网页获取失败: %s" % error_msg)
        return {"success": False, "error": error_msg}
    
    print("\n" + "=" * 60)
    print("步骤2: 总结页面内容")
    print("=" * 60)
    
    # 第二步：总结内容（这里模拟LLM的总结功能）
    # 实际场景中，这一步会调用LLM来生成总结
    # 这里我们做一个简单的内容提取
    
    # 尝试提取标题
    title = "未知标题"
    if "<title>" in content:
        start = content.find("<title>") + 7
        end = content.find("</title>", start)
        if end > start:
            title = content[start:end].strip()
    
    # 尝试提取正文内容（去除HTML标签的简单处理）
    import re
    # 移除script和style标签
    text = re.sub(r'<(script|style).*?>.*?</\1>', '', content, flags=re.DOTALL)
    # 移除HTML标签
    text = re.sub(r'<[^>]+>', '', text)
    # 移除多余空白
    text = re.sub(r'\s+', ' ', text).strip()
    
    # 提取前500字符作为摘要
    summary = text[:500] if len(text) > 500 else text
    
    print("提取的标题: %s" % title)
    print("内容摘要（前300字符）:")
    print("-" * 40)
    try:
        sys.stdout.buffer.write((summary[:300] + "\n").encode('utf-8', errors='replace'))
    except:
        print("[内容包含特殊字符，已跳过预览]")
    print("-" * 40)
    
    context.set_variable("summary", summary)
    context.set_variable("title", title)
    
    print("\n" + "=" * 60)
    print("步骤3: 保存总结到文件")
    print("=" * 60)
    
    # 第三步：保存总结到文件
    output_content = "页面总结\n"
    output_content += "=" * 50 + "\n\n"
    output_content += "来源URL: %s\n" % url
    output_content += "页面标题: %s\n\n" % title
    output_content += "内容摘要:\n"
    output_content += "-" * 50 + "\n"
    output_content += summary
    output_content += "\n" + "-" * 50 + "\n"
    output_content += "\n总结时间: 自动生成\n"
    
    create_result = create_file(directory, "summary.txt", output_content)
    create_data = json.loads(create_result)
    
    if create_data.get('status') == 'success':
        print("文件保存成功!")
        print("文件路径: %s\\summary.txt" % directory)
        
        # 添加到上下文
        context.add_step(
            tool_name="create_file",
            arguments={"directory": directory, "file_name": "summary.txt", "content": output_content[:100] + "..."},
            result=create_result
        )
    else:
        print("文件保存失败: %s" % create_data.get('message'))
        return {"success": False, "error": create_data.get('message')}
    
    # 生成最终回答
    final_answer = "网页处理任务完成！\n\n"
    final_answer += "操作步骤:\n"
    final_answer += "1. 访问网页: %s\n" % url
    final_answer += "2. 获取内容: %d 字符\n" % content_length
    final_answer += "3. 生成总结: %d 字符\n" % len(summary)
    final_answer += "4. 保存文件: practice07/summary.txt\n\n"
    final_answer += "页面标题: %s\n" % title
    final_answer += "摘要预览: %s...\n" % summary[:100]
    
    print("\n" + "=" * 60)
    print("最终回答")
    print("=" * 60)
    sys.stdout.buffer.write((final_answer + "\n").encode('utf-8'))
    
    # 更新上下文状态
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
        "context": context,
        "title": title,
        "content_length": content_length,
        "summary_length": len(summary)
    }

if __name__ == "__main__":
    try:
        result = test_webpage_chain()
        if result.get('success'):
            print("\n[测试成功]")
            print("标题: %s" % result['title'])
            print("内容长度: %d 字符" % result['content_length'])
            print("摘要长度: %d 字符" % result['summary_length'])
        else:
            print("\n[测试失败]: %s" % result.get('error'))
    except Exception as e:
        print("\n[测试失败]: %s" % str(e))
        import traceback
        traceback.print_exc()
