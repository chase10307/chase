#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试多文件操作链式调用功能
模拟用户请求："读取 practice07\1.txt 和 practice07\2.txt 两个文件，
文件内容的都是正整数，把两个数相加的和写入 result.txt 文件。"
"""

import os
import sys
import json

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from tool_client import (
    ChainedCallContext,
    read_file,
    create_file
)

def test_multi_file_operation():
    """测试多文件操作链式调用"""
    print("=" * 80)
    print("测试2：多文件操作链式调用")
    print("=" * 80)
    
    # 用户请求
    user_request = "读取 practice07\\1.txt 和 practice07\\2.txt 两个文件，文件内容的都是正整数，把两个数相加的和写入 result.txt 文件。"
    print("\n用户请求: %s" % user_request)
    
    # 创建上下文
    context = ChainedCallContext(max_iterations=5)
    context.start()
    
    # 链式调用流程模拟
    directory = os.path.dirname(os.path.abspath(__file__))
    
    print("\n" + "=" * 60)
    print("步骤1: 读取第一个文件 1.txt")
    print("=" * 60)
    
    # 第一步：读取第一个文件
    result1 = read_file(directory, "1.txt")
    print("读取结果: %s" % result1[:100])
    
    # 添加到上下文
    context.add_step(
        tool_name="read_file",
        arguments={"directory": directory, "file_name": "1.txt"},
        result=result1
    )
    
    # 解析第一个数字
    data1 = json.loads(result1)
    if data1.get('status') == 'success':
        num1 = int(data1.get('data', '').strip())
        print("第一个数字: %d" % num1)
        context.set_variable("num1", num1)
    else:
        print("读取失败: %s" % data1.get('message'))
        return {"success": False, "error": "读取第一个文件失败"}
    
    print("\n" + "=" * 60)
    print("步骤2: 读取第二个文件 2.txt")
    print("=" * 60)
    
    # 第二步：读取第二个文件
    result2 = read_file(directory, "2.txt")
    print("读取结果: %s" % result2[:100])
    
    # 添加到上下文
    context.add_step(
        tool_name="read_file",
        arguments={"directory": directory, "file_name": "2.txt"},
        result=result2
    )
    
    # 解析第二个数字
    data2 = json.loads(result2)
    if data2.get('status') == 'success':
        num2 = int(data2.get('data', '').strip())
        print("第二个数字: %d" % num2)
        context.set_variable("num2", num2)
    else:
        print("读取失败: %s" % data2.get('message'))
        return {"success": False, "error": "读取第二个文件失败"}
    
    # 第三步：计算并写入结果
    print("\n" + "=" * 60)
    print("步骤3: 计算总和并写入 result.txt")
    print("=" * 60)
    
    total = num1 + num2
    print("计算结果: %d + %d = %d" % (num1, num2, total))
    
    # 写入结果文件
    create_result = create_file(directory, "result.txt", str(total))
    print("写入结果: %s" % create_result[:100])
    
    # 添加到上下文
    context.add_step(
        tool_name="create_file",
        arguments={"directory": directory, "file_name": "result.txt", "content": str(total)},
        result=create_result
    )
    
    # 验证写入
    verify_result = read_file(directory, "result.txt")
    verify_data = json.loads(verify_result)
    if verify_data.get('status') == 'success':
        written_content = verify_data.get('data', '').strip()
        print("验证结果文件内容: %s" % written_content)
        if written_content == str(total):
            print("验证成功！")
        else:
            print("验证失败！")
    
    # 生成最终回答
    final_answer = "多文件操作任务完成！\n\n"
    final_answer += "操作步骤:\n"
    final_answer += "1. 读取 1.txt: %d\n" % num1
    final_answer += "2. 读取 2.txt: %d\n" % num2
    final_answer += "3. 计算总和: %d + %d = %d\n" % (num1, num2, total)
    final_answer += "4. 写入 result.txt: %d\n\n" % total
    final_answer += "结果文件已创建: %s\\result.txt" % directory
    
    print("\n" + "=" * 60)
    print("最终回答")
    print("=" * 60)
    sys.stdout.buffer.write((final_answer + "\n").encode('utf-8'))
    
    # 更新上下文状态
    context.set_variable("total", total)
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
        "num1": num1,
        "num2": num2,
        "total": total
    }

if __name__ == "__main__":
    try:
        result = test_multi_file_operation()
        if result.get('success'):
            print("\n[测试成功]")
            print("num1 = %d, num2 = %d, total = %d" % (result['num1'], result['num2'], result['total']))
        else:
            print("\n[测试失败]: %s" % result.get('error'))
    except Exception as e:
        print("\n[测试失败]: %s" % str(e))
        import traceback
        traceback.print_exc()