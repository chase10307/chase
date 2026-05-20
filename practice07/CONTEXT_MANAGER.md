# ChainedCallContext 链式调用上下文管理器

## 概述

`ChainedCallContext` 是一个用于管理链式工具调用的上下文管理器类，它提供了以下核心功能：

1. **状态管理**：记录每一步的调用和结果
2. **中间变量存储**：在多个工具调用之间传递数据
3. **迭代控制**：设置最大迭代次数，防止无限循环
4. **结果提取**：自动从工具执行结果中提取变量

## 类定义

```python
class ChainedCallContext:
    def __init__(self, max_iterations=5):
        """
        初始化上下文管理器
        
        参数:
            max_iterations: 最大迭代次数，默认5
        """
```

## 核心属性

| 属性 | 类型 | 说明 |
|------|------|------|
| `max_iterations` | int | 最大迭代次数 |
| `current_iteration` | int | 当前迭代次数 |
| `history` | list | 调用历史记录 |
| `variables` | dict | 中间变量存储 |
| `status` | str | 当前状态（running/completed/error） |
| `final_result` | any | 最终结果 |
| `start_time` | float | 开始时间 |
| `end_time` | float | 结束时间 |

## 核心方法

### 1. `start()` - 开始链式调用

```python
def start(self):
    """开始链式调用"""
```

### 2. `stop(final_result=None)` - 停止链式调用

```python
def stop(self, final_result=None):
    """
    停止链式调用
    
    参数:
        final_result: 最终结果
    """
```

### 3. `is_exhausted()` - 检查是否达到最大迭代次数

```python
def is_exhausted(self):
    """检查是否已达到最大迭代次数"""
    return self.current_iteration >= self.max_iterations
```

### 4. `add_step(tool_name, arguments, result)` - 添加调用记录

```python
def add_step(self, tool_name, arguments, result):
    """
    添加一步调用记录
    
    参数:
        tool_name: 工具名称
        arguments: 调用参数
        result: 工具执行结果
    """
```

### 5. `set_variable(name, value)` - 设置中间变量

```python
def set_variable(self, name, value):
    """
    设置中间变量
    
    参数:
        name: 变量名称
        value: 变量值
    """
```

### 6. `get_variable(name, default=None)` - 获取中间变量

```python
def get_variable(self, name, default=None):
    """
    获取中间变量
    
    参数:
        name: 变量名称
        default: 默认值
    
    返回:
        变量值或默认值
    """
```

### 7. `extract_variables_from_result(result)` - 从结果中提取变量

```python
def extract_variables_from_result(self, result):
    """
    从工具执行结果中提取变量
    
    参数:
        result: 工具执行结果（JSON字符串）
    
    返回:
        提取是否成功
    """
```

### 8. `generate_summary()` - 生成总结报告

```python
def generate_summary(self):
    """
    生成链式调用的总结报告
    
    返回:
        总结报告字符串
    """
```

### 9. `export_to_json()` - 导出为JSON

```python
def export_to_json(self):
    """
    导出上下文数据为 JSON
    
    返回:
        JSON 字符串
    """
```

## 使用方式

### 方式1：使用 with 语句（推荐）

```python
with ChainedCallContext(max_iterations=5) as context:
    messages, context = execute_chained_tool_calls_with_context(messages, context)

# 生成总结报告
print(context.generate_summary())

# 访问中间变量
result = context.get_variable('last_result')
```

### 方式2：手动管理

```python
context = ChainedCallContext(max_iterations=5)
context.start()

try:
    while not context.is_exhausted():
        # 执行工具调用
        tool_result = execute_tool_call(tool_call)
        
        # 添加调用记录
        context.add_step(tool_name, arguments, tool_result)
        
        # 提取变量
        context.extract_variables_from_result(tool_result)
        
        # 检查是否继续
        if not need_continue():
            break
finally:
    context.stop()

# 生成总结
print(context.generate_summary())
```

## 工作流程

```
┌─────────────────────────────────────────────────────────────┐
│                    ChainedCallContext                       │
├─────────────────────────────────────────────────────────────┤
│  1. start()  ─────→ 初始化状态，记录开始时间               │
│       ↓                                                     │
│  2. add_step() ───→ 记录每一步调用（工具名、参数、结果）    │
│       ↓                                                     │
│  3. extract_variables_from_result() → 提取中间变量         │
│       ↓                                                     │
│  4. is_exhausted() ─→ 检查是否达到最大迭代次数            │
│       ↓                                                     │
│  5. stop()  ────────→ 记录结束时间，生成总结               │
└─────────────────────────────────────────────────────────────┘
```

## 示例输出

### 链式调用总结报告

```
链式调用总结报告
==================================================
总迭代次数: 3
最大迭代次数: 5
状态: completed
总耗时: 2.35 秒

执行步骤:
  1. list_files
     参数: {"directory": "D:\\test"}...
     结果: {"status": "success", "data": [...]}...
  2. read_file
     参数: {"directory": "D:\\test", "file_name": "data.txt"}...
     结果: {"status": "success", "data": "Hello World"}...
  3. create_file
     参数: {"directory": "D:\\output", "file_name": "result.txt", "content": "Hello World"}...
     结果: {"status": "success", "message": "文件已创建"}...

中间变量:
  list_result: [{"name": "data.txt", "size": 11}]...
  list_length: 1...
  data: Hello World...
==================================================
```

## 设计亮点

### 1. 自动变量提取

从工具执行结果中自动提取变量：

```python
# 如果结果是字典
{"status": "success", "data": {"name": "test", "value": 100}}
# 会自动设置变量: name="test", value=100

# 如果结果是列表
{"status": "success", "data": [1, 2, 3]}
# 会自动设置变量: list_result=[1,2,3], list_length=3
```

### 2. 迭代保护

通过 `max_iterations` 参数防止无限循环：

```python
if context.is_exhausted():
    print("已达到最大迭代次数，停止调用")
    break
```

### 3. 上下文管理器支持

支持 `with` 语句，自动管理生命周期：

```python
with ChainedCallContext(max_iterations=5) as context:
    # 执行链式调用
    execute_chained_tool_calls_with_context(messages, context)
# 自动调用 stop()
```

### 4. 详细的历史记录

每一步都记录完整的上下文：

```python
step = {
    "iteration": 1,
    "tool_name": "list_files",
    "arguments": {"directory": "."},
    "result": "{...}",
    "timestamp": 1620000000.0,
    "variables_snapshot": {...}  # 记录当前变量状态
}
```

## 与 execute_chained_tool_calls_with_context 的集成

`execute_chained_tool_calls_with_context` 函数专门设计用于与 `ChainedCallContext` 配合使用：

```python
def execute_chained_tool_calls_with_context(messages, context):
    if context.is_exhausted():
        return messages, context
    
    # 调用LLM获取工具调用
    response = call_llm(messages, TOOLS)
    
    # 执行工具调用
    for tool_call in tool_calls:
        tool_result = execute_tool_call(tool_call)
        
        # 记录调用步骤
        context.add_step(tool_name, arguments, tool_result)
        
        # 提取变量
        context.extract_variables_from_result(tool_result)
    
    # 递归调用
    return execute_chained_tool_calls_with_context(messages, context)
```

## 扩展建议

### 1. 添加条件分支支持

```python
def set_branch_condition(self, condition, branch_name):
    """设置条件分支"""
    pass

def get_branch(self, branch_name):
    """获取分支上下文"""
    pass
```

### 2. 添加回滚机制

```python
def rollback(self, steps_to_rollback=1):
    """回滚指定步数"""
    pass
```

### 3. 添加性能监控

```python
def get_performance_stats(self):
    """获取性能统计"""
    pass
```

## 总结

`ChainedCallContext` 类提供了完整的链式调用管理能力：

- **状态管理**：完整记录每一步调用
- **变量传递**：支持中间数据的存储和提取
- **迭代控制**：防止无限循环
- **易于使用**：支持 `with` 语句
- **可扩展性**：预留了扩展接口

这个类是构建复杂链式工具调用应用的基础组件。
