import os
import json
import time
import http.client
from urllib.parse import urlparse
from datetime import datetime

def load_env():
    env_vars = {
        "BASE_URL": "http://127.0.0.1:1234",
        "MODEL": "qwen3.5-4b",
        "API_KEY": "qwen3.5-4b",
        "MAX_TOKENS": 2000,
        "TEMPERATURE": 0.7
    }

    env_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env")
    if os.path.exists(env_file):
        with open(env_file, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#"):
                    key, value = line.split("=", 1)
                    key = key.strip()
                    value = value.strip().strip('"')
                    if key in env_vars:
                        if key in ["MAX_TOKENS"]:
                            env_vars[key] = int(value)
                        elif key in ["TEMPERATURE"]:
                            env_vars[key] = float(value)
                        else:
                            env_vars[key] = value
    return env_vars

def list_files(directory):
    try:
        if not os.path.exists(directory):
            return {"success": False, "error": f"目录不存在: {directory}"}

        if not os.path.isdir(directory):
            return {"success": False, "error": f"路径不是目录: {directory}"}

        files = []
        for item in os.listdir(directory):
            item_path = os.path.join(directory, item)
            stat = os.stat(item_path)
            files.append({
                "name": item,
                "type": "directory" if os.path.isdir(item_path) else "file",
                "size": stat.st_size,
                "modified": datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
            })

        return {"success": True, "files": files}
    except Exception as e:
        return {"success": False, "error": str(e)}

def rename_file(directory, old_name, new_name):
    try:
        old_path = os.path.join(directory, old_name)
        new_path = os.path.join(directory, new_name)

        if not os.path.exists(old_path):
            return {"success": False, "error": f"文件不存在: {old_name}"}

        if os.path.exists(new_path):
            return {"success": False, "error": f"目标文件名已存在: {new_name}"}

        os.rename(old_path, new_path)
        return {"success": True, "message": f"已成功将 {old_name} 重命名为 {new_name}"}
    except Exception as e:
        return {"success": False, "error": str(e)}

def delete_file(directory, filename):
    try:
        file_path = os.path.join(directory, filename)

        if not os.path.exists(file_path):
            return {"success": False, "error": f"文件不存在: {filename}"}

        if os.path.isdir(file_path):
            return {"success": False, "error": f"无法删除目录，请使用其他方法: {filename}"}

        os.remove(file_path)
        return {"success": True, "message": f"已成功删除文件: {filename}"}
    except Exception as e:
        return {"success": False, "error": str(e)}

def create_file(directory, filename, content):
    try:
        if not os.path.exists(directory):
            os.makedirs(directory)

        file_path = os.path.join(directory, filename)

        if os.path.exists(file_path):
            return {"success": False, "error": f"文件已存在: {filename}"}

        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)

        return {"success": True, "message": f"已成功创建文件: {filename}", "path": file_path}
    except Exception as e:
        return {"success": False, "error": str(e)}

def read_file_content(directory, filename):
    try:
        file_path = os.path.join(directory, filename)

        if not os.path.exists(file_path):
            return {"success": False, "error": f"文件不存在: {filename}"}

        if os.path.isdir(file_path):
            return {"success": False, "error": f"这是一个目录，不是文件: {filename}"}

        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()

        return {"success": True, "filename": filename, "content": content}
    except Exception as e:
        return {"success": False, "error": str(e)}

def curl_network_request(url, method="GET", headers=None, data=None):
    try:
        parsed_url = urlparse(url)
        
        if parsed_url.scheme == "https":
            conn = http.client.HTTPSConnection(parsed_url.netloc, timeout=30)
        else:
            conn = http.client.HTTPConnection(parsed_url.netloc, timeout=30)
        
        request_headers = {
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        if headers:
            request_headers.update(headers)
        
        request_data = None
        if data and method in ["POST", "PUT", "PATCH"]:
            request_data = json.dumps(data)
        
        path = parsed_url.path if parsed_url.path else "/"
        if parsed_url.query:
            path = f"{path}?{parsed_url.query}"
        
        conn.request(method, path, request_data, request_headers)
        response = conn.getresponse()
        
        status_code = response.status
        response_headers = dict(response.getheaders())
        body = response.read().decode("utf-8", errors="replace")
        
        conn.close()
        
        return {
            "success": True,
            "status_code": status_code,
            "headers": response_headers,
            "body": body
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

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
                    "filename": {
                        "type": "string",
                        "description": "要删除的文件名"
                    }
                },
                "required": ["directory", "filename"]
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
                    "filename": {
                        "type": "string",
                        "description": "要创建的文件名"
                    },
                    "content": {
                        "type": "string",
                        "description": "要写入文件的内容"
                    }
                },
                "required": ["directory", "filename", "content"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "read_file_content",
            "description": "读取指定目录下某个文件的内容",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {
                        "type": "string",
                        "description": "文件所在的目录路径"
                    },
                    "filename": {
                        "type": "string",
                        "description": "要读取的文件名"
                    }
                },
                "required": ["directory", "filename"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "curl_network_request",
            "description": "通过HTTP/HTTPS协议访问网页并获取内容，支持GET/POST等方法",
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {
                        "type": "string",
                        "description": "要访问的网页URL地址"
                    },
                    "method": {
                        "type": "string",
                        "description": "HTTP请求方法，如GET、POST、PUT、DELETE等",
                        "default": "GET"
                    },
                    "headers": {
                        "type": "object",
                        "description": "自定义HTTP请求头"
                    },
                    "data": {
                        "type": "object",
                        "description": "POST/PUT请求时要发送的数据"
                    }
                },
                "required": ["url"]
            }
        }
    }
]

SYSTEM_PROMPT = """你是一个智能文件管理助手，可以通过工具来帮助用户管理文件和网络访问。

你拥有以下6个工具调用能力：
1. list_files(directory): 列出目录下所有文件，包含文件类型、大小、修改时间
2. rename_file(directory, old_name, new_name): 修改文件名
3. delete_file(directory, filename): 删除文件
4. create_file(directory, filename, content): 创建新文件并写入内容
5. read_file_content(directory, filename): 读取文件内容
6. curl_network_request(url, method, headers, data): 通过HTTP/HTTPS访问网页获取内容

当用户请求文件操作或网络访问时，你需要：
1. 理解用户的操作需求
2. 确定需要使用的工具和参数
3. 调用相应的工具完成任务
4. 向用户返回操作结果

注意：
- 所有目录路径和文件名都需要用户明确提供
- 删除文件操作不可逆，请确认后再执行
- 创建文件时如果目录不存在，会自动创建
- 读取文件会返回完整的文件内容
- 网络访问会返回网页状态码、响应头和内容

请始终保持友好和专业的工作态度。"""

def execute_tool(function_name, arguments):
    if function_name == "list_files":
        return list_files(**arguments)
    elif function_name == "rename_file":
        return rename_file(**arguments)
    elif function_name == "delete_file":
        return delete_file(**arguments)
    elif function_name == "create_file":
        return create_file(**arguments)
    elif function_name == "read_file_content":
        return read_file_content(**arguments)
    elif function_name == "curl_network_request":
        return curl_network_request(**arguments)
    else:
        return {"success": False, "error": f"未知工具: {function_name}"}

def call_llm_with_tools(messages, env_vars):
    start_time = time.time()

    try:
        parsed_url = urlparse(env_vars["BASE_URL"])
        if parsed_url.scheme == "https":
            conn = http.client.HTTPSConnection(parsed_url.netloc)
        else:
            conn = http.client.HTTPConnection(parsed_url.netloc)

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {env_vars['API_KEY']}"
        }

        data = {
            "model": env_vars["MODEL"],
            "messages": messages,
            "tools": TOOLS,
            "tool_choice": "auto",
            "max_tokens": env_vars["MAX_TOKENS"],
            "temperature": env_vars["TEMPERATURE"],
            "stream": True
        }

        conn.request("POST", f"{parsed_url.path}/v1/chat/completions" if parsed_url.path else "/v1/chat/completions", json.dumps(data), headers)
        response = conn.getresponse()

        if response.status != 200:
            error_data = response.read().decode("utf-8")
            raise Exception(f"API error: {response.status} - {error_data}")

        full_response = ""
        input_tokens = 0
        output_tokens = 0
        total_tokens = 0
        tool_calls = []
        current_tool_call = None

        print("AI: ", end="", flush=True)

        for chunk in response:
            chunk = chunk.decode("utf-8")
            if chunk.startswith("data: "):
                chunk_data = chunk[6:].strip()
                if chunk_data == "[DONE]":
                    break
                try:
                    chunk_json = json.loads(chunk_data)
                    if "choices" in chunk_json:
                        delta = chunk_json["choices"][0].get("delta", {})

                        if "content" in delta:
                            content = delta["content"]
                            print(content, end="", flush=True)
                            full_response += content

                        if "tool_calls" in delta:
                            for tool_call in delta["tool_calls"]:
                                if "function" in tool_call:
                                    func = tool_call["function"]
                                    if current_tool_call is None or current_tool_call.get("name") != func.get("name"):
                                        current_tool_call = {
                                            "name": func.get("name"),
                                            "arguments": func.get("arguments", "")
                                        }
                                        tool_calls.append(current_tool_call)
                                    else:
                                        current_tool_call["arguments"] += func.get("arguments", "")

                        if "usage" in chunk_json:
                            input_tokens = chunk_json["usage"].get("prompt_tokens", 0)
                            output_tokens = chunk_json["usage"].get("completion_tokens", 0)
                            total_tokens = chunk_json["usage"].get("total_tokens", 0)
                except json.JSONDecodeError:
                    pass

        print()
        conn.close()

        end_time = time.time()
        response_time = end_time - start_time
        tokens_per_second = total_tokens / response_time if response_time > 0 else 0

        stats = {
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": total_tokens,
            "response_time": response_time,
            "tokens_per_second": tokens_per_second
        }

        return full_response, stats, tool_calls

    except Exception as e:
        end_time = time.time()
        response_time = end_time - start_time

        stats = {
            "input_tokens": 0,
            "output_tokens": 0,
            "total_tokens": 0,
            "response_time": response_time,
            "tokens_per_second": 0
        }

        return f"Error: {str(e)}", stats, []

def process_tool_calls(tool_calls, messages, env_vars):
    for tool_call in tool_calls:
        func_name = tool_call.get("name")
        try:
            args = json.loads(tool_call.get("arguments", "{}"))
        except json.JSONDecodeError:
            args = {}

        tool_result = execute_tool(func_name, args)

        messages.append({
            "role": "tool",
            "tool_call_id": f"call_{int(time.time() * 1000)}",
            "name": func_name,
            "content": json.dumps(tool_result, ensure_ascii=False)
        })

    response, stats, new_tool_calls = call_llm_with_tools(messages, env_vars)

    return response, stats, new_tool_calls

if __name__ == "__main__":
    env_vars = load_env()
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    print("=" * 60)
    print("Welcome to AI Tool Caller!")
    print("你可以让AI帮你管理文件：列出文件、重命名、删除、创建、读取")
    print("Press Ctrl+C to exit.")
    print("=" * 60)

    try:
        while True:
            prompt = input("\nYou: ")
            if not prompt.strip():
                continue

            messages.append({"role": "user", "content": prompt})

            response, stats, tool_calls = call_llm_with_tools(messages, env_vars)

            while tool_calls:
                print("\n[Tool Call Detected]")
                messages.append({"role": "assistant", "content": response})
                response, stats, tool_calls = process_tool_calls(tool_calls, messages, env_vars)

            messages.append({"role": "assistant", "content": response})

            print("=" * 60)
            print("Statistics:")
            print(f"Input tokens: {stats['input_tokens']}")
            print(f"Output tokens: {stats['output_tokens']}")
            print(f"Total tokens: {stats['total_tokens']}")
            print(f"Response time: {stats['response_time']:.2f}s")
            print(f"Tokens per second: {stats['tokens_per_second']:.2f}")
            print("=" * 60)

    except KeyboardInterrupt:
        print("\nExiting...")
        print("Goodbye!")