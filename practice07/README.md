# Practice 07 - 链式工具调用

## 教学目标

本练习基于 practice06，实现**链式工具调用（Chained Tool Calls）**功能，即前一个工具的输出作为后一个工具的输入参数，让 LLM 能够根据中间结果自主决定下一步工具调用。

## 核心概念

### 什么是链式工具调用？

链式工具调用是指：
1. **顺序执行**：多个工具按顺序执行，后一个工具使用前一个工具的输出
2. **智能决策**：LLM 根据前一个工具的结果，自主决定是否需要调用下一个工具
3. **参数传递**：前一个工具的输出结果作为后一个工具的输入参数
4. **自动终止**：当任务完成或无法继续时，自动停止链式调用

### 与传统工具调用的区别

| 特性 | 传统工具调用 | 链式工具调用 |
|------|------------|------------|
| 执行方式 | 一次性调用多个工具 | 递归式调用，逐步深入 |
| 决策机制 | 用户指定所有工具 | LLM 自主决策下一步 |
| 参数传递 | 用户直接提供 | 前一工具输出自动传递 |
| 灵活性 | 较低 | 较高 |

## 核心实现

### 1. 链式调用上下文管理器

`ChainedCallContext` 类用于管理链式工具调用的状态和数据传递：

```python
class ChainedCallContext:
    def __init__(self, max_iterations=5):
        self.max_iterations = max_iterations
        self.current_iteration = 0
        self.history = []
        self.variables = {}
        self.status = "running"
        # ... 其他属性
    
    def add_step(self, tool_name, arguments, result):
        """记录每一步调用"""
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
    
    def set_variable(self, name, value):
        """设置中间变量"""
        self.variables[name] = value
    
    def get_variable(self, name, default=None):
        """获取中间变量"""
        return self.variables.get(name, default)
    
    def extract_variables_from_result(self, result):
        """从工具执行结果中自动提取变量"""
        # ... 实现逻辑
    
    def generate_summary(self):
        """生成链式调用总结报告"""
        # ... 实现逻辑
    
    def __enter__(self):
        self.start()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.stop()
        return False
```

### 2. 使用上下文管理器的链式调用函数

```python
def execute_chained_tool_calls_with_context(messages, context):
    if context.is_exhausted():
        print(f"[链式调用] 已达到最大迭代次数 {context.max_iterations}")
        return messages, context
    
    response = call_llm(messages, TOOLS)
    
    if not response:
        return messages, context
    
    choice = response.get('choices', [{}])[0]
    message = choice.get('message', {})
    
    if not message.get('tool_calls'):
        return messages, context
    
    for tool_call in message.get('tool_calls', []):
        tool_name = tool_call.get('function', {}).get('name')
        arguments = tool_call.get('function', {}).get('arguments', {})
        tool_result = execute_tool_call(tool_call)
        
        context.add_step(tool_name, arguments, tool_result)
        context.extract_variables_from_result(tool_result)
        
        messages.append({
            "role": "tool",
            "tool_call_id": tool_call.get('id'),
            "name": tool_name,
            "content": tool_result
        })
    
    return execute_chained_tool_calls_with_context(messages, context)
```

### 3. 关键特性

| 特性 | 说明 |
|------|------|
| **状态管理** | 记录每一步调用的工具名、参数、结果和时间戳 |
| **中间变量** | 在多个工具调用之间传递数据，支持自动提取 |
| **迭代控制** | 通过 `max_iterations` 参数防止无限循环 |
| **上下文管理器** | 支持 `with` 语句，自动管理生命周期 |
| **自动变量提取** | 从工具执行结果中自动提取变量供后续步骤使用 |
| **总结报告** | 生成详细的链式调用总结报告 |

## 使用场景示例

### 场景 1：文件分析链

**用户需求**："帮我分析 D:\\test 目录下的所有文件，找出最大的文件并读取其内容"

**执行流程**：
```
步骤 1: list_files("D:\\test")
  ↓
  返回: [{"name": "file1.txt", "size": 1024}, {"name": "file2.txt", "size": 2048}, ...]
  ↓
步骤 2: LLM 分析结果，找出最大文件 file2.txt
  ↓
步骤 3: read_file("D:\\test", "file2.txt")
  ↓
  返回: file2.txt 的内容
  ↓
步骤 4: LLM 总结分析结果
```

### 场景 2：网页保存链

**用户需求**："访问 https://www.example.com 获取内容，然后创建一个文件保存内容"

**执行流程**：
```
步骤 1: fetch_webpage("https://www.example.com")
  ↓
  返回: 网页 HTML 内容
  ↓
步骤 2: LLM 提取网页内容
  ↓
步骤 3: create_file("D:\\test", "webpage.html", "<html>...</html>")
  ↓
  返回: 文件创建成功
  ↓
步骤 4: LLM 确认操作完成
```

### 场景 3：历史搜索链

**用户需求**："搜索聊天历史，找出之前讨论的项目"

**执行流程**：
```
步骤 1: search_chat_history("讨论的项目")
  ↓
  返回: 包含历史记录的搜索提示
  ↓
步骤 2: LLM 分析历史记录
  ↓
步骤 3: 生成总结性回复
```

## 配置说明

### 环境变量

在 `.env` 文件中添加以下配置：

```bash
# 最大链式调用深度（默认：5）
MAX_CHAIN_LENGTH=5
```

### 参数说明

- `MAX_CHAIN_LENGTH`：控制链式调用的最大深度，防止无限递归
  - 建议值：3-10
  - 过小可能导致复杂任务无法完成
  - 过大可能导致不必要的资源消耗

## 系统提示词设计

系统提示词强调了链式调用的能力：

```
【链式工具调用能力】
你能够根据前一个工具的输出结果，自主决定是否需要调用下一个工具，
并将前一个工具的输出作为后一个工具的输入参数。

【工作流程】
1. 分析用户需求，确定初始工具调用
2. 执行工具并获取结果
3. 分析工具输出，判断是否需要进一步操作
4. 如果需要，选择下一个工具并传递相关参数
5. 重复步骤2-4，直到完成用户需求或无法继续
6. 生成最终回复，总结整个操作过程
```

## 运行方法

### 1. 配置环境

```bash
# 确保 .env 文件存在并配置正确
cd practice07
python tool_client.py
```

### 2. 测试链式调用

在交互界面中输入以下测试命令：

```bash
# 测试 1：文件分析链
列出 D:\\test 目录的文件，找出最大的文件并读取

# 测试 2：网页保存链
访问 https://www.example.com 并将内容保存到 D:\\test\\webpage.html

# 测试 3：多步骤文件操作
列出 D:\\test 目录的文件，找出所有 .txt 文件，读取它们的内容并合并到一个新文件中
```

## 调试信息

程序会输出详细的链式调用信息：

```
[链式调用] 当前深度: 1/5
执行工具: list_files
参数: {"directory": "D:\\test"}
结果: {"status": "success", "data": [...]}
[链式调用] 检测到 1 个工具调用
[链式调用] 工具执行完成，继续分析是否需要进一步调用...
============================================================
[链式调用] 当前深度: 2/5
执行工具: read_file
参数: {"directory": "D:\\test", "file_name": "large_file.txt"}
结果: {"status": "success", "data": "..."}
[链式调用] 检测到 0 个工具调用
```

## 教学要点

### 1. 理解递归调用

链式工具调用使用递归实现，每次调用都会：
- 执行当前工具
- 将结果添加到消息历史
- 递归调用自身，让 LLM 决定下一步

### 2. 掌握参数传递

前一个工具的输出通过消息历史传递给 LLM，LLM 从中提取信息作为下一个工具的参数。

### 3. 控制调用深度

通过 `max_chain_length` 参数限制递归深度，防止无限循环和资源浪费。

### 4. 智能终止机制

当 LLM 不再返回工具调用时，递归自动终止，生成最终回复。

## 常见问题

### Q1: 为什么链式调用会提前停止？

A: 可能原因：
- LLM 判断任务已完成
- 达到最大调用深度
- 工具执行失败

### Q2: 如何增加链式调用的深度？

A: 在 `.env` 文件中设置 `MAX_CHAIN_LENGTH` 参数：

```bash
MAX_CHAIN_LENGTH=10
```

### Q3: 链式调用失败如何调试？

A: 查看输出中的调试信息：
- 检查工具执行结果
- 观察 LLM 的决策过程
- 确认消息历史是否正确传递

## 扩展练习

1. **添加链式调用可视化**：生成调用链的图形化展示
2. **实现条件分支**：根据工具结果选择不同的后续工具
3. **添加回滚机制**：当某个工具失败时，回滚之前的操作
4. **优化性能**：缓存工具结果，避免重复调用

## 总结

链式工具调用是 LLM 应用的重要特性，它使 AI 能够：
- 自主规划复杂任务
- 根据中间结果调整策略
- 实现更智能的自动化操作

通过本练习，你掌握了：
- 递归式工具调用的实现
- 参数传递机制
- 智能决策逻辑
- 深度控制方法
