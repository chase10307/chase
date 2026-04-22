import os
import json
import time
import http.client
from urllib.parse import urlparse
from datetime import datetime

# 日志文件路径
LOG_FILE_PATH = r"D:\chat-log\log.txt"
# 每N次聊天触发一次关键信息提取
CHAT_INTERVAL = 5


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


def ensure_log_directory():
    """确保日志目录存在"""
    log_dir = os.path.dirname(LOG_FILE_PATH)
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
        print(f"[系统] 已创建日志目录: {log_dir}")


def write_log_entry(entry):
    """写入日志条目（增量更新）"""
    ensure_log_directory()
    
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_content = f"\n{'='*60}\n"
    log_content += f"记录时间: {timestamp}\n"
    log_content += f"{'='*60}\n"
    log_content += entry
    log_content += "\n"
    
    with open(LOG_FILE_PATH, "a", encoding="utf-8") as f:
        f.write(log_content)
    
    print(f"[系统] 关键信息已记录到: {LOG_FILE_PATH}")


def read_chat_history():
    """读取聊天历史日志文件"""
    if not os.path.exists(LOG_FILE_PATH):
        return None
    
    try:
        with open(LOG_FILE_PATH, "r", encoding="utf-8") as f:
            content = f.read()
        return content if content.strip() else None
    except Exception as e:
        print(f"[警告] 读取日志文件失败: {str(e)}")
        return None


def check_search_intent(prompt):
    """检测用户是否有搜索聊天历史的意图"""
    prompt_lower = prompt.lower().strip()
    
    # 1. 检查是否以 /search 开头
    if prompt_lower.startswith("/search"):
        return True, prompt[7:].strip()  # 返回 /search 后的内容作为实际查询
    
    # 2. 检查关键词匹配
    search_keywords = [
        "查找聊天历史", "搜索聊天记录", "查看历史记录",
        "之前的聊天", "以前的对话", "历史消息",
        "找一下之前", "之前说过", "之前聊过",
        "回忆一下", "记得之前", "之前提到"
    ]
    
    for keyword in search_keywords:
        if keyword in prompt_lower:
            return True, prompt
    
    return False, prompt


def analyze_search_need_with_llm(prompt, env_vars):
    """使用LLM分析是否需要搜索历史记录"""
    analysis_prompt = f"""请分析以下用户输入，判断用户是否想要查找或引用之前的聊天历史记录。

用户输入: "{prompt}"

请只回答 "YES" 或 "NO":
- YES: 用户明确或隐含地想要查找、回顾、引用之前的聊天内容
- NO: 用户只是进行正常的对话，没有查找历史的需求

回答:"""
    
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
            "messages": [{"role": "user", "content": analysis_prompt}],
            "max_tokens": 10,
            "temperature": 0.1,
            "stream": False
        }
        
        conn.request("POST", f"{parsed_url.path}/v1/chat/completions" if parsed_url.path else "/v1/chat/completions", json.dumps(data), headers)
        response = conn.getresponse()
        
        if response.status != 200:
            conn.close()
            return False
        
        response_data = json.loads(response.read().decode("utf-8"))
        conn.close()
        
        result = response_data["choices"][0]["message"]["content"].strip().upper()
        return "YES" in result
        
    except Exception as e:
        print(f"[警告] 搜索意图分析失败: {str(e)}")
        return False


def extract_key_info_with_llm(messages, env_vars):
    """使用LLM按照5W规则提取关键信息"""
    
    # 构建提取提示
    extraction_prompt = """请分析以下聊天记录，按照5W规则提取关键信息：

5W规则：
- Who（谁）：对话中的参与者、涉及的人物
- What（做了什么）：主要讨论的内容、完成的任务、采取的行动
- When（什么时候）：提到的时间信息（可选）
- Where（在哪里）：提到的地点信息（可选）
- Why（为什么）：做某事的原因、目的（可选）

请提取多条关键信息，每条信息尽可能包含完整的5W要素。用中文回答，格式如下：

关键信息1：
- Who: ...
- What: ...
- When: ...（如有）
- Where: ...（如有）
- Why: ...（如有）

关键信息2：
...

聊天记录：
"""
    
    # 添加最近的几条聊天记录
    recent_messages = messages[-10:] if len(messages) > 10 else messages
    for msg in recent_messages:
        if msg["role"] != "system":
            role = "用户" if msg["role"] == "user" else "助手"
            extraction_prompt += f"{role}: {msg['content']}\n\n"
    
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
            "messages": [{"role": "user", "content": extraction_prompt}],
            "max_tokens": env_vars["MAX_TOKENS"],
            "temperature": 0.3,
            "stream": False
        }
        
        conn.request("POST", f"{parsed_url.path}/v1/chat/completions" if parsed_url.path else "/v1/chat/completions", json.dumps(data), headers)
        response = conn.getresponse()
        
        if response.status != 200:
            error_data = response.read().decode("utf-8")
            raise Exception(f"API error: {response.status} - {error_data}")
        
        response_data = json.loads(response.read().decode("utf-8"))
        conn.close()
        
        key_info = response_data["choices"][0]["message"]["content"].strip()
        return key_info
        
    except Exception as e:
        print(f"[警告] 关键信息提取失败: {str(e)}")
        return f"关键信息提取失败: {str(e)}"


def call_llm_with_search(messages, env_vars, chat_counter, search_query=None, chat_history=None):
    """调用LLM，支持结合历史记录搜索"""
    start_time = time.time()

    try:
        # 如果有搜索查询和历史记录，构建增强的prompt
        if search_query and chat_history:
            # 构建结合历史记录的查询
            enhanced_prompt = f"""基于以下聊天历史记录，请回答用户的问题。

=== 历史聊天记录 ===
{chat_history}
=== 历史记录结束 ===

用户问题: {search_query}

请根据历史记录中的信息回答用户的问题。如果历史记录中没有相关信息，请明确告知用户。"""
            
            # 替换最后一条用户消息为增强后的查询
            messages_copy = messages[:-1] + [{"role": "user", "content": enhanced_prompt}]
        else:
            messages_copy = messages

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
            "messages": messages_copy,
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

        # 检查是否需要提取关键信息
        if chat_counter % CHAT_INTERVAL == 0:
            print(f"\n[系统] 第 {chat_counter} 次聊天，正在提取关键信息...")
            key_info = extract_key_info_with_llm(messages, env_vars)
            write_log_entry(key_info)

        return full_response, stats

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

        return f"Error: {str(e)}", stats


def call_llm(messages, env_vars, chat_counter):
    """调用LLM并处理关键信息提取（标准调用，不带搜索）"""
    return call_llm_with_search(messages, env_vars, chat_counter, None, None)


SYSTEM_PROMPT = """你是一个智能AI助手，可以帮助用户回答各种问题。

请保持友好、专业的态度，尽可能提供详细和有用的回答。
如果用户的问题不够清晰，可以主动询问以获取更多信息。

特殊功能：
1. 用户可以使用 "/search" 前缀来搜索聊天历史
2. 用户可以说"查找聊天历史"等来表达搜索意图
3. 当用户询问之前的内容时，会自动结合历史记录回答"""


if __name__ == "__main__":
    env_vars = load_env()
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    chat_counter = 0

    print("=" * 60)
    print("Welcome to AI Chat Logger Client!")
    print(f"每 {CHAT_INTERVAL} 次聊天会自动提取关键信息并记录到本地")
    print(f"日志路径: {LOG_FILE_PATH}")
    print("搜索功能: 使用 /search 前缀或说'查找聊天历史'来搜索历史记录")
    print("Press Ctrl+C to exit.")
    print("=" * 60)

    try:
        while True:
            prompt = input("\nYou: ")
            if not prompt.strip():
                continue

            chat_counter += 1
            
            # 检测搜索意图
            is_search, search_query = check_search_intent(prompt)
            
            # 如果关键词没有匹配，使用LLM进行语义分析
            if not is_search:
                is_search = analyze_search_need_with_llm(prompt, env_vars)
                search_query = prompt
            
            # 读取历史记录
            chat_history = None
            if is_search:
                chat_history = read_chat_history()
                if chat_history:
                    print(f"[系统] 正在结合历史记录回答...")
                else:
                    print(f"[系统] 未找到历史记录，将基于当前对话回答")
            
            messages.append({"role": "user", "content": prompt})

            # 调用LLM，传入搜索参数
            response, stats = call_llm_with_search(messages, env_vars, chat_counter, 
                                                    search_query if is_search else None, 
                                                    chat_history)
            messages.append({"role": "assistant", "content": response})

            print("=" * 60)
            print("Statistics:")
            print(f"Chat count: {chat_counter}")
            print(f"Search mode: {'Yes' if is_search else 'No'}")
            print(f"Input tokens: {stats['input_tokens']}")
            print(f"Output tokens: {stats['output_tokens']}")
            print(f"Total tokens: {stats['total_tokens']}")
            print(f"Response time: {stats['response_time']:.2f}s")
            print(f"Tokens per second: {stats['tokens_per_second']:.2f}")
            print("=" * 60)

    except KeyboardInterrupt:
        print("\nExiting...")
        print(f"总共进行了 {chat_counter} 次聊天")
        print("Goodbye!")
