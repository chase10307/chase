import os
import json
import time
import http.client
import subprocess
from urllib.parse import urlparse

def load_env():
    env_vars = {
        "BASE_URL": "http://127.0.0.1:1234",
        "MODEL": "qwen3.5-4b",
        "API_KEY": "qwen3.5-4b",
        "MAX_TOKENS": 1000,
        "TEMPERATURE": 0.7,
        "ANYTHINGLLM_API_KEY": "",
        "ANYTHINGLLM_WORKSPACE_SLUG": "my-workspace"
    }
    
    env_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env")
    if os.path.exists(env_file):
        with open(env_file, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#"):
                    try:
                        key, value = line.split("=", 1)
                        key = key.strip()
                        value = value.strip().strip('"')
                        # 修复：不检查key是否在env_vars中，直接更新
                        if key in ["MAX_TOKENS"]:
                            env_vars[key] = int(value)
                        elif key in ["TEMPERATURE"]:
                            env_vars[key] = float(value)
                        else:
                            env_vars[key] = value
                    except:
                        pass
    return env_vars

def anythingllm_query(message, env_vars):
    """调用AnythingLLM的聊天API接口"""
    try:
        api_key = env_vars.get("ANYTHINGLLM_API_KEY")
        workspace_slug = env_vars.get("ANYTHINGLLM_WORKSPACE_SLUG")
        
        if not api_key:
            raise Exception("ANYTHINGLLM_API_KEY is not set in .env file")
        if not workspace_slug:
            raise Exception("ANYTHINGLLM_WORKSPACE_SLUG is not set in .env file")
        
        url = f"http://localhost:3001/api/v1/workspace/{workspace_slug}/chat"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        }
        
        data = {
            "message": message
        }
        
        # 使用subprocess调用curl命令，处理中文编码
        curl_command = [
            "curl",
            "-X", "POST",
            "-H", f"Content-Type: {headers['Content-Type']}",
            "-H", f"Authorization: {headers['Authorization']}",
            "-d", json.dumps(data, ensure_ascii=False),
            url
        ]
        
        # 执行curl命令，捕获输出
        result = subprocess.run(
            curl_command,
            capture_output=True,
            text=True,
            encoding="utf-8"
        )
        
        if result.returncode != 0:
            raise Exception(f"curl命令执行失败: {result.stderr}")
        
        # 解析响应
        response_data = json.loads(result.stdout)
        return response_data
        
    except Exception as e:
        print(f"AnythingLLM查询失败: {str(e)}")
        return {"error": str(e)}

def call_llm(prompt, env_vars, messages=None):
    """调用LLM进行总结"""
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
        
        if messages is None:
            messages = []
        messages.append({"role": "user", "content": prompt})
        
        data = {
            "model": env_vars["MODEL"],
            "messages": messages,
            "max_tokens": env_vars["MAX_TOKENS"],
            "temperature": env_vars["TEMPERATURE"],
            "stream": False
        }
        
        conn.request("POST", f"{parsed_url.path}/v1/chat/completions" if parsed_url.path else "/v1/chat/completions", json.dumps(data), headers)
        response = conn.getresponse()
        
        if response.status != 200:
            error_data = response.read().decode("utf-8")
            raise Exception(f"API error: {response.status} - {error_data}")
        
        response_data = json.loads(response.read().decode("utf-8"))
        conn.close()
        
        output = response_data["choices"][0]["message"]["content"].strip()
        return output
        
    except Exception as e:
        print(f"总结失败: {str(e)}")
        return ""

def summarize_chat_history(messages, env_vars):
    """总结聊天记录"""
    if len(messages) < 2:
        return messages
    
    # 计算70%和30%的分割点
    total_messages = len(messages)
    split_point = int(total_messages * 0.7)
    
    # 前70%的消息进行总结
    messages_to_summarize = messages[:split_point]
    messages_to_keep = messages[split_point:]
    
    # 构建总结提示
    summary_prompt = "请对以下聊天历史进行简要总结，保留关键信息和对话主题：\n\n"
    for msg in messages_to_summarize:
        role = "用户" if msg["role"] == "user" else "助手"
        summary_prompt += f"{role}: {msg['content']}\n\n"
    
    summary_prompt += "\n请提供一个简洁的总结，用于压缩聊天历史："
    
    # 调用LLM进行总结
    summary = call_llm(summary_prompt, env_vars)
    
    if summary:
        # 构建新的消息列表：总结 + 保留的消息
        new_messages = [
            {"role": "system", "content": f"聊天历史总结：{summary}"}
        ] + messages_to_keep
        return new_messages
    else:
        return messages

def calculate_context_length(messages):
    """计算聊天上下文长度"""
    total_length = 0
    for msg in messages:
        if "content" in msg:
            total_length += len(msg["content"])
    return total_length

def calculate_chat_rounds(messages):
    """计算聊天轮数"""
    # 每两个消息（用户+助手）算一轮
    # 只计算user和assistant的消息
    user_assistant_messages = [msg for msg in messages if msg["role"] in ["user", "assistant"]]
    return len(user_assistant_messages) // 2

def call_llm_stream(prompt, env_vars, messages):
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
        
        messages.append({"role": "user", "content": prompt})
        
        # 检查是否需要总结
        chat_rounds = calculate_chat_rounds(messages)
        context_length = calculate_context_length(messages)
        
        if chat_rounds > 5 or context_length > 3000:
            print("\n[检测到聊天历史过长，正在进行总结...]")
            messages = summarize_chat_history(messages, env_vars)
            print("[总结完成，聊天历史已压缩]")
        
        data = {
            "model": env_vars["MODEL"],
            "messages": messages,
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
        
        messages.append({"role": "assistant", "content": full_response})
        
        # 再次检查是否需要总结（在添加新消息后）
        chat_rounds = calculate_chat_rounds(messages)
        context_length = calculate_context_length(messages)
        
        if chat_rounds > 5 or context_length > 3000:
            print("\n[检测到聊天历史过长，正在进行总结...]")
            messages = summarize_chat_history(messages, env_vars)
            print("[总结完成，聊天历史已压缩]")
        
        return full_response, stats, messages
        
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
        
        print(f"Error: {str(e)}")
        return f"Error: {str(e)}", stats, messages

if __name__ == "__main__":
    env_vars = load_env()
    messages = []
    
    print("Welcome to AI Chat Client with AnythingLLM Integration!")
    print("Type your message and press Enter to chat.")
    print("Type '/anythingllm your message' to query AnythingLLM.")
    print("Press Ctrl+C to exit.")
    print("系统会在聊天超过5轮或上下文超过3000字符时自动总结")
    print("=" * 60)
    
    try:
        while True:
            prompt = input("You: ")
            if not prompt.strip():
                continue
            
            # 检查是否是AnythingLLM查询
            if prompt.startswith("/anythingllm"):
                anythingllm_message = prompt[12:].strip()
                if anythingllm_message:
                    print(f"[正在查询AnythingLLM: {anythingllm_message}]")
                    response = anythingllm_query(anythingllm_message, env_vars)
                    print("[AnythingLLM响应]:")
                    print(json.dumps(response, indent=2, ensure_ascii=False))
                else:
                    print("请在/anythingllm后输入查询内容")
            else:
                # 正常聊天
                output, stats, messages = call_llm_stream(prompt, env_vars, messages)
                
                print("=" * 60)
                print("Statistics:")
                print(f"Input tokens: {stats['input_tokens']}")
                print(f"Output tokens: {stats['output_tokens']}")
                print(f"Total tokens: {stats['total_tokens']}")
                print(f"Response time: {stats['response_time']:.2f}s")
                print(f"Tokens per second: {stats['tokens_per_second']:.2f}")
                print(f"Current chat rounds: {calculate_chat_rounds(messages)}")
                print(f"Current context length: {calculate_context_length(messages)} characters")
                print("=" * 60)
                
    except KeyboardInterrupt:
        print("\nExiting chat...")
        print("Goodbye!")
