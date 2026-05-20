# Practice 07 快速开始指南

## 快速开始

### 1. 运行主程序

```bash
cd practice07
python tool_client.py
```

### 2. 测试链式调用

在交互界面中输入以下示例：

#### 示例1：文件分析链
```
列出当前目录的文件，找出最大的文件并读取
```

#### 示例2：网页保存链
```
访问 https://www.example.com 并将内容保存到当前目录的 webpage.html
```

#### 示例3：多步骤操作
```
列出当前目录的文件，读取 tool_client.py 的前50行内容，然后创建一个新文件保存这些内容
```

### 3. 运行测试脚本

```bash
python test_chained_calls.py
```

### 4. 查看示例

```bash
python examples.py
```

## 核心特性

### 链式工具调用

- **递归执行**：工具按顺序执行，后一个使用前一个的输出
- **智能决策**：LLM 根据中间结果自主决定下一步
- **参数传递**：自动将前一个工具的输出作为后一个工具的参数
- **深度控制**：通过 `MAX_CHAIN_LENGTH` 环境变量控制最大调用深度

### 配置

在 `.env` 文件中添加：

```bash
# 最大链式调用深度（可选，默认5）
MAX_CHAIN_LENGTH=5
```

## 调试信息

程序会输出详细的链式调用信息：

```
[链式调用] 当前深度: 1/5
执行工具: list_files
参数: {"directory": "."}
结果: {"status": "success", "data": [...]}
[链式调用] 检测到 1 个工具调用
[链式调用] 工具执行完成，继续分析是否需要进一步调用...
============================================================
```

## 常见问题

### Q: 如何增加链式调用的深度？

A: 在 `.env` 文件中设置 `MAX_CHAIN_LENGTH` 参数

### Q: 链式调用为什么会停止？

A: 可能原因：
- LLM 判断任务已完成
- 达到最大调用深度
- 工具执行失败

### Q: 如何调试链式调用？

A: 查看输出中的调试信息，包括：
- 当前调用深度
- 执行的工具和参数
- 工具执行结果
- LLM 的决策过程

## 更多信息

- 详细文档：[README.md](README.md)
- 实现总结：[IMPLEMENTATION.md](IMPLEMENTATION.md)
- 测试脚本：[test_chained_calls.py](test_chained_calls.py)
- 示例脚本：[examples.py](examples.py)
