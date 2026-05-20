# execute_chained_tool_call 函数文档

## 概述

`execute_chained_tool_call` 是一个完整的链式工具调用执行函数，实现了从初始化到最终回答的完整流程。

## 函数签名

```python
def execute_chained_tool_call(user_request, max_iterations=5, system_prompt=None):
    """
    执行完整的链式工具调用流程
    
    参数:
        user_request: 用户请求内容
        max_iterations: 最大迭代次数，默认5
        system_prompt: 自定义系统提示词（可选）
    
    返回:
        dict: 包含执行结果的字典
    """
```

## 返回结构

```python
{
    "success": bool,           # 执行是否成功
    "final_answer": str,       # 最终回答内容
    "context": ChainedCallContext,  # 上下文管理器实例
    "messages": list,          # 完整的消息历史
    "summary": str             # 链式调用总结报告
}
```

## 完整执行流程

```
┌─────────────────────────────────────────────────────────────────────┐
│                    execute_chained_tool_call                       │
├─────────────────────────────────────────────────────────────────────┤
│  1. 初始化阶段                                                     │
│     ├─ 构建系统提示词 (system_prompt)                              │
│     ├─ 初始化消息历史 (messages)                                   │
│     └─ 创建上下文管理器 (ChainedCallContext)                       │
│          ↓                                                         │
│  2. 主循环 (最多 max_iterations 次)                                │
│     ├─ 构建分析提示词 (build_analysis_prompt)                      │
│     ├─ 调用 LLM 分析 (call_llm)                                   │
│     ├─ 解析响应 (parse_llm_response)                              │
│     │    ↓                                                         │
│     ├─ [工具调用] 执行工具 → 记录上下文 → 提取变量 → 更新消息历史    │
│     │    ↓                                                         │
│     └─ [直接回答] 返回最终结果                                     │
│          ↓                                                         │
│  3. 结束阶段                                                       │
│     ├─ 生成最终总结回答                                            │
│     ├─ 停止上下文管理器                                            │
│     └─ 返回执行结果                                                │
└─────────────────────────────────────────────────────────────────────┘
```

## 核心步骤详解

### 步骤1：初始化消息历史

```python
messages = [
    {"role": "system", "content": system_prompt},
    {"role": "user", "content": user_request}
]
```

系统提示词包含：
- 链式工具调用能力说明
- 工作流程说明
- 可用工具列表
- 输出格式要求
- 注意事项

### 步骤2：构建分析提示词

`build_analysis_prompt(user_request, context)` 函数构建包含以下信息的提示词：

```python
prompt = """
用户请求: {user_request}

已执行步骤:
1. tool_name - 参数: {...}
   结果: ...
2. tool_name - 参数: {...}
   结果: ...

当前可用变量:
- var1: value...
- var2: value...

请分析以上信息，决定下一步操作：
1. 如果需要继续调用工具，请输出工具调用
2. 如果任务已完成，请直接给出最终回答
"""
```

### 步骤3：调用 LLM 分析

```python
response = call_llm(messages, TOOLS)
```

### 步骤4：解析 LLM 响应

`parse_llm_response(response)` 支持两种格式：

**格式1：OpenAI 标准 tool_calls 格式**
```python
{
    "type": "tool_call",
    "tool_calls": [
        {"name": "list_files", "arguments": {"directory": "."}}
    ]
}
```

**格式2：JSON 格式工具调用**
```python
{"tool_name": "list_files", "arguments": {"directory": "."}}
```

**格式3：直接回答**
```python
{
    "type": "direct_answer",
    "content": "任务已完成，结果如下：..."
}
```

### 步骤5：执行工具调用

```python
for tool_call in tool_calls:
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
    
    # 更新消息历史
    messages.append({
        "role": "tool",
        "tool_call_id": f"call_{iteration}_{tool_name}",
        "name": tool_name,
        "content": tool_result
    })
```

### 步骤6：生成最终回答

当达到最大迭代次数或 LLM 直接回答时：

```python
messages.append({
    "role": "user", 
    "content": "请总结以上操作过程，给出最终回答。"
})

final_response = call_llm(messages)
final_answer = choice.get('message', {}).get('content', '')
```

## 辅助函数

### 1. build_analysis_prompt

```python
def build_analysis_prompt(user_request, context):
    """
    构建分析提示词，包含用户请求和已执行的步骤历史
    
    参数:
        user_request: 用户原始请求
        context: ChainedCallContext 实例
    
    返回:
        str: 构建好的分析提示词
    """
```

### 2. parse_llm_response

```python
def parse_llm_response(response):
    """
    解析 LLM 响应，支持 JSON 格式和 tool_calls 格式
    
    参数:
        response: LLM 响应（dict 或 str）
    
    返回:
        dict: 解析结果
    """
```

## 使用示例

### 示例1：基本使用

```python
result = execute_chained_tool_call(
    user_request="列出当前目录的文件，找出最大的文件并读取",
    max_iterations=5
)

if result['success']:
    print("最终回答:", result['final_answer'])
    print("执行步骤:", len(result['context'].history))
    print("总结:\n", result['summary'])
```

### 示例2：自定义系统提示词

```python
custom_prompt = """你是一个专业的文件管理助手。
请使用工具完成用户的文件操作请求。
"""

result = execute_chained_tool_call(
    user_request="创建一个新文件并写入内容",
    max_iterations=3,
    system_prompt=custom_prompt
)
```

### 示例3：获取详细执行信息

```python
result = execute_chained_tool_call(
    user_request="访问 https://example.com 并保存内容"
)

context = result['context']

# 遍历执行历史
for step in context.history:
    print(f"步骤 {step['iteration']}: {step['tool_name']}")
    print(f"参数: {step['arguments']}")
    print(f"结果: {step['result'][:50]}...")

# 获取中间变量
print("\n中间变量:")
for name, value in context.variables.items():
    print(f"{name}: {value}")
```

## 执行流程示例

### 输入输出示例

**输入：**
```
用户请求: "列出 D:\test 目录的文件，找出最大的文件并读取其内容"
```

**执行过程：**
```
[链式调用] 第 1/5 轮
[链式调用] 分析提示词已构建
[链式调用] 调用 LLM 分析...
[链式调用] 检测到 1 个工具调用
[链式调用] 执行工具: list_files
[链式调用] 参数: {"directory": "D:\\test"}
执行工具: list_files
参数: {"directory": "D:\\test"}
结果: {"status": "success", "data": [{"name": "file1.txt", "size": 1024}, {"name": "large.txt", "size": 8192}]}
[链式调用上下文] 第 1 步: list_files
[链式调用上下文] 设置变量: list_result = [{"name": "file1.txt", "size": 1024}, {"name": "large.txt", "size": 8192}]...
[链式调用上下文] 设置变量: list_length = 2
[链式调用] 工具执行完成，继续下一轮

[链式调用] 第 2/5 轮
[链式调用] 分析提示词已构建
[链式调用] 调用 LLM 分析...
[链式调用] 检测到 1 个工具调用
[链式调用] 执行工具: read_file
[链式调用] 参数: {"directory": "D:\\test", "file_name": "large.txt"}
执行工具: read_file
参数: {"directory": "D:\\test", "file_name": "large.txt"}
结果: {"status": "success", "data": "这是最大文件的内容..."}
[链式调用上下文] 第 2 步: read_file
[链式调用上下文] 设置变量: data = 这是最大文件的内容...
[链式调用] 工具执行完成，继续下一轮

[链式调用] 第 3/5 轮
[链式调用] 分析提示词已构建
[链式调用] 调用 LLM 分析...
[链式调用] 任务完成，直接回答

最终回答: 已完成文件分析！D:\test 目录中最大的文件是 large.txt (8192字节)，其内容为："这是最大文件的内容..."

链式调用总结报告
==================================================
总迭代次数: 2
最大迭代次数: 5
状态: completed
总耗时: 1.56 秒

执行步骤:
  1. list_files
     参数: {"directory": "D:\\test"}...
     结果: {"status": "success", "data": [...]}...
  2. read_file
     参数: {"directory": "D:\\test", "file_name": "large.txt"}...
     结果: {"status": "success", "data": "这是最大文件的内容..."}...

中间变量:
  list_result: [{"name": "file1.txt", "size": 1024}, {"name": "large.txt", "size": 8192}]...
  list_length: 2...
  data: 这是最大文件的内容...
==================================================
```

## 错误处理

### 异常处理机制

```python
try:
    # 主循环逻辑
    for iteration in range(max_iterations):
        # ... 执行逻辑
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
```

### 可能的错误类型

| 错误类型 | 处理方式 |
|----------|----------|
| LLM 调用失败 | 停止执行，返回错误信息 |
| 响应解析失败 | 停止执行，返回错误信息 |
| 工具执行失败 | 记录错误，继续或停止（取决于策略） |
| 网络错误 | 停止执行，返回错误信息 |
| 超过最大迭代次数 | 生成总结回答 |

## 配置参数

### max_iterations

控制最大迭代次数，防止无限循环：

```python
result = execute_chained_tool_call(
    user_request="复杂任务",
    max_iterations=10  # 增加最大迭代次数
)
```

### system_prompt

自定义系统提示词：

```python
custom_prompt = """你是一个专业的数据分析师。
请分析用户请求并使用合适的工具完成任务。
"""

result = execute_chained_tool_call(
    user_request="分析数据文件",
    system_prompt=custom_prompt
)
```

## 与 ChainedCallContext 的集成

`execute_chained_tool_call` 与 `ChainedCallContext` 紧密配合：

| 功能 | ChainedCallContext | execute_chained_tool_call |
|------|-------------------|--------------------------|
| 状态管理 | 存储历史记录 | 使用历史构建提示词 |
| 变量管理 | 存储中间变量 | 自动提取和使用变量 |
| 迭代控制 | 检查是否耗尽 | 控制循环次数 |
| 总结生成 | 生成总结报告 | 返回总结结果 |

## 设计亮点

### 1. 完整的流程封装

将链式调用的完整流程封装在一个函数中，简化使用：

```python
# 之前需要多个步骤
context = ChainedCallContext()
context.start()
# ... 手动管理循环和状态

# 现在只需一行
result = execute_chained_tool_call(user_request)
```

### 2. 灵活的响应解析

支持多种响应格式：
- OpenAI 标准 tool_calls 格式
- JSON 格式工具调用
- 直接文本回答

### 3. 自动变量提取

从工具执行结果中自动提取变量，供后续步骤使用：

```python
# 工具返回 {"status": "success", "data": {"name": "test", "value": 100}}
# 自动设置变量: name="test", value=100
```

### 4. 详细的调试信息

输出详细的执行过程信息，便于调试和理解：

```
[链式调用] 第 1/5 轮
[链式调用] 分析提示词已构建
[链式调用] 调用 LLM 分析...
[链式调用] 检测到 1 个工具调用
[链式调用] 执行工具: list_files
```

### 5. 优雅的结束处理

当达到最大迭代次数时，自动生成总结回答：

```python
messages.append({
    "role": "user", 
    "content": "请总结以上操作过程，给出最终回答。"
})
final_response = call_llm(messages)
```

## 扩展建议

### 1. 添加条件分支支持

```python
def execute_chained_tool_call(user_request, max_iterations=5, system_prompt=None):
    # 添加条件分支逻辑
    if context.get_variable('has_error'):
        # 处理错误情况
        pass
```

### 2. 添加并行工具调用

```python
# 并行执行多个工具
results = parallel_execute_tools(tool_calls)
for result in results:
    context.add_step(result['tool_name'], result['arguments'], result['result'])
```

### 3. 添加回滚机制

```python
def rollback(context, steps=1):
    """回滚指定步数"""
    context.history = context.history[:-steps]
    context.current_iteration -= steps
```

### 4. 添加性能监控

```python
def get_performance_stats(context):
    """获取性能统计"""
    stats = {
        "total_time": context.end_time - context.start_time,
        "avg_time_per_step": (context.end_time - context.start_time) / context.current_iteration
    }
    return stats
```

## 总结

`execute_chained_tool_call` 函数提供了完整的链式工具调用执行流程：

- **初始化**：构建消息历史和上下文
- **循环分析**：调用 LLM 决定下一步操作
- **工具执行**：执行工具并记录结果
- **变量提取**：自动提取中间变量
- **最终回答**：生成总结并返回结果

这个函数是链式工具调用的核心入口，简化了复杂多步骤任务的执行过程。
