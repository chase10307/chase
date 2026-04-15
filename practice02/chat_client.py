import os
import json
import time
import http.client
from urllib.parse import urlparse

def load_env():
    env_vars = {
        "BASE_URL": "http://127.0.0.1:1234",
        "MODEL": "qwen3.5-4b",
        "API_KEY": "qwen3.5-4b",
        "MAX_TOKENS": 1000,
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
        
        print(f"Error: {str(e)}")
        return f"Error: {str(e)}", stats

if __name__ == "__main__":
    env_vars = load_env()
    messages = []
    
    print("Welcome to AI Chat Client!")
    print("Type your message and press Enter to chat.")
    print("Press Ctrl+C to exit.")
    print("=" * 50)
    
    try:
        while True:
            prompt = input("You: ")
            if not prompt.strip():
                continue
            
            output, stats = call_llm_stream(prompt, env_vars, messages)
            
            print("=" * 50)
            print("Statistics:")
            print(f"Input tokens: {stats['input_tokens']}")
            print(f"Output tokens: {stats['output_tokens']}")
            print(f"Total tokens: {stats['total_tokens']}")
            print(f"Response time: {stats['response_time']:.2f}s")
            print(f"Tokens per second: {stats['tokens_per_second']:.2f}")
            print("=" * 50)
            
    except KeyboardInterrupt:
        print("\nExiting chat...")
        print("Goodbye!")