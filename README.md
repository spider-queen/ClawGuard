<p align="center">
  <a href="README.md">中文</a> | <a href="README-en.md">English</a>
</p>

<div align="center">

# ClawGuard

### A Security-Governed and Auditable Agent Harness

一个面向真实 Agent 工具调用场景的安全治理运行框架，让模型可以执行任务，同时让每一次工具调用都具备风险边界、权限记录和审计痕迹。

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-Agent%20Loop-1f6feb)
![Conda](https://img.shields.io/badge/Conda-managed-44A833?logo=anaconda&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

</div>

---

## 为什么做 ClawGuard

Agent 的价值来自模型能够调用工具、读写文件、执行命令和维护上下文；风险也恰恰来自这些能力。一旦工具调用缺少边界，Agent 很容易变成一个难以复盘、难以约束的黑箱执行器。

ClawGuard 的目标是把 Agent 放进一个更可控的运行框架里：模型负责推理和决策，ClawGuard 负责工具治理、沙箱边界、权限检查和行为审计。

```text
Agent Harness = Tools + Context + Sandbox + Permission + Audit
```

## 设计目标

- **先治理，再执行**：工具不是直接暴露给模型，而是先经过风险等级和工具策略描述。
- **限制执行边界**：文件和 Shell 操作默认限制在受控工作区，避免越权访问本地环境。
- **保留审计证据**：关键行为写入结构化 JSONL 日志，便于调试、追踪和复盘。
- **保持工程可运行**：提供 CLI、配置向导、审计监控和 Conda 环境，保证项目可以被实际启动和验证。

## 项目特点

| 特点 | 说明 |
| --- | --- |
| 工具风险策略 | 通过 `RiskLevel` 和 `ToolPolicy` 描述工具风险、审批要求、dry-run 能力和自治限制 |
| 权限检查审计 | 工具执行前写入 `permission_check` 事件，使高风险动作有迹可查 |
| 沙箱化工具执行 | 文件读写和 Shell 执行限制在 `workspace/office` 工作区内 |
| 安全路径校验 | 使用真实路径解析和公共路径比较，降低路径穿越和同前缀绕过风险 |
| 安全计算器 | 使用 AST 白名单执行数学表达式，不依赖 `eval` |
| 实时审计监控 | 通过 Rich 终端查看模型输入、工具调用、工具结果和系统事件 |

## 安全治理链路

```text
Tool Request
    |
    v
RiskLevel + ToolPolicy
    |
    v
Permission Check
    |
    v
Sandbox Execution
    |
    v
JSONL Audit Event
```

这条链路让工具调用不再只是“模型决定后直接执行”，而是被拆成风险描述、权限检查、受控执行和审计记录几个清晰步骤。

## 运行组件

| 组件 | 说明 |
| --- | --- |
| CLI 入口 | 提供 `clawguard config`、`clawguard run`、`clawguard monitor` 等命令 |
| Agent Loop | 基于 LangGraph 组织模型回复、工具调用和状态流转 |
| Tool Registry | 统一注册内置工具，并为工具附加风险策略元数据 |
| Sandbox Tools | 处理受控文件读写和 Shell 执行，限制操作边界 |
| Audit Logger | 将关键事件写入 JSONL 日志，方便后续检索和回放 |
| Monitor | 在终端中实时查看模型输入、工具调用、工具结果和系统动作 |

## 治理边界

ClawGuard 关注的是 Agent 运行时的工具治理，而不是替代模型本身的安全能力。当前实现重点覆盖以下边界：

- **路径边界**：文件操作必须落在受控工作区内，避免访问用户主目录或项目外路径。
- **命令边界**：Shell 工具对危险命令和非预期执行场景进行限制。
- **权限边界**：工具执行前记录风险等级和权限检查事件，为后续人工审批扩展保留接口。
- **审计边界**：关键行为以结构化事件保存，而不是只依赖终端输出。

这些边界让 ClawGuard 更像一个可验证的 Agent Runtime，而不是只靠 Prompt 约束模型行为。

## 快速开始

### 1. 创建 Conda 环境

```powershell
cd E:\LLM\Projects\ClawGuard
conda env create -f environment.yml
conda activate clawguard
```

如果环境已存在：

```powershell
conda activate clawguard
pip install -e .
```

### 2. 配置模型

复制配置模板：

```powershell
copy .env.example .env
```

编辑 `.env`，填入模型提供商与 API Key：

```env
DEFAULT_PROVIDER=aliyun
DEFAULT_MODEL=glm-5
OPENAI_API_KEY=your-api-key
OPENAI_API_BASE=https://coding.dashscope.aliyuncs.com/v1
```

也可以使用交互式配置向导：

```powershell
clawguard config
```

### 支持的模型配置

ClawGuard 通过 `.env` 管理模型参数，支持 OpenAI 兼容接口、Anthropic 和 Ollama 等运行方式。

| 配置项 | 说明 |
| --- | --- |
| `DEFAULT_PROVIDER` | 模型提供商，例如 `openai`、`anthropic`、`aliyun`、`tencent`、`z.ai`、`ollama` |
| `DEFAULT_MODEL` | 默认模型名称 |
| `OPENAI_API_KEY` | OpenAI 或兼容接口的 API Key |
| `OPENAI_API_BASE` | OpenAI 兼容接口 Base URL |
| `ANTHROPIC_API_KEY` | Anthropic API Key |
| `OLLAMA_BASE_URL` | 本地 Ollama 服务地址 |

### 3. 启动 Agent

```powershell
clawguard run
```

### 4. 查看审计监控

```powershell
clawguard monitor
```

## 安全模型

| 能力 | 作用 |
| --- | --- |
| 风险等级 | 将工具风险分为 `safe`、`low`、`medium`、`high`、`critical` |
| 工具策略 | 描述工具审批、dry-run、速率限制、自治拒绝等策略 |
| 权限审计 | 工具执行前写入 `permission_check` 审计事件 |
| 沙箱工具 | 将文件和 Shell 操作限制在受控工作区 |
| 安全计算器 | 使用 AST 白名单进行表达式计算 |
| 行为日志 | 保存可检索、可回放的 JSONL 行为日志 |

## 审计事件示例

```json
{
  "event_type": "permission_check",
  "tool": "execute_office_shell",
  "risk_level": "high",
  "requires_approval": true,
  "allowed": false
}
```

字段含义：

| 字段 | 说明 |
| --- | --- |
| `event_type` | 审计事件类型 |
| `tool` | 触发事件的工具名称 |
| `risk_level` | 当前工具调用的风险等级 |
| `requires_approval` | 是否需要人工审批 |
| `allowed` | 当前策略是否允许继续执行 |

## License

MIT
