import json
import sys
import os

# 添加路径
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from practice07.tool_client import (
    load_env,
    ChainedCallContext,
    execute_chained_tool_calls,
    list_files,
    read_file,
    create_file,
    fetch_webpage
)

def test_file_search_chain():
    """测试1：文件搜索链式调用"""
    print("="*60)
    print("测试1：文件搜索链式调用")
    print("="*60)
    print("用户请求：查找 practice06 目录下所有包含'def'关键词的文件，并总结这些文件的主要内容")
    print("-"*60)
    
    # 加载环境变量
    load_env()
    
    # 步骤1：列出practice06目录
    print("\n[步骤1] 列出practice06目录")
    dir_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'practice06')
    result = list_files(dir_path)
    result_data = json.loads(result)
    
    if result_data.get('status') == 'success':
        files = result_data.get('data', [])
        print(f"找到 {len(files)} 个文件")
        
        # 步骤2：查找包含'def'的Python文件
        print("\n[步骤2] 查找Python文件")
        py_files = [f for f in files if f['name'].endswith('.py')]
        print(f"Python文件列表: {[f['name'] for f in py_files]}")
        
        # 步骤3：读取每个Python文件并查找'def'关键词
        print("\n[步骤3] 读取文件并搜索'def'关键词")
        files_with_def = []
        
        for file_info in py_files:
            file_path = file_info['path']
            dir_name = os.path.dirname(file_path)
            file_name = os.path.basename(file_path)
            
            content_result = read_file(dir_name, file_name)
            content_data = json.loads(content_result)
            
            if content_data.get('status') == 'success':
                content = content_data.get('data', '')
                def_count = content.count('def ')
                if def_count > 0:
                    files_with_def.append({
                        'name': file_name,
                        'def_count': def_count
                    })
                    print(f"  {file_name}: 包含 {def_count} 个函数定义")
        
        # 步骤4：总结结果
        print("\n[步骤4] 总结结果")
        summary = f"在 practice06 目录下找到 {len(files_with_def)} 个包含'def'关键词的文件：\n"
        for f in files_with_def:
            summary += f"- {f['name']}: 包含 {f['def_count']} 个函数定义\n"
        
        print(summary)
        print("[OK] 测试1完成")
    else:
        print(f"[FAIL] 无法列出目录: {result_data.get('message')}")

def test_multi_file_operation():
    """测试2：多文件操作"""
    print("\n" + "="*60)
    print("测试2：多文件操作")
    print("="*60)
    print("用户请求：读取1.txt和2.txt两个文件，文件内容都是正整数，把两个数相加的和写入result.txt文件")
    print("-"*60)
    
    # 加载环境变量
    load_env()
    
    current_dir = os.path.dirname(__file__)
    
    # 步骤1：读取1.txt
    print("\n[步骤1] 读取1.txt")
    result1 = read_file(current_dir, '1.txt')
    data1 = json.loads(result1)
    
    if data1.get('status') != 'success':
        print(f"[FAIL] 无法读取1.txt: {data1.get('message')}")
        return
    
    num1 = int(data1.get('data', '0'))
    print(f"1.txt 内容: {num1}")
    
    # 步骤2：读取2.txt
    print("\n[步骤2] 读取2.txt")
    result2 = read_file(current_dir, '2.txt')
    data2 = json.loads(result2)
    
    if data2.get('status') != 'success':
        print(f"[FAIL] 无法读取2.txt: {data2.get('message')}")
        return
    
    num2 = int(data2.get('data', '0'))
    print(f"2.txt 内容: {num2}")
    
    # 步骤3：计算和
    print("\n[步骤3] 计算两数之和")
    total = num1 + num2
    print(f"{num1} + {num2} = {total}")
    
    # 步骤4：写入result.txt
    print("\n[步骤4] 写入result.txt")
    result = create_file(current_dir, 'result.txt', str(total))
    result_data = json.loads(result)
    
    if result_data.get('status') == 'success':
        print("result.txt 已成功创建")
        
        # 验证结果
        verify = read_file(current_dir, 'result.txt')
        verify_data = json.loads(verify)
        if verify_data.get('status') == 'success' and verify_data.get('data') == str(total):
            print(f"验证成功！result.txt 内容: {verify_data.get('data')}")
            print("[OK] 测试2完成")
        else:
            print("[FAIL] 验证失败")
    else:
        print(f"[FAIL] 无法创建result.txt: {result_data.get('message')}")

def test_webpage_processing_chain():
    """测试3：网页处理链式调用"""
    print("\n" + "="*60)
    print("测试3：网页处理链式调用")
    print("="*60)
    print("用户请求：访问网页并总结页面内容，保存到practice07/summary.txt")
    print("-"*60)
    
    # 加载环境变量
    load_env()
    
    current_dir = os.path.dirname(__file__)
    
    # 步骤1：访问网页
    print("\n[步骤1] 访问网页")
    url = "https://www.nsu.edu.cn/HTML/news/2024/06/article_3974.html"
    print(f"访问: {url}")
    
    try:
        result = fetch_webpage(url)
        result_data = json.loads(result)
        
        if result_data.get('status') == 'success':
            content = result_data.get('data', '')
            print(f"网页内容长度: {len(content)} 字符")
            
            # 步骤2：总结内容（简单提取标题和正文预览）
            print("\n[步骤2] 总结页面内容")
            
            # 简单提取信息
            summary = f"网页来源: {url}\n"
            summary += "="*50 + "\n"
            
            # 尝试提取标题
            import re
            title_match = re.search(r'<title>(.*?)</title>', content, re.IGNORECASE)
            if title_match:
                summary += f"标题: {title_match.group(1)}\n"
            
            # 提取正文预览（去除HTML标签）
            clean_content = re.sub(r'<[^>]+>', '', content)
            clean_content = clean_content.replace('\n', ' ').replace('\r', '')
            clean_content = ' '.join(clean_content.split())
            
            if len(clean_content) > 500:
                summary += f"\n内容预览:\n{clean_content[:500]}..."
            else:
                summary += f"\n内容:\n{clean_content}"
            
            # 处理无法在GBK终端显示的字符
            safe_summary = summary.encode('gbk', errors='replace').decode('gbk')
            print(safe_summary)
            
            # 步骤3：保存到文件
            print("\n[步骤3] 保存到summary.txt")
            save_result = create_file(current_dir, 'summary.txt', summary)
            save_data = json.loads(save_result)
            
            if save_data.get('status') == 'success':
                print("summary.txt 已成功创建")
                print("[OK] 测试3完成")
            else:
                print(f"[FAIL] 无法保存文件: {save_data.get('message')}")
        else:
            print(f"[FAIL] 无法访问网页: {result_data.get('message')}")
    
    except Exception as e:
        print(f"[FAIL] 网页访问异常: {e}")

if __name__ == "__main__":
    test_file_search_chain()
    test_multi_file_operation()
    test_webpage_processing_chain()
    
    print("\n" + "="*60)
    print("所有测试完成！")
    print("="*60)
