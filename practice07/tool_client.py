import os
import json
import http.client
import ssl
from urllib.parse import urlparse
import sys
import stat
import time
import subprocess

# 读取.env文件
def load_env():
    env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
    if not os.path.exists(env_path):
        print(f"错误：{env_path} 文件不存在，请从 env.example 复制并填写正确参数")
        exit(1)
    
    with open(env_path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#'):
                try:
                    key, value = line.split('=', 1)
                    os.environ[key] = value
                except:
                    pass

# 工具函数1：列出某个目录下的文件（包括基本属性、大小等信息）
def list_files(directory):
    try:
        files = []
        for item in os.listdir(directory):
            item_path = os.path.join(directory, item)
            stat_info = os.stat(item_path)
            files.append({
                "name": item,
                "path": item_path,
                "size": stat_info.st_size,
                "mode": stat.filemode(stat_info.st_mode),
                "mtime": stat_info.st_mtime
            })
        return json.dumps({"status": "success", "data": files}, ensure_ascii=False, indent=2)
    except Exception as e:
        return json.dumps({"status": "error", "message": str(e)}, ensure_ascii=False)

# 工具函数2：修改某个目录下某个文件的名字
def rename_file(directory, old_name, new_name):
    try:
        old_path = os.path.join(directory, old_name)
        new_path = os.path.join(directory, new_name)
        os.rename(old_path, new_path)
        return json.dumps({"status": "success", "message": f"文件已重命名为 {new_name}"}, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"status": "error", "message": str(e)}, ensure_ascii=False)

# 工具函数3：删除某个目录下的某个文件
def delete_file(directory, file_name):
    try:
        file_path = os.path.join(directory, file_name)
        os.remove(file_path)
        return json.dumps({"status": "success", "message": "文件已删除"}, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"status": "error", "message": str(e)}, ensure_ascii=False)

# 工具函数4：在某个目录下新建1个文件，并且写入内容
def create_file(directory, file_name, content):
    try:
        file_path = os.path.join(directory, file_name)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return json.dumps({"status": "success", "message": "文件已创建"}, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"status": "error", "message": str(e)}, ensure_ascii=False)

# 工具函数5：在目录中搜索包含指定关键词的文件
def grep_files(directory, keyword):
    try:
        results = []
        for item in os.listdir(directory):
            item_path = os.path.join(directory, item)
            if os.path.isfile(item_path):
                try:
                    with open(item_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                        if keyword in content:
                            # 找到匹配，记录文件名和匹配的行数
                            lines = content.split('\n')
                            matching_lines = []
                            for i, line in enumerate(lines, 1):
                                if keyword in line:
                                    matching_lines.append({"line": i, "content": line.strip()})
                            results.append({
                                "file_name": item,
                                "file_path": item_path,
                                "matching_lines": matching_lines[:5]  # 最多返回5行
                            })
                except Exception:
                    continue
        
        return json.dumps({"status": "success", "data": results}, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"status": "error", "message": str(e)}, ensure_ascii=False)

# 工具函数6：读取某个目录下的某个文件的内容
def read_file(directory, file_name):
    try:
        file_path = os.path.join(directory, file_name)
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        return json.dumps({"status": "success", "data": content}, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"status": "error", "message": str(e)}, ensure_ascii=False)

# 工具函数6：访问网页并返回内容
def fetch_webpage(url):
    try:
        url = url.strip('`')
        parsed_url = urlparse(url)
        host = parsed_url.netloc
        from urllib.parse import quote
        path = parsed_url.path if parsed_url.path else '/'
        path = quote(path, safe='/')
        if parsed_url.query:
            path += '?' + quote(parsed_url.query, safe='=&%+')
        protocol = parsed_url.scheme
        
        if protocol == 'https':
            context = ssl.create_default_context()
            context.check_hostname = False
            context.verify_mode = ssl.CERT_NONE
            conn = http.client.HTTPSConnection(host, context=context)
        else:
            conn = http.client.HTTPConnection(host)
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        conn.request('GET', path, headers=headers)
        response = conn.getresponse()
        content = response.read().decode('utf-8', errors='replace')
        
        max_content_length = 100000
        if len(content) > max_content_length:
            content = content[:max_content_length] + "\n... (内容已截断)"
        
        return json.dumps({"status": "success", "data": content}, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"status": "error", "message": str(e)}, ensure_ascii=False)

# 工具函数7：搜索聊天历史
def search_chat_history(query):
    try:
        log_path = os.getenv('LOG_PATH', os.path.join(os.path.dirname(os.path.dirname(__file__)), 'log.txt'))
        if not os.path.exists(log_path):
            return json.dumps({"status": "error", "message": "聊天历史文件不存在"}, ensure_ascii=False)
        
        with open(log_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        search_prompt = f"用户查询: {query}\n\n聊天历史记录:\n{content}\n\n请根据聊天历史回答用户的问题，重点关注与查询相关的信息。"
        
        return json.dumps({"status": "success", "data": search_prompt}, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"status": "error", "message": str(e)}, ensure_ascii=False)

# 工具函数8：访问AnythingLLM文档仓库
def anythingllm_query(message):
    try:
        api_key = os.getenv('ANYTHINGLLM_API_KEY')
        workspace_slug = os.getenv('ANYTHINGLLM_WORKSPACE_SLUG')
        
        if not api_key or not workspace_slug:
            return json.dumps({"status": "error", "message": "请在.env文件中配置ANYTHINGLLM_API_KEY和ANYTHINGLLM_WORKSPACE_SLUG"}, ensure_ascii=False)
        
        url = f"http://localhost:3001/api/v1/workspace/{workspace_slug}/chat"
        payload = json.dumps({"message": message})
        
        curl_command = [
            "curl", "-X", "POST", url,
            "-H", f"Authorization: Bearer {api_key}",
            "-H", "Content-Type: application/json",
            "-d", payload
        ]
        
        timeout_sec = int(os.getenv('ANYTHINGLLM_TIMEOUT', '300'))
        result = subprocess.run(
            curl_command,
            capture_output=True,
            text=True,
            encoding='utf-8',
            timeout=timeout_sec
        )
        
        if result.returncode != 0:
            return json.dumps({"status": "error", "message": f"curl命令执行失败: {result.stderr}"}, ensure_ascii=False)
        
        try:
            response_data = json.loads(result.stdout)
            return json.dumps({"status": "success", "data": response_data}, ensure_ascii=False)
        except json.JSONDecodeError:
            return json.dumps({"status": "error", "message": f"响应解析失败: {result.stdout}"}, ensure_ascii=False)
    except subprocess.TimeoutExpired:
        timeout_sec = int(os.getenv('ANYTHINGLLM_TIMEOUT', '300'))
        return json.dumps({
            "status": "error", 
            "message": f"请求超时（{timeout_sec}秒），请检查 AnythingLLM 服务是否正常运行"
        }, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"status": "error", "message": str(e)}, ensure_ascii=False)

# 工具函数9：读取技能列表
def list_available_skills():
    try:
        project_root = os.path.dirname(os.path.dirname(__file__))
        skills_dir = os.path.join(project_root, '.agents', 'skills')

        if not os.path.exists(skills_dir):
            return json.dumps({"status": "success", "data": [], "message": "技能目录不存在"}, ensure_ascii=False)

        skills = []

        for item in os.listdir(skills_dir):
            item_path = os.path.join(skills_dir, item)

            if os.path.isdir(item_path):
                skill_file = os.path.join(item_path, 'SKILL.md')

                if os.path.exists(skill_file):
                    try:
                        with open(skill_file, 'r', encoding='utf-8') as f:
                            content = f.read()

                        lines = content.split('\n')
                        in_front_matter = False
                        front_matter_lines = []

                        for line in lines:
                            if line.strip() == '---':
                                if in_front_matter:
                                    break
                                else:
                                    in_front_matter = True
                            elif in_front_matter:
                                front_matter_lines.append(line)

                        name = ""
                        description = ""

                        for line in front_matter_lines:
                            line = line.strip()
                            if line.startswith('name:'):
                                name = line[5:].strip().strip('"').strip("'")
                            elif line.startswith('description:'):
                                description = line[12:].strip().strip('"').strip("'")

                        if name:
                            skills.append({
                                "name": name,
                                "description": description,
                                "directory": item,
                                "path": item_path
                            })
                    except Exception as e:
                        continue

        return json.dumps({"status": "success", "data": skills}, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"status": "error", "message": str(e)}, ensure_ascii=False)

# 工具函数10：加载技能正文内容
def load_skill_content(skill_name):
    try:
        project_root = os.path.dirname(os.path.dirname(__file__))
        skills_dir = os.path.join(project_root, '.agents', 'skills')

        if not os.path.exists(skills_dir):
            return json.dumps({"status": "error", "message": "技能目录不存在"}, ensure_ascii=False)

        for item in os.listdir(skills_dir):
            item_path = os.path.join(skills_dir, item)

            if os.path.isdir(item_path):
                skill_file = os.path.join(item_path, 'SKILL.md')

                if os.path.exists(skill_file):
                    try:
                        with open(skill_file, 'r', encoding='utf-8') as f:
                            content = f.read()

                        lines = content.split('\n')
                        in_front_matter = False
                        front_matter_lines = []
                        skill_name_in_file = ""

                        for line in lines:
                            if line.strip() == '---':
                                if in_front_matter:
                                    break
                                else:
                                    in_front_matter = True
                            elif in_front_matter:
                                front_matter_lines.append(line)

                        for line in front_matter_lines:
                            line = line.strip()
                            if line.startswith('name:'):
                                skill_name_in_file = line[5:].strip().strip('"').strip("'")
                                break

                        if skill_name_in_file == skill_name:
                            content_lines = content.split('\n')
                            body_start = 0
                            front_matter_count = 0

                            for i, line in enumerate(content_lines):
                                if line.strip() == '---':
                                    front_matter_count += 1
                                    if front_matter_count == 2:
                                        body_start = i + 1
                                        break

                            body_content = '\n'.join(content_lines[body_start:]).strip()

                            return json.dumps({
                                "status": "success",
                                "data": {
                                    "name": skill_name,
                                    "content": body_content,
                                    "path": skill_file
                                }
                            }, ensure_ascii=False)
                    except Exception as e:
                        continue

        return json.dumps({"status": "error", "message": f"未找到技能: {skill_name}"}, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"status": "error", "message": str(e)}, ensure_ascii=False)

# 定义工具列表
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "列出指定目录下的所有文件，包括文件的基本属性（类型、大小、修改时间）",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {
                        "type": "string",
                        "description": "要列出的目录路径"
                    }
                },
                "required": ["directory"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "rename_file",
            "description": "修改指定目录下某个文件的名字",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {
                        "type": "string",
                        "description": "文件所在的目录路径"
                    },
                    "old_name": {
                        "type": "string",
                        "description": "要重命名的原文件名"
                    },
                    "new_name": {
                        "type": "string",
                        "description": "新的文件名"
                    }
                },
                "required": ["directory", "old_name", "new_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "delete_file",
            "description": "删除指定目录下的某个文件",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {
                        "type": "string",
                        "description": "文件所在的目录路径"
                    },
                    "file_name": {
                        "type": "string",
                        "description": "要删除的文件名"
                    }
                },
                "required": ["directory", "file_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_file",
            "description": "在指定目录下新建一个文件，并写入内容",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {
                        "type": "string",
                        "description": "要创建文件的目录路径"
                    },
                    "file_name": {
                        "type": "string",
                        "description": "要创建的文件名"
                    },
                    "content": {
                        "type": "string",
                        "description": "要写入文件的内容"
                    }
                },
                "required": ["directory", "file_name", "content"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "grep_files",
            "description": "在指定目录下搜索包含指定关键词的文件",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {
                        "type": "string",
                        "description": "要搜索的目录路径"
                    },
                    "keyword": {
                        "type": "string",
                        "description": "要搜索的关键词"
                    }
                },
                "required": ["directory", "keyword"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "读取指定目录下某个文件的内容",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {
                        "type": "string",
                        "description": "文件所在的目录路径"
                    },
                    "file_name": {
                        "type": "string",
                        "description": "要读取的文件名"
                    }
                },
                "required": ["directory", "file_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "fetch_webpage",
            "description": "访问指定URL的网页并返回内容",
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {
                        "type": "string",
                        "description": "要访问的网页URL地址"
                    }
                },
                "required": ["url"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_chat_history",
            "description": "搜索聊天历史记录",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "搜索查询内容"
                    }
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "anythingllm_query",
            "description": "访问AnythingLLM文档仓库",
            "parameters": {
                "type": "object",
                "properties": {
                    "message": {
                        "type": "string",
                        "description": "要查询的消息内容"
                    }
                },
                "required": ["message"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_available_skills",
            "description": "列出所有可用的技能",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "load_skill_content",
            "description": "加载指定技能的内容",
            "parameters": {
                "type": "object",
                "properties": {
                    "skill_name": {
                        "type": "string",
                        "description": "要加载的技能名称"
                    }
                },
                "required": ["skill_name"]
            }
        }
    }
]

# 调用LLM API（非流式，用于工具调用）
def call_llm(messages, tools=None):
    base_url = os.getenv('BASE_URL')
    model = os.getenv('MODEL')
    api_key = os.getenv('API_KEY')
    
    if not all([base_url, model, api_key]):
        print("错误：请在.env文件中配置BASE_URL、MODEL和API_KEY")
        exit(1)
    
    parsed_url = urlparse(base_url)
    host = parsed_url.netloc
    path = parsed_url.path.rstrip('/') + '/chat/completions'
    protocol = parsed_url.scheme
    
    data = {
        "model": model,
        "messages": messages,
        "temperature": float(os.getenv('TEMPERATURE', '0.7')),
        "max_tokens": int(os.getenv('MAX_TOKENS', '8192'))
    }
    
    if tools:
        data["tools"] = tools
        data["tool_choice"] = "auto"
    
    if protocol == 'https':
        context = ssl.create_default_context()
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE
        conn = http.client.HTTPSConnection(host, context=context)
    else:
        conn = http.client.HTTPConnection(host)
    
    headers = {
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {api_key}'
    }
    
    try:
        conn.request('POST', path, json.dumps(data), headers)
        response = conn.getresponse()
        response_content = response.read().decode()
        
        try:
            response_data = json.loads(response_content)
        except json.JSONDecodeError:
            if response.status == 200:
                return response_content
            else:
                print(f"API错误: {response_content}")
                return None
        
        if response.status == 200:
            return response_data
        else:
            if isinstance(response_data, dict):
                error_info = response_data.get('error', {})
                if isinstance(error_info, dict):
                    error_message = error_info.get('message', '未知错误')
                else:
                    error_message = str(error_info)
            else:
                error_message = str(response_data)
            print(f"API错误: {error_message}")
            return None
    finally:
        conn.close()

# 流式调用LLM API（用于普通对话）
def stream_llm(messages):
    base_url = os.getenv('BASE_URL')
    model = os.getenv('MODEL')
    api_key = os.getenv('API_KEY')
    
    if not all([base_url, model, api_key]):
        print("错误：请在.env文件中配置BASE_URL、MODEL和API_KEY")
        exit(1)
    
    parsed_url = urlparse(base_url)
    host = parsed_url.netloc
    path = parsed_url.path.rstrip('/') + '/chat/completions'
    protocol = parsed_url.scheme
    
    data = {
        "model": model,
        "messages": messages,
        "temperature": float(os.getenv('TEMPERATURE', '0.7')),
        "max_tokens": int(os.getenv('MAX_TOKENS', '8192')),
        "stream": True
    }
    
    if protocol == 'https':
        context = ssl.create_default_context()
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE
        conn = http.client.HTTPSConnection(host, context=context)
    else:
        conn = http.client.HTTPConnection(host)
    
    headers = {
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {api_key}'
    }
    
    try:
        conn.request('POST', path, json.dumps(data), headers)
        response = conn.getresponse()
        
        if response.status != 200:
            error_data = json.loads(response.read().decode())
            print(f"API错误: {error_data.get('error', {}).get('message', '未知错误')}")
            return None
        
        full_response = ""
        for line in response:
            line = line.decode().strip()
            if not line:
                continue
            if line.startswith('data: '):
                line = line[6:]
                if line == '[DONE]':
                    break
                try:
                    chunk = json.loads(line)
                    if 'choices' in chunk and len(chunk['choices']) > 0:
                        delta = chunk['choices'][0].get('delta', {})
                        if 'content' in delta:
                            content = delta['content']
                            if content is not None:
                                print(content, end='', flush=True)
                                full_response += content
                except json.JSONDecodeError:
                    pass
        print()
        return full_response
    finally:
        conn.close()

# 执行工具调用
def execute_tool_call(tool_call):
    if tool_call.get('type') == 'function':
        function = tool_call.get('function', {})
        tool_name = function.get('name')
        arguments = function.get('arguments', {})
        if isinstance(arguments, str):
            try:
                tool_args = json.loads(arguments)
            except json.JSONDecodeError:
                tool_args = {}
        else:
            tool_args = arguments
    else:
        tool_name = tool_call.get('name')
        tool_args = tool_call.get('arguments', {})
    
    print(f"执行工具: {tool_name}")
    print(f"参数: {json.dumps(tool_args, ensure_ascii=False, indent=2)}")
    
    if tool_name == "list_files":
        path = tool_args.get('directory')
        result = list_files(path)
    elif tool_name == "rename_file":
        directory = tool_args.get('directory')
        old_name = tool_args.get('old_name')
        new_name = tool_args.get('new_name')
        result = rename_file(directory, old_name, new_name)
    elif tool_name == "delete_file":
        directory = tool_args.get('directory')
        file_name = tool_args.get('file_name')
        result = delete_file(directory, file_name)
    elif tool_name == "create_file":
        directory = tool_args.get('directory')
        file_name = tool_args.get('file_name')
        content = tool_args.get('content')
        result = create_file(directory, file_name, content)
    elif tool_name == "read_file":
        directory = tool_args.get('directory')
        file_name = tool_args.get('file_name')
        result = read_file(directory, file_name)
    elif tool_name == "fetch_webpage":
        url = tool_args.get('url')
        result = fetch_webpage(url)
    elif tool_name == "search_chat_history":
        query = tool_args.get('query')
        result = search_chat_history(query)
    elif tool_name == "anythingllm_query":
        message = tool_args.get('message')
        result = anythingllm_query(message)
    elif tool_name == "list_available_skills":
        result = list_available_skills()
    elif tool_name == "load_skill_content":
        skill_name = tool_args.get('skill_name')
        result = load_skill_content(skill_name)
    else:
        result = json.dumps({"status": "error", "message": f"未知工具: {tool_name}"}, ensure_ascii=False)
    
    print(f"结果: {result[:200]}..." if len(result) > 200 else f"结果: {result}")
    print()
    
    return result

# 链式调用上下文管理器
class ChainedCallContext:
    """
    链式工具调用上下文管理器
    
    用于在多个工具调用之间传递数据和状态，记录每一步的调用和结果，
    存储中间变量供后续步骤使用，并设置最大迭代次数防止无限循环。
    """
    
    def __init__(self, max_iterations=5):
        """
        初始化上下文管理器
        
        参数:
            max_iterations: 最大迭代次数，默认5
        """
        self.max_iterations = max_iterations
        self.current_iteration = 0
        self.history = []
        self.variables = {}
        self.status = "running"
        self.final_result = None
        self.start_time = None
        self.end_time = None
    
    def start(self):
        """开始链式调用"""
        self.start_time = time.time()
        self.status = "running"
        print(f"[链式调用上下文] 开始执行，最大迭代次数: {self.max_iterations}")
    
    def stop(self, final_result=None):
        """停止链式调用"""
        self.end_time = time.time()
        self.status = "completed"
        self.final_result = final_result
        elapsed_time = self.end_time - self.start_time
        print(f"[链式调用上下文] 执行完成，共 {self.current_iteration} 次迭代，耗时 {elapsed_time:.2f} 秒")
    
    def is_exhausted(self):
        """检查是否已达到最大迭代次数"""
        return self.current_iteration >= self.max_iterations
    
    def add_step(self, tool_name, arguments, result):
        """
        添加一步调用记录
        
        参数:
            tool_name: 工具名称
            arguments: 调用参数
            result: 工具执行结果
        """
        step = {
            "iteration": self.current_iteration + 1,
            "tool_name": tool_name,
            "arguments": arguments,
            "result": result,
            "timestamp": time.time(),
            "variables_snapshot": dict(self.variables)
        }
        self.history.append(step)
        self.current_iteration += 1
        
        print(f"[链式调用上下文] 第 {self.current_iteration} 步: {tool_name}")
    
    def set_variable(self, name, value):
        """
        设置中间变量
        
        参数:
            name: 变量名称
            value: 变量值
        """
        self.variables[name] = value
        try:
            value_str = str(value)
            if len(value_str) > 50:
                print("[链式调用上下文] 设置变量: %s = %s..." % (name, value_str[:50]))
            else:
                print("[链式调用上下文] 设置变量: %s = %s" % (name, value_str))
        except:
            print("[链式调用上下文] 设置变量: %s = [无法显示的内容]" % name)
    
    def get_variable(self, name, default=None):
        """
        获取中间变量
        
        参数:
            name: 变量名称
            default: 默认值
        
        返回:
            变量值或默认值
        """
        return self.variables.get(name, default)
    
    def get_last_result(self):
        """获取最后一步的执行结果"""
        if self.history:
            return self.history[-1].get('result')
        return None
    
    def get_last_tool_name(self):
        """获取最后一步调用的工具名称"""
        if self.history:
            return self.history[-1].get('tool_name')
        return None
    
    def extract_variables_from_result(self, result):
        """
        从工具执行结果中提取变量
        
        参数:
            result: 工具执行结果（JSON字符串）
        
        返回:
            提取的变量字典
        """
        try:
            data = json.loads(result)
            if data.get('status') == 'success':
                result_data = data.get('data', {})
                if isinstance(result_data, dict):
                    for key, value in result_data.items():
                        self.set_variable(key, value)
                elif isinstance(result_data, list):
                    self.set_variable('list_result', result_data)
                    self.set_variable('list_length', len(result_data))
                else:
                    self.set_variable('last_result', result_data)
                return True
            else:
                self.set_variable('last_error', data.get('message', 'Unknown error'))
                return False
        except json.JSONDecodeError:
            self.set_variable('last_result', result)
            return True
    
    def generate_summary(self):
        """
        生成链式调用的总结报告
        
        返回:
            总结报告字符串
        """
        summary = f"链式调用总结报告\n"
        summary += "=" * 50 + "\n"
        summary += f"总迭代次数: {self.current_iteration}\n"
        summary += f"最大迭代次数: {self.max_iterations}\n"
        summary += f"状态: {self.status}\n"
        
        if self.start_time and self.end_time:
            elapsed_time = self.end_time - self.start_time
            summary += f"总耗时: {elapsed_time:.2f} 秒\n"
        
        summary += "\n执行步骤:\n"
        for i, step in enumerate(self.history, 1):
            summary += f"  {i}. {step['tool_name']}\n"
            summary += f"     参数: {json.dumps(step['arguments'], ensure_ascii=False)[:80]}...\n"
            
            result_str = str(step['result'])[:80]
            summary += f"     结果: {result_str}...\n"
        
        if self.variables:
            summary += "\n中间变量:\n"
            for name, value in self.variables.items():
                value_str = str(value)[:50]
                summary += f"  {name}: {value_str}...\n"
        
        summary += "=" * 50 + "\n"
        return summary
    
    def get_messages(self):
        """
        获取用于 LLM 调用的消息历史
        
        返回:
            消息列表
        """
        messages = []
        
        for step in self.history:
            messages.append({
                "role": "assistant",
                "content": f"调用工具: {step['tool_name']}, 参数: {json.dumps(step['arguments'], ensure_ascii=False)}"
            })
            
            messages.append({
                "role": "tool",
                "tool_call_id": f"call_{step['iteration']}",
                "name": step['tool_name'],
                "content": step['result']
            })
        
        return messages
    
    def export_to_json(self):
        """
        导出上下文数据为 JSON
        
        返回:
            JSON 字符串
        """
        data = {
            "max_iterations": self.max_iterations,
            "current_iteration": self.current_iteration,
            "status": self.status,
            "history": self.history,
            "variables": self.variables,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "elapsed_time": (self.end_time - self.start_time) if self.start_time and self.end_time else None
        }
        return json.dumps(data, ensure_ascii=False, indent=2)
    
    def __repr__(self):
        return f"ChainedCallContext(iterations={self.current_iteration}/{self.max_iterations}, status={self.status})"
    
    def __enter__(self):
        """支持 with 语句"""
        self.start()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """支持 with 语句"""
        if exc_type is not None:
            self.status = "error"
            self.end_time = time.time()
            print(f"[链式调用上下文] 执行出错: {exc_val}")
        else:
            self.stop()
        return False

# 链式工具调用核心函数
def execute_chained_tool_calls(messages, max_chain_length=5, chain_depth=0):
    if chain_depth >= max_chain_length:
        print(f"[链式调用] 已达到最大链长度 {max_chain_length}，停止调用")
        return messages, False
    
    print(f"[链式调用] 当前深度: {chain_depth + 1}/{max_chain_length}")
    
    response = call_llm(messages, TOOLS)
    
    if not response:
        return messages, False
    
    choice = response.get('choices', [{}])[0]
    message = choice.get('message', {})
    
    if not message.get('tool_calls'):
        return messages, False
    
    tool_calls = message.get('tool_calls', [])
    print(f"[链式调用] 检测到 {len(tool_calls)} 个工具调用")
    
    messages.append(message)
    
    for tool_call in tool_calls:
        tool_result = execute_tool_call(tool_call)
        
        messages.append({
            "role": "tool",
            "tool_call_id": tool_call.get('id'),
            "name": tool_call.get('function', {}).get('name'),
            "content": tool_result
        })
    
    print(f"[链式调用] 工具执行完成，继续分析是否需要进一步调用...")
    print("=" * 60)
    
    return execute_chained_tool_calls(messages, max_chain_length, chain_depth + 1)

# 使用上下文管理器的链式调用函数
def execute_chained_tool_calls_with_context(messages, context):
    """
    使用上下文管理器执行链式工具调用（递归版本）
    
    参数:
        messages: 消息历史
        context: ChainedCallContext 实例
    
    返回:
        messages: 更新后的消息历史
        context: 更新后的上下文
    """
    if context.is_exhausted():
        print(f"[链式调用] 已达到最大迭代次数 {context.max_iterations}，停止调用")
        return messages, context
    
    print(f"[链式调用] 当前迭代: {context.current_iteration + 1}/{context.max_iterations}")
    
    response = call_llm(messages, TOOLS)
    
    if not response:
        return messages, context
    
    choice = response.get('choices', [{}])[0]
    message = choice.get('message', {})
    
    if not message.get('tool_calls'):
        return messages, context
    
    tool_calls = message.get('tool_calls', [])
    print(f"[链式调用] 检测到 {len(tool_calls)} 个工具调用")
    
    messages.append(message)
    
    for tool_call in tool_calls:
        tool_name = tool_call.get('function', {}).get('name')
        arguments = tool_call.get('function', {}).get('arguments', {})
        
        if isinstance(arguments, str):
            try:
                arguments = json.loads(arguments)
            except json.JSONDecodeError:
                pass
        
        tool_result = execute_tool_call(tool_call)
        
        context.add_step(tool_name, arguments, tool_result)
        
        context.extract_variables_from_result(tool_result)
        
        messages.append({
            "role": "tool",
            "tool_call_id": tool_call.get('id'),
            "name": tool_name,
            "content": tool_result
        })
    
    print(f"[链式调用] 工具执行完成，继续分析是否需要进一步调用...")
    print("=" * 60)
    
    return execute_chained_tool_calls_with_context(messages, context)

# 完整的链式调用执行函数
def execute_chained_tool_call(user_request, max_iterations=5, system_prompt=None):
    """
    执行完整的链式工具调用流程
    
    参数:
        user_request: 用户请求内容
        max_iterations: 最大迭代次数，默认5
        system_prompt: 自定义系统提示词（可选）
    
    返回:
        dict: 包含执行结果的字典，结构如下：
            {
                "success": bool,
                "final_answer": str,
                "context": ChainedCallContext,
                "messages": list,
                "summary": str
            }
    """
    # 1. 初始化消息历史，包含 system prompt
    if system_prompt is None:
        system_prompt = """你是一个智能AI助手，具备强大的链式工具调用能力。

【链式调用核心能力】
你能够根据前一个工具的输出结果，自主决定是否需要调用下一个工具，并将前一个工具的输出作为后一个工具的输入参数。

【链式调用规则】
1. 顺序依赖原则：工具调用存在依赖关系，必须按正确顺序执行
   - 先 list_files → 再 read_file（需要先知道文件名）
   - 先 read_file → 再 create_file（可能需要基于内容创建新文件）
   - 先 fetch_webpage → 再 anythingllm_query（可能需要基于网页内容查询）

2. 中间结果分析：
   - 仔细分析每一步工具的输出结果
   - 提取关键信息和数据点
   - 判断是否满足用户需求
   - 决定是否需要继续调用工具

3. 智能决策逻辑：
   - 如果结果直接回答了用户问题 → 完成任务
   - 如果需要更多信息 → 调用下一个相关工具
   - 如果遇到错误 → 决定重试、换工具或中止
   - 如果达到最大迭代次数 → 总结当前进度

4. 上下文变量使用：
   - 系统会自动从工具结果中提取变量
   - 变量名以工具名前缀命名（如 list_files → list_files_result）
   - 后续工具调用可直接使用这些变量作为参数
   - 查看【当前可用变量】部分获取可用变量列表

【链式调用示例】
示例1：读取目录中的所有文件
步骤1: {"done": false, "tool_call": {"name": "list_files", "arguments": {"directory": "./"}}}
结果: {"status": "success", "data": ["file1.txt", "file2.txt"]}
步骤2: {"done": false, "tool_call": {"name": "read_file", "arguments": {"directory": "./", "file_name": "file1.txt"}}}
结果: {"status": "success", "data": "Hello World"}
步骤3: {"done": true, "answer": "已成功读取文件内容：file1.txt 包含 'Hello World'"}

示例2：网页内容分析
步骤1: {"done": false, "tool_call": {"name": "fetch_webpage", "arguments": {"url": "https://example.com"}}}
结果: {"status": "success", "data": "<html>...</html>"}
步骤2: {"done": false, "tool_call": {"name": "anythingllm_query", "arguments": {"message": "分析这段HTML内容"}}}
结果: {"status": "success", "data": "分析结果..."}
步骤3: {"done": true, "answer": "网页分析完成，主要内容是..."}

【可用工具】
1. list_files: 列出目录文件（参数: directory）
2. rename_file: 重命名文件（参数: directory, old_name, new_name）
3. delete_file: 删除文件（参数: directory, file_name）
4. create_file: 创建文件（参数: directory, file_name, content）
5. grep_files: 搜索包含关键词的文件（参数: directory, keyword）
6. read_file: 读取文件（参数: directory, file_name）
7. fetch_webpage: 访问网页（参数: url）
8. search_chat_history: 搜索聊天历史（参数: query）
9. anythingllm_query: 查询文档仓库（参数: message）
10. list_available_skills: 列出技能（无参数）
11. load_skill_content: 加载技能内容（参数: skill_name）

【输出格式要求】
你必须严格按照以下 JSON 格式输出决策：

1. 任务已完成时：
{"done": true, "answer": "最终回答内容"}

2. 需要调用工具时：
{"done": false, "tool_call": {"name": "工具名称", "arguments": {"参数名": "参数值"}}}

【注意事项】
- 必须输出严格的 JSON 格式，不能包含其他文本
- "done" 字段必须为布尔值（true 或 false）
- 不要添加任何多余的解释或说明文字
- 确保 JSON 语法正确，使用双引号
- 只有在 "done": false 时才需要 "tool_call" 字段
- 只有在 "done": true 时才需要 "answer" 字段
- 优先使用上下文中已有的变量，避免重复获取相同信息
- 不要重复调用相同工具除非需要刷新数据
- 最大迭代次数为 {max_iterations}，超过后将停止"""
    
    # 格式化系统提示词中的最大迭代次数
    system_prompt = system_prompt.format(max_iterations=max_iterations)
    
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_request}
    ]
    
    # 2. 初始化上下文管理器
    context = ChainedCallContext(max_iterations=max_iterations)
    context.start()
    
    try:
        # 3. 循环最多 max_iterations 次
        for iteration in range(max_iterations):
            print(f"\n{'=' * 60}")
            print(f"[链式调用] 第 {iteration + 1}/{max_iterations} 轮")
            print(f"{'=' * 60}")
            
            # 构建分析提示词（包含用户请求和已执行的步骤历史）
            analysis_prompt = build_analysis_prompt(user_request, context)
            print(f"[链式调用] 分析提示词已构建")
            
            # 调用 LLM 决定下一步操作
            print(f"[链式调用] 调用 LLM 分析...")
            response = call_llm(messages, TOOLS)
            
            if not response:
                print(f"[链式调用] LLM 调用失败")
                break
            
            # 解析 LLM 响应
            parsed_response = parse_llm_response(response)
            
            if not parsed_response:
                print(f"[链式调用] 无法解析 LLM 响应")
                break
            
            # 检查是否需要调用工具
            if parsed_response.get('type') == 'tool_call':
                tool_calls = parsed_response.get('tool_calls', [])
                print(f"[链式调用] 检测到 {len(tool_calls)} 个工具调用")
                
                # 添加助手消息到历史
                messages.append({
                    "role": "assistant",
                    "content": f"我将调用以下工具: {[tc['name'] for tc in tool_calls]}"
                })
                
                # 执行工具并记录到上下文
                for tool_call in tool_calls:
                    tool_name = tool_call['name']
                    arguments = tool_call.get('arguments', {})
                    
                    print(f"[链式调用] 执行工具: {tool_name}")
                    print(f"[链式调用] 参数: {json.dumps(arguments, ensure_ascii=False)}")
                    
                    # 执行工具
                    tool_result = execute_tool_call({
                        'type': 'function',
                        'function': {
                            'name': tool_name,
                            'arguments': arguments
                        }
                    })
                    
                    # 记录到上下文
                    context.add_step(tool_name, arguments, tool_result)
                    
                    # 自动提取变量
                    context.extract_variables_from_result(tool_result)
                    
                    # 将结果添加到消息历史
                    messages.append({
                        "role": "tool",
                        "tool_call_id": f"call_{iteration + 1}_{tool_name}",
                        "name": tool_name,
                        "content": tool_result
                    })
                
                print(f"[链式调用] 工具执行完成，继续下一轮")
                
            elif parsed_response.get('type') == 'direct_answer':
                # 如果任务完成，返回最终回答
                final_answer = parsed_response.get('content', '')
                print(f"[链式调用] 任务完成，直接回答")
                context.stop(final_answer)
                
                return {
                    "success": True,
                    "final_answer": final_answer,
                    "context": context,
                    "messages": messages,
                    "summary": context.generate_summary()
                }
            
            else:
                # 无法识别的响应类型
                print(f"[链式调用] 无法识别的响应类型: {parsed_response.get('type')}")
                break
        
        # 如果循环结束仍未完成，生成总结回答
        print(f"[链式调用] 达到最大迭代次数，生成总结回答")
        
        # 调用 LLM 生成最终总结
        messages.append({
            "role": "user", 
            "content": "请总结以上操作过程，给出最终回答。"
        })
        
        final_response = call_llm(messages)
        
        if final_response and isinstance(final_response, dict):
            choice = final_response.get('choices', [{}])[0]
            final_answer = choice.get('message', {}).get('content', '')
        else:
            final_answer = f"已完成 {context.current_iteration} 步操作，总结如下：\n\n{context.generate_summary()}"
        
        context.stop(final_answer)
        
        return {
            "success": True,
            "final_answer": final_answer,
            "context": context,
            "messages": messages,
            "summary": context.generate_summary()
        }
        
    except Exception as e:
        print(f"[链式调用] 执行异常: {str(e)}")
        context.status = "error"
        context.end_time = time.time()
        
        return {
            "success": False,
            "final_answer": f"执行过程中发生错误: {str(e)}",
            "context": context,
            "messages": messages,
            "summary": context.generate_summary()
        }

def build_analysis_prompt(user_request, context):
    """
    构建分析提示词，包含用户请求、已执行步骤历史、决策规则和输出格式要求
    
    参数:
        user_request: 用户原始请求
        context: ChainedCallContext 实例
    
    返回:
        str: 构建好的分析提示词
    """
    prompt = ""
    
    # 1. 用户原始请求
    prompt += "=" * 60 + "\n"
    prompt += "【用户请求】\n"
    prompt += "=" * 60 + "\n"
    prompt += f"{user_request}\n\n"
    
    # 2. 已执行的工具调用历史
    if context.history:
        prompt += "=" * 60 + "\n"
        prompt += "【已执行步骤历史】\n"
        prompt += "=" * 60 + "\n"
        
        for i, step in enumerate(context.history, 1):
            prompt += f"\n步骤 {i}:\n"
            prompt += f"  ┌─────────────────────────────────────\n"
            prompt += f"  │ 工具名称: {step['tool_name']}\n"
            prompt += f"  │ 参数: {json.dumps(step['arguments'], ensure_ascii=False)}\n"
            
            result_str = str(step['result'])
            if len(result_str) > 200:
                result_str = result_str[:200] + "...(内容已截断)"
            
            prompt += f"  │ 结果: {result_str}\n"
            
            # 尝试解析结果中的状态
            try:
                result_data = json.loads(step['result'])
                if result_data.get('status') == 'success':
                    prompt += f"  │ 状态: ✅ 成功\n"
                else:
                    prompt += f"  │ 状态: ❌ 失败\n"
                    prompt += f"  │ 错误信息: {result_data.get('message', '未知错误')}\n"
            except:
                prompt += f"  │ 状态: ⚠️  解析失败\n"
            
            prompt += f"  └─────────────────────────────────────\n"
        
        prompt += "\n"
    
    # 3. 当前可用变量
    if context.variables:
        prompt += "=" * 60 + "\n"
        prompt += "【当前可用变量】\n"
        prompt += "=" * 60 + "\n"
        
        for name, value in context.variables.items():
            value_str = str(value)
            if len(value_str) > 80:
                value_str = value_str[:80] + "..."
            prompt += f"  • {name} = {value_str}\n"
        
        prompt += "\n"
    
    # 4. 决策规则说明
    prompt += "=" * 60 + "\n"
    prompt += "【决策规则】\n"
    prompt += "=" * 60 + "\n"
    prompt += """请根据以上信息，按照以下规则做出决策：

1. 分析用户请求：理解用户的最终目标
2. 检查已执行步骤：查看已经完成了什么
3. 评估结果状态：判断每一步是否成功
4. 判断任务进度：
   - 如果任务已完成 → 直接给出最终回答
   - 如果需要更多信息 → 调用相应工具
   - 如果遇到错误 → 决定是否重试或中止
5. 选择合适工具：根据当前状态选择下一步工具

决策流程图：
   用户请求
      ↓
   分析已执行步骤
      ↓
   ┌────────────────┐
   │ 任务完成？     │
   └──────┬─────────┘
      是  │  否
      ↓   ↓
   直接回答  选择工具
               ↓
           执行工具
               ↓
           继续分析

注意事项：
- 不要重复调用相同的工具（除非需要刷新数据）
- 如果工具返回错误，考虑是否需要换一种方式
- 优先使用已有的变量，避免重复获取相同信息
- 如果达到最大迭代次数，应总结当前进度并给出回答

"""
    
    # 5. JSON 输出格式要求
    prompt += "=" * 60 + "\n"
    prompt += "【输出格式要求】\n"
    prompt += "=" * 60 + "\n"
    prompt += """请严格按照以下 JSON 格式输出决策：

┌─────────────────────────────────────────────────────┐
│ 格式1: 任务已完成                                   │
└─────────────────────────────────────────────────────┘
当任务已经完成，不需要再调用工具时，输出：
{
    "done": true,
    "answer": "最终回答内容"
}

"answer" 字段应包含：
- 完成的步骤总结
- 最终结果
- 必要的解释说明

┌─────────────────────────────────────────────────────┐
│ 格式2: 需要调用工具                                 │
└─────────────────────────────────────────────────────┘
当需要继续调用工具完成任务时，输出：
{
    "done": false,
    "tool_call": {
        "name": "工具名称",
        "arguments": {
            "参数名1": "参数值1",
            "参数名2": "参数值2"
        }
    }
}

可用工具列表：
- list_files: 列出目录文件（参数: directory）
- grep_files: 搜索包含关键词的文件（参数: directory, keyword）
- read_file: 读取文件内容（参数: directory, file_name）
- create_file: 创建新文件（参数: directory, file_name, content）
- rename_file: 重命名文件（参数: directory, old_name, new_name）
- delete_file: 删除文件（参数: directory, file_name）
- fetch_webpage: 访问网页（参数: url）
- search_chat_history: 搜索聊天历史（参数: query）
- anythingllm_query: 查询文档仓库（参数: message）
- list_available_skills: 列出可用技能（无参数）
- load_skill_content: 加载技能内容（参数: skill_name）

【注意事项】
- 必须输出严格的 JSON 格式，不能包含其他文本
- "done" 字段必须为布尔值（true 或 false）
- 不要添加任何多余的解释或说明文字
- 确保 JSON 语法正确，使用双引号
- 只有在 "done": false 时才需要 "tool_call" 字段
- 只有在 "done": true 时才需要 "answer" 字段

"""
    
    # 6. 当前状态提示
    prompt += "=" * 60 + "\n"
    prompt += "【当前状态】\n"
    prompt += "=" * 60 + "\n"
    prompt += f"当前迭代次数: {context.current_iteration}/{context.max_iterations}\n"
    prompt += f"当前状态: {context.status}\n"
    
    if context.is_exhausted():
        prompt += "注意: 已达到最大迭代次数，请总结任务完成情况\n"
    
    prompt += "\n"
    prompt += "=" * 60 + "\n"
    prompt += "【请做出决策】\n"
    prompt += "=" * 60 + "\n"
    
    return prompt

def extract_json_from_markdown(content):
    """
    从 markdown 代码块中提取 JSON 内容
    
    支持格式:
    ```json
    {"done": true, "answer": "..."}
    ```
    
    或
    ```
    {"done": true, "answer": "..."}
    ```
    
    参数:
        content: 包含 markdown 代码块的字符串
    
    返回:
        str: 提取的 JSON 字符串，如果没有代码块则返回原字符串
    """
    if not isinstance(content, str):
        return content
    
    import re
    
    # 匹配 ```json ... ``` 格式
    json_pattern = r'```(?:json)?\s*\n?(.*?)\n?```'
    match = re.search(json_pattern, content, re.DOTALL)
    
    if match:
        return match.group(1).strip()
    
    return content.strip()


def parse_llm_response(response):
    """
    解析 LLM 响应，支持新的 JSON 格式和传统格式
    
    支持的输出格式：
    1. 完成任务：{"done": true, "answer": "最终回答内容"}
    2. 继续调用工具：{"done": false, "tool_call": {"name": "...", "arguments": {...}}}
    3. OpenAI 标准 tool_calls 格式
    4. 旧格式 {"tool_name": "...", "arguments": {...}}
    5. Markdown 代码块包裹的 JSON 格式
    
    参数:
        response: LLM 响应（dict 或 str）
    
    返回:
        dict: 解析结果，结构如下：
            {
                "type": "tool_call" | "direct_answer",
                "tool_calls": [...],  # 工具调用列表（type为tool_call时）
                "content": str        # 直接回答内容（type为direct_answer时）
            }
        None: 解析失败时返回 None
    """
    # 处理 None 输入
    if response is None:
        print("[解析错误] LLM 响应为 None")
        return None
    
    # 处理字符串输入
    if isinstance(response, str):
        # 尝试提取 markdown 代码块中的 JSON
        extracted = extract_json_from_markdown(response)
        
        try:
            response = json.loads(extracted)
        except json.JSONDecodeError as e:
            # 如果不是JSON格式，尝试作为直接回答
            print("[解析警告] 无法解析为 JSON，作为直接回答处理: %s" % str(e))
            return {
                "type": "direct_answer",
                "content": response
            }
    
    # 确保是字典类型
    if not isinstance(response, dict):
        print("[解析错误] 响应类型无效: %s" % type(response))
        return None
    
    # 检查是否有 choices 字段（LLM API 响应格式）
    if 'choices' in response:
        choice = response.get('choices', [{}])[0]
        message = choice.get('message', {})
        
        # 获取 content 内容
        content = message.get('content', '')
        
        # 首先尝试解析新的 JSON 格式（支持 markdown 代码块）
        if content:
            try:
                # 提取 markdown 代码块
                extracted_content = extract_json_from_markdown(content)
                json_content = json.loads(extracted_content.strip())
                
                # 格式1: 任务已完成 {"done": true, "answer": "..."}
                if isinstance(json_content, dict):
                    if json_content.get('done') is True:
                        answer = json_content.get('answer', '')
                        print("[解析成功] 检测到完成任务格式")
                        return {
                            "type": "direct_answer",
                            "content": answer
                        }
                    
                    # 格式2: 需要调用工具 {"done": false, "tool_call": {...}}
                    if json_content.get('done') is False:
                        tool_call = json_content.get('tool_call', {})
                        if tool_call and isinstance(tool_call, dict):
                            tool_name = tool_call.get('name')
                            arguments = tool_call.get('arguments', {})
                            if tool_name:
                                print("[解析成功] 检测到工具调用格式: %s" % tool_name)
                                return {
                                    "type": "tool_call",
                                    "tool_calls": [{
                                        "name": tool_name,
                                        "arguments": arguments
                                    }]
                                }
            except json.JSONDecodeError as e:
                print("[解析警告] JSON 解析失败: %s" % str(e))
                pass
        
        # 检查 OpenAI 标准 tool_calls 格式
        if message.get('tool_calls'):
            tool_calls = []
            for tc in message.get('tool_calls', []):
                tool_calls.append({
                    "name": tc.get('function', {}).get('name'),
                    "arguments": tc.get('function', {}).get('arguments', {})
                })
            print("[解析成功] 检测到 OpenAI tool_calls 格式，共 %d 个工具调用" % len(tool_calls))
            return {
                "type": "tool_call",
                "tool_calls": tool_calls
            }
        
        # 作为直接回答
        if content:
            return {
                "type": "direct_answer",
                "content": content
            }
    
    else:
        # 直接解析 JSON（非 API 响应格式）
        
        # 格式1: 任务已完成 {"done": true, "answer": "..."}
        if response.get('done') is True:
            answer = response.get('answer', '')
            print("[解析成功] 检测到完成任务格式（直接JSON）")
            return {
                "type": "direct_answer",
                "content": answer
            }
        
        # 格式2: 需要调用工具 {"done": false, "tool_call": {...}}
        if response.get('done') is False:
            tool_call = response.get('tool_call', {})
            if tool_call and isinstance(tool_call, dict):
                tool_name = tool_call.get('name')
                arguments = tool_call.get('arguments', {})
                if tool_name:
                    print("[解析成功] 检测到工具调用格式（直接JSON）: %s" % tool_name)
                    return {
                        "type": "tool_call",
                        "tool_calls": [{
                            "name": tool_name,
                            "arguments": arguments
                        }]
                    }
        
        # 旧格式: {"tool_name": "...", "arguments": {...}}
        if response.get('tool_name'):
            tool_name = response.get('tool_name')
            print("[解析成功] 检测到旧格式工具调用: %s" % tool_name)
            return {
                "type": "tool_call",
                "tool_calls": [{
                    "name": tool_name,
                    "arguments": response.get('arguments', {})
                }]
            }
    
    print("[解析错误] 无法识别的响应格式")
    return None

def main():
    load_env()
    
    skills_info = ""
    try:
        skills_result = list_available_skills()
        skills_data = json.loads(skills_result)
        if skills_data.get('status') == 'success':
            skills_list = skills_data.get('data', [])
            if skills_list:
                skills_info = "\n当前可用技能列表：\n"
                for skill in skills_list:
                    skills_info += f"- {skill.get('name')}: {skill.get('description')}\n"
    except:
        pass
    
    system_prompt = f"""你是一个智能AI助手，具备强大的工具调用能力，可以进行链式工具调用。

【链式工具调用能力】
你能够根据前一个工具的输出结果，自主决定是否需要调用下一个工具，并将前一个工具的输出作为后一个工具的输入参数。

【工作流程】
1. 分析用户需求，确定初始工具调用
2. 执行工具并获取结果
3. 分析工具输出，判断是否需要进一步操作
4. 如果需要，选择下一个工具并传递相关参数
5. 重复步骤2-4，直到完成用户需求或无法继续
6. 生成最终回复，总结整个操作过程

【使用场景示例】
- 用户："帮我分析 D:\\test 目录下的所有文件，找出最大的文件并读取其内容"
  - 步骤1: 调用 list_files 列出文件
  - 步骤2: 分析结果，找出最大的文件
  - 步骤3: 调用 read_file 读取最大文件的内容
  - 步骤4: 总结分析结果

- 用户："访问 https://example.com 获取内容，然后创建一个文件保存内容"
  - 步骤1: 调用 fetch_webpage 获取网页内容
  - 步骤2: 调用 create_file 创建文件并写入内容
  - 步骤3: 确认操作完成

【注意事项】
- 每次工具调用后，仔细分析结果，提取关键信息
- 根据结果决定下一步操作，不要盲目调用工具
- 如果任务已完成，直接生成最终回复
- 如果遇到错误，向用户说明情况并提供建议
- 最大链式调用深度为 {os.getenv('MAX_CHAIN_LENGTH', '5')}，超过后将停止

【可用工具】
1. 列出文件：使用 list_files 工具列出目录内容
2. 重命名文件：使用 rename_file 工具修改文件名
3. 删除文件：使用 delete_file 工具删除文件
4. 创建文件：使用 create_file 工具创建新文件
5. 读取文件：使用 read_file 工具读取文件内容
6. 访问网页：使用 fetch_webpage 工具访问网页
7. 搜索聊天历史：使用 search_chat_history 工具搜索历史
8. 访问文档仓库：使用 anythingllm_query 工具查询文档
9. 列出技能：使用 list_available_skills 工具查看可用技能
10. 加载技能：使用 load_skill_content 工具加载技能内容

{skills_info}

【重要】
当使用工具时，请明确说明你的决策过程：
- "我需要先调用 X 工具来..."
- "根据 X 工具的结果，我发现..."
- "接下来我将调用 Y 工具来..."
- "所有操作已完成，总结如下..." """

    chat_history = [
        {"role": "system", "content": system_prompt}
    ]
    
    chat_rounds = 0
    
    max_chain_length = int(os.getenv('MAX_CHAIN_LENGTH', '5'))
    
    print("=" * 60)
    print("=== 链式工具调用客户端 ===")
    print(f"最大链式调用深度: {max_chain_length}")
    print("=" * 60)
    print("输入消息开始聊天，按 Ctrl+C 退出")
    print()
    print("链式调用示例：")
    print("1. '列出 D:\\test 目录的文件，找出最大的文件并读取'")
    print("2. '访问 https://www.example.com 并将内容保存到文件'")
    print("3. '搜索聊天历史，找出之前讨论的项目'")
    print()
    print("=" * 60)
    
    try:
        while True:
            user_input = input("\n你: ")
            
            if not user_input.strip():
                continue
            
            chat_history.append({"role": "user", "content": user_input})
            chat_rounds += 1
            
            print("\n助手: ", end='', flush=True)
            
            try:
                # 使用新的完整链式调用执行函数
                result = execute_chained_tool_call(
                    user_request=user_input,
                    max_iterations=max_chain_length,
                    system_prompt=system_prompt
                )
                
                if result.get('success'):
                    final_answer = result.get('final_answer', '')
                    context = result.get('context')
                    
                    print(f"\n{final_answer}")
                    
                    # 如果有执行步骤，显示总结
                    if context and context.history:
                        print(f"\n[链式调用总结]")
                        print(context.generate_summary())
                    
                    chat_history.append({"role": "assistant", "content": final_answer})
                else:
                    print(f"\n执行失败: {result.get('final_answer')}")
            
            except Exception as e:
                print(f"\n请求异常: {str(e)}")
                continue
            
            print(f"\n[统计] 聊天轮数: {chat_rounds}")
            print("=" * 60)
    
    except KeyboardInterrupt:
        print("\n\n退出链式工具调用客户端")
        print(f"总共进行了 {chat_rounds} 轮对话")
        sys.exit(0)

if __name__ == "__main__":
    main()
