# AI智能体开发教学项目

## 项目结构

```
project1/
├── practice01/          # 练习目录1 - 基础LLM调用
│   └── llm_client.py     # LLM客户端代码
├── practice02/          # 练习目录2 - 交互式聊天与工具调用
│   ├── chat_client.py    # 交互式聊天客户端
│   ├── toolCaller.py     # 工具调用客户端（文件管理）
│   └── tool_chat_client.py # 工具调用客户端（文件管理+网络访问）
├── practice03/          # 练习目录3 - 聊天记录总结
│   └── chat_summary_client.py # 带聊天记录总结功能的客户端
├── practice04/          # 练习目录4 - 智能聊天日志与历史搜索
│   ├── chat_logger_client.py # 带5W规则信息提取和历史搜索功能的客户端
│   ├── anythingllm_client.py # 带AnythingLLM集成的聊天客户端
│   └── test_anythingllm.py # AnythingLLM查询测试脚本
├── venv/               # 虚拟环境
├── .env                # 环境配置文件（用户创建）
├── .env.example        # 环境配置示例
├── .gitignore          # Git忽略文件
└── README.md           # 项目说明
```

## 代码功能说明

### practice01/llm_client.py
**功能用途：**
- 环境变量加载：从项目根目录的.env文件读取配置信息
- LLM API调用：使用Python标准HTTP库调用OpenAI兼容协议的LLM服务
- 性能统计：
  - 统计token消耗（输入、输出、总token数）
  - 计算响应时间
  - 计算token处理速度（tokens/s）
- 错误处理：处理网络连接、API响应等各种错误情况

**核心功能：**
- `load_env()`: 加载并解析.env文件中的配置
- `call_llm(prompt, env_vars)`: 调用LLM API并返回结果和统计信息

**默认配置：**
- BASE_URL: http://127.0.0.1:1234（本地模型默认地址）
- MODEL: qwen3.5-4b（默认模型）
- API_KEY: qwen3.5-4b（默认API密钥）
- MAX_TOKENS: 1000
- TEMPERATURE: 0.7

### practice02/toolCaller.py
**功能用途：**
- 工具调用：基于LLM的智能工具调用能力
- 文件管理：6个核心文件操作工具（列出、重命名、删除、创建、读取、网络访问）
- 智能助手：通过自然语言理解用户意图并执行相应操作
- 循环对话：持续运行直到用户Ctrl+C退出
- 性能统计：每次操作后显示token消耗和性能指标

**6个工具函数：**
1. `list_files(directory)`: 列出目录下所有文件，包含文件类型、大小、修改时间
2. `rename_file(directory, old_name, new_name)`: 修改指定目录下文件名
3. `delete_file(directory, filename)`: 删除指定目录下的文件
4. `create_file(directory, filename, content)`: 在指定目录创建新文件并写入内容
5. `read_file_content(directory, filename)`: 读取指定目录下文件的内容
6. `curl_network_request(url, method, headers, data)`: 通过HTTP/HTTPS访问网页获取内容

**核心功能：**
- `load_env()`: 加载并解析.env文件中的配置
- `list_files()`: 列出目录文件及其属性信息
- `rename_file()`: 文件重命名操作
- `delete_file()`: 文件删除操作
- `create_file()`: 文件创建和写入操作
- `read_file_content()`: 文件内容读取操作
- `curl_network_request()`: 网络访问获取网页内容
- `execute_tool()`: 执行工具调用的统一入口
- `call_llm_with_tools()`: 带工具调用的LLM流式调用
- `process_tool_calls()`: 处理工具调用结果并继续对话

**系统提示词设计：**
- 清晰定义6个工具的能力和用途
- 说明工具使用的最佳实践
- 强调安全操作注意事项
- 指导AI正确理解和执行用户意图

**默认配置：**
- BASE_URL: http://127.0.0.1:1234（本地模型默认地址）
- MODEL: qwen3.5-4b（默认模型）
- API_KEY: qwen3.5-4b（默认API密钥）
- MAX_TOKENS: 2000
- TEMPERATURE: 0.7

### practice02/chat_client.py
**功能用途：**
- 交互式聊天：支持在终端中输入聊天信息
- 流式输出：实时显示AI的响应，模拟真实对话体验
- 历史记录：自动将历史聊天记录添加到上下文，保持对话连贯性
- 持续对话：循环运行直到用户按Ctrl+C退出
- 性能统计：每次对话后显示token消耗和性能指标
- AnythingLLM集成：当用户提到"文档仓库"、"文件仓库"或"仓库"时自动查询AnythingLLM

**核心功能：**
- `load_env()`: 加载并解析.env文件中的配置
- `anythingllm_query(message, env_vars)`: 调用AnythingLLM的聊天API
- `execute_tool(function_name, arguments, env_vars)`: 执行工具调用
- `call_llm_with_tools(messages, env_vars)`: 带工具调用的LLM流式调用
- `process_tool_calls(tool_calls, messages, env_vars)`: 处理工具调用结果
- `call_llm_stream(prompt, env_vars, messages)`: 流式调用LLM API并实时显示响应

**工具定义：**
- `anythingllm_query(message)`: 查询AnythingLLM文档仓库，获取文档相关信息

**触发条件：**
- 当用户提到"文档仓库"、"文件仓库"或"仓库"时自动调用工具

**默认配置：**
- BASE_URL: http://127.0.0.1:1234（本地模型默认地址）
- MODEL: qwen3.5-4b（默认模型）
- API_KEY: qwen3.5-4b（默认API密钥）
- MAX_TOKENS: 1000
- TEMPERATURE: 0.7
- ANYTHINGLLM_API_KEY: （从.env文件读取）
- ANYTHINGLLM_WORKSPACE_SLUG: my-workspace（默认工作区）

### practice02/tool_chat_client.py
**功能用途：**
- 工具调用：基于LLM的智能工具调用能力（文件管理+网络访问）
- 文件管理：6个核心文件操作工具（列出、重命名、删除、创建、读取）
- 网络访问：支持HTTP/HTTPS网页访问功能
- 智能助手：通过自然语言理解用户意图并执行相应操作
- 循环对话：持续运行直到用户Ctrl+C退出
- 性能统计：每次操作后显示token消耗和性能指标

**6个工具函数：**
1. `list_files(directory)`: 列出目录下所有文件，包含文件类型、大小、修改时间
2. `rename_file(directory, old_name, new_name)`: 修改指定目录下文件名
3. `delete_file(directory, filename)`: 删除指定目录下的文件
4. `create_file(directory, filename, content)`: 在指定目录创建新文件并写入内容
5. `read_file_content(directory, filename)`: 读取指定目录下文件的内容
6. `curl_network_request(url, method, headers, data)`: 通过HTTP/HTTPS访问网页获取内容

**核心功能：**
- `load_env()`: 加载并解析.env文件中的配置
- `list_files()`: 列出目录文件及其属性信息
- `rename_file()`: 文件重命名操作
- `delete_file()`: 文件删除操作
- `create_file()`: 文件创建和写入操作
- `read_file_content()`: 文件内容读取操作
- `curl_network_request()`: 网络访问获取网页内容
- `execute_tool()`: 执行工具调用的统一入口
- `call_llm_with_tools()`: 带工具调用的LLM流式调用
- `process_tool_calls()`: 处理工具调用结果并继续对话

**系统提示词设计：**
- 清晰定义6个工具的能力和用途
- 说明工具使用的最佳实践
- 强调安全操作注意事项
- 指导AI正确理解和执行用户意图

**默认配置：**
- BASE_URL: http://127.0.0.1:1234（本地模型默认地址）
- MODEL: qwen3.5-4b（默认模型）
- API_KEY: qwen3.5-4b（默认API密钥）
- MAX_TOKENS: 2000
- TEMPERATURE: 0.7

### practice03/chat_summary_client.py
**功能用途：**
- 交互式聊天：支持在终端中输入聊天信息
- 流式输出：实时显示AI的响应，模拟真实对话体验
- 聊天记录总结：自动检测聊天历史长度，超过阈值时进行总结压缩
- 智能压缩：对前70%的聊天内容进行总结，保留最后30%的原文
- 性能统计：每次对话后显示token消耗和性能指标

**核心功能：**
- `load_env()`: 加载并解析.env文件中的配置
- `call_llm(prompt, env_vars, messages)`: 调用LLM进行聊天记录总结
- `summarize_chat_history(messages, env_vars)`: 总结聊天历史记录
- `calculate_context_length(messages)`: 计算聊天上下文长度
- `calculate_chat_rounds(messages)`: 计算聊天轮数
- `call_llm_stream(prompt, env_vars, messages)`: 流式调用LLM API并实时显示响应

**总结触发条件：**
- 聊天轮数超过5轮
- 聊天上下文长度超过3000字符

**默认配置：**
- BASE_URL: http://127.0.0.1:1234（本地模型默认地址）
- MODEL: qwen3.5-4b（默认模型）
- API_KEY: qwen3.5-4b（默认API密钥）
- MAX_TOKENS: 1000
- TEMPERATURE: 0.7

### practice04/chat_logger_client.py
**功能用途：**
- 交互式聊天：支持在终端中输入聊天信息
- 流式输出：实时显示AI的响应，模拟真实对话体验
- 智能信息提取：每5次聊天自动使用5W规则提取关键信息
- 日志记录：将提取的关键信息记录到本地文件（D:\chat-log\log.txt）
- 历史搜索：支持通过多种方式搜索和引用聊天历史
- 意图识别：自动识别用户搜索历史记录的意图

**5W规则信息提取：**
- Who（谁）：对话中的参与者、涉及的人物
- What（做了什么）：主要讨论的内容、完成的任务
- When（什么时候）：提到的时间信息
- Where（在哪里）：提到的地点信息
- Why（为什么）：做某事的原因、目的

**历史搜索触发方式（三种）：**
1. **命令前缀**：以 `/search` 开头的消息
   - 示例：`/search 我们之前讨论过什么？`
2. **关键词匹配**：包含特定关键词的消息
   - 关键词："查找聊天历史"、"搜索聊天记录"、"查看历史记录"、"之前的聊天"、"回忆一下"等
3. **LLM语义分析**：自动分析用户意图，判断是否想要查找历史记录

**核心功能：**
- `load_env()`: 加载并解析.env文件中的配置
- `read_chat_history()`: 读取本地日志文件中的聊天历史
- `check_search_intent()`: 检测用户是否有搜索历史记录的意图（关键词匹配）
- `analyze_search_need_with_llm()`: 使用LLM分析用户是否需要搜索历史记录
- `extract_key_info_with_llm()`: 使用LLM按照5W规则提取关键信息
- `write_log_entry()`: 将提取的关键信息写入日志文件
- `call_llm_with_search()`: 调用LLM，支持结合历史记录生成回复
- `call_llm()`: 标准LLM调用（不带搜索）

**日志文件：**
- 路径：`D:\chat-log\log.txt`
- 格式：包含时间戳和5W规则提取的关键信息
- 更新方式：增量更新，每次追加新记录

**默认配置：**
- BASE_URL: http://127.0.0.1:1234（本地模型默认地址）
- MODEL: qwen3.5-4b（默认模型）
- API_KEY: qwen3.5-4b（默认API密钥）
- MAX_TOKENS: 2000
- TEMPERATURE: 0.7
- CHAT_INTERVAL: 5（每5次聊天触发一次信息提取）

### practice04/anythingllm_client.py
**功能用途：**
- 交互式聊天：支持在终端中输入聊天信息
- 流式输出：实时显示AI的响应，模拟真实对话体验
- AnythingLLM集成：通过`/anythingllm`命令手动查询AnythingLLM
- 聊天记录总结：自动检测聊天历史长度，超过阈值时进行总结压缩
- 性能统计：每次对话后显示token消耗和性能指标

**核心功能：**
- `load_env()`: 加载并解析.env文件中的配置
- `anythingllm_query(message, env_vars)`: 调用AnythingLLM的聊天API
- `call_llm(prompt, env_vars, messages)`: 调用LLM进行总结
- `summarize_chat_history(messages, env_vars)`: 总结聊天历史记录
- `calculate_context_length(messages)`: 计算聊天上下文长度
- `calculate_chat_rounds(messages)`: 计算聊天轮数
- `call_llm_stream(prompt, env_vars, messages)`: 流式调用LLM API并实时显示响应

**使用方式：**
- 输入普通消息进行正常聊天
- 输入`/anythingllm 你的问题`查询AnythingLLM

**默认配置：**
- BASE_URL: http://127.0.0.1:1234（本地模型默认地址）
- MODEL: qwen3.5-4b（默认模型）
- API_KEY: qwen3.5-4b（默认API密钥）
- MAX_TOKENS: 1000
- TEMPERATURE: 0.7
- ANYTHINGLLM_API_KEY: （从.env文件读取）
- ANYTHINGLLM_WORKSPACE_SLUG: my-workspace（默认工作区）

### practice04/test_anythingllm.py
**功能用途：**
- 测试AnythingLLM查询功能
- 验证环境变量配置
- 测试中文编码处理

**使用方式：**
- 运行脚本自动测试AnythingLLM查询功能
- 查看测试结果和响应内容

## 教学目标

### Practice 01 - 基础LLM调用
- Python基础：文件操作、异常处理、模块导入
- 网络编程：HTTP请求、URL解析、请求头设置
- API调用：OpenAI兼容协议、请求数据构建、响应解析
- 性能分析：时间计算、Token消耗分析、速度计算
- 配置管理：环境变量配置、配置文件使用
- 错误处理：网络错误、API错误、配置错误

### Practice 02 - 交互式聊天
- 流式API调用：流式响应处理、SSE格式解析
- 交互式界面：终端输入输出、实时响应显示
- 对话管理：聊天历史记录、上下文管理
- 事件处理：键盘中断处理、异常捕获
- 用户体验：实时反馈、界面提示、性能指标

### Practice 03 - 工具调用
- 函数定义：JSON格式的工具函数定义
- 系统提示词：工具调用能力的设计与实现
- 工具执行：动态执行LLM返回的工具调用请求
- 结果处理：工具执行结果的反馈与继续对话
- 循环调用：支持连续多次工具调用

### Practice 04 - 聊天记录总结
- 上下文管理：自动检测聊天历史长度和轮数
- 智能总结：对聊天记录进行智能压缩和总结
- 内容保留：保留最近的聊天内容，总结较早的内容
- 阈值控制：基于轮数和字符数的双重阈值触发
- 性能优化：减少Token使用，提高对话效率

### Practice 05 - 智能聊天日志与历史搜索
- 信息提取：使用5W规则（Who/What/When/Where/Why）自动提取关键信息
- 日志管理：本地文件日志记录，支持增量更新
- 意图识别：多层级意图检测（命令前缀、关键词、LLM语义分析）
- 历史搜索：结合本地日志文件进行智能历史查询
- RAG基础：实现简单的检索增强生成（Retrieval-Augmented Generation）

### Practice 06 - AnythingLLM集成
- 外部API集成：使用subprocess调用curl命令访问AnythingLLM API
- 工具调用扩展：添加新的工具定义和function call调用
- 系统提示词设计：明确触发条件和工具使用场景
- 环境配置管理：从.env文件读取和解析配置
- 中文编码处理：确保中文字符正确处理
- 错误处理：完整的异常捕获和处理机制

## 使用方法

### Practice 01 - 基础LLM调用
1. **配置环境：**
   - 复制env.example为.env
   - 填写正确的API配置信息

2. **运行测试：**
   ```bash
   cd practice01
   python llm_client.py
   ```

3. **查看结果：**
   - LLM的响应内容
   - Token使用统计
   - 性能指标

### Practice 02 - 交互式聊天
1. **配置环境：**
   - 使用与practice01相同的.env配置

2. **运行聊天客户端：**
   ```bash
   cd practice02
   python chat_client.py
   ```

3. **使用方法：**
   - 在终端中输入消息并按回车
   - 观察AI的实时流式响应
   - 继续输入新的问题，系统会保持对话上下文
   - 按Ctrl+C退出聊天

4. **查看结果：**
   - 实时的AI响应
   - 每次对话后的性能统计
   - 持续的对话历史

### Practice 03 - 工具调用
1. **配置环境：**
   - 使用与practice01相同的.env配置

2. **运行工具调用客户端：**
   ```bash
   cd practice02
   python toolCaller.py
   ```

3. **使用方法：**
   - 在终端中输入文件操作指令（如"列出D:\\test目录下的文件"）
   - 观察AI自动调用相应工具并返回结果
   - 可以进行连续的文件操作
   - 按Ctrl+C退出

4. **支持的指令示例：**
   - "列出D:\\test目录下的所有文件"
   - "将D:\\test目录下的old.txt重命名为new.txt"
   - "删除D:\\test目录下的temp.txt"
   - "在D:\\test目录下创建一个readme.txt，内容为'Hello World'"
   - "读取D:\\test目录下的config.txt内容"

### Practice 04 - 工具调用（增强版：文件管理+网络访问）
1. **配置环境：**
   - 使用与practice01相同的.env配置

2. **运行增强版工具调用客户端：**
   ```bash
   cd practice02
   python tool_chat_client.py
   ```

3. **使用方法：**
   - 在终端中输入文件操作或网络访问指令
   - 观察AI自动调用相应工具并返回结果
   - 可以进行连续的文件操作和网络访问
   - 按Ctrl+C退出

4. **支持的指令示例：**
   - "列出D:\\test目录下的所有文件"
   - "访问 https://www.example.com 并获取页面内容"
   - "在D:\\test目录下创建一个info.txt，内容为'测试内容'"
   - "读取D:\\test目录下的config.txt内容"
   - "帮我访问百度首页看看能否正常访问"

### Practice 05 - 聊天记录总结
1. **配置环境：**
   - 使用与practice01相同的.env配置

2. **运行聊天记录总结客户端：**
   ```bash
   cd practice03
   python chat_summary_client.py
   ```

3. **使用方法：**
   - 在终端中输入消息并按回车
   - 观察AI的实时流式响应
   - 当聊天超过5轮或上下文超过3000字符时，系统会自动进行总结
   - 继续输入新的问题，系统会保持对话上下文
   - 按Ctrl+C退出聊天

4. **查看结果：**
   - 实时的AI响应
   - 每次对话后的性能统计
   - 聊天轮数和上下文长度的实时显示
   - 自动总结的提示信息

5. **预期行为：**
   - 当聊天轮数超过5轮时，系统会自动总结前70%的内容
   - 当上下文长度超过3000字符时，系统会自动总结前70%的内容
   - 总结后会保留最后30%的聊天内容原文
   - 总结内容会作为系统消息添加到聊天历史中

### Practice 06 - 智能聊天日志与历史搜索
1. **配置环境：**
   - 使用与practice01相同的.env配置

2. **运行智能聊天日志客户端：**
   ```bash
   cd practice04
   python chat_logger_client.py
   ```

3. **使用方法：**
   - 在终端中输入消息并按回车
   - 观察AI的实时流式响应
   - 每5次聊天后，系统会自动提取关键信息并记录到日志
   - 使用搜索功能查找历史记录：
     - 输入 `/search 你的问题` 来搜索历史
     - 或说"查找聊天历史"、"回忆一下之前的内容"等
   - 按Ctrl+C退出聊天

4. **搜索功能示例：**
   - `/search 我们之前讨论过什么项目？`
   - `查找一下之前的聊天记录`
   - `回忆一下我们之前聊过什么`
   - `之前提到过的那个功能是什么？`

5. **查看结果：**
   - 实时的AI响应
   - 每次对话后的性能统计
   - 是否进入搜索模式的提示
   - 日志文件位置：`D:\chat-log\log.txt`

6. **预期行为：**
   - 每5次聊天自动触发5W规则信息提取
   - 提取的信息包括：Who、What、When、Where、Why
   - 信息自动追加到日志文件
   - 搜索历史时，系统会结合日志内容回答

### Practice 07 - 智能聊天与AnythingLLM集成（自动触发）
1. **配置环境：**
   - 在.env文件中添加AnythingLLM配置：
     ```
     # AnythingLLM 本地知识库配置
     ANYTHINGLLM_API_KEY=你的API密钥
     ANYTHINGLLM_WORKSPACE_SLUG=my-workspace
     ```

2. **运行聊天客户端：**
   ```bash
   cd practice02
   python chat_client.py
   ```

3. **使用方法：**
   - 在终端中输入消息并按回车
   - 当提到"文档仓库"、"文件仓库"或"仓库"时，系统会自动调用AnythingLLM
   - 观察AI的实时流式响应
   - 按Ctrl+C退出聊天

4. **触发示例：**
   - "文档仓库中有什么内容？"
   - "文件仓库里有关于机器学习的文档吗？"
   - "仓库里有项目的技术文档吗？"

5. **查看结果：**
   - 实时的AI响应
   - 工具调用的提示信息
   - 每次对话后的性能统计

### Practice 08 - 智能聊天与AnythingLLM集成（手动触发）
1. **配置环境：**
   - 使用与Practice 07相同的.env配置

2. **运行增强版聊天客户端：**
   ```bash
   cd practice04
   python anythingllm_client.py
   ```

3. **使用方法：**
   - 在终端中输入普通消息进行正常聊天
   - 输入`/anythingllm 你的问题`手动查询AnythingLLM
   - 观察AI的实时流式响应
   - 当聊天超过5轮或上下文超过3000字符时，系统会自动进行总结
   - 按Ctrl+C退出聊天

4. **使用示例：**
   - 普通聊天：`你好，今天天气怎么样？`
   - 查询AnythingLLM：`/anythingllm 什么是人工智能？`

5. **查看结果：**
   - 实时的AI响应
   - 每次对话后的性能统计
   - 聊天轮数和上下文长度的实时显示
   - 自动总结的提示信息

### Practice 09 - AnythingLLM查询测试
1. **配置环境：**
   - 使用与Practice 07相同的.env配置

2. **运行测试脚本：**
   ```bash
   cd practice04
   python test_anythingllm.py
   ```

3. **查看结果：**
   - 环境变量加载状态
   - ANYTHINGLLM_API_KEY和ANYTHINGLLM_WORKSPACE_SLUG配置
   - 测试查询的响应结果
   - 中文编码处理测试

## 支持的LLM服务
- 本地模型：通过Ollama等工具部署的本地模型
- 国内服务：智谱AI、百川智能等OpenAI兼容服务
- OpenAI官方：需要网络访问权限

## 扩展建议
- 添加更多API参数支持
- 实现批量请求功能
- 添加缓存机制
- 支持流式响应
- 实现不同模型的适配

## 技术栈
- Python 3.11+
- 标准库：os, json, time, http.client, urllib.parse, subprocess
- 无第三方依赖

## 注意事项
- 确保.env文件中的API密钥安全，不要提交到版本控制系统
- 对于本地模型，需要先启动模型服务
- 不同LLM服务的API格式可能略有差异，需要根据实际情况调整配置