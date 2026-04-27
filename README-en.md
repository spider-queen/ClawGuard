<p align="center">
  <a href="README.md">中文</a> | <a href="README-en.md">English</a>
</p>

<div align="center">

# ClawGuard

### A Security-Governed and Auditable Agent Harness

A security-governed runtime harness for real-world agent tool use. ClawGuard lets models act through tools while preserving risk boundaries, permission records, and audit trails for every critical action.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-Agent%20Loop-1f6feb)
![Conda](https://img.shields.io/badge/Conda-managed-44A833?logo=anaconda&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

</div>

---

## Why ClawGuard

Agents are useful because they can call tools, read and write files, execute commands, and maintain context. Those same capabilities also create risk. Without clear boundaries, an agent can become a black-box executor that is hard to constrain and hard to review.

ClawGuard puts the agent inside a more governable runtime: the model reasons and decides, while ClawGuard handles tool governance, sandbox boundaries, permission checks, and behavior auditing.

```text
Agent Harness = Tools + Context + Sandbox + Permission + Audit
```

## Design Goals

- **Govern before execution**: tools are described through risk levels and policies before they are exposed for execution.
- **Constrain runtime boundaries**: file and shell operations are scoped to a controlled workspace by default.
- **Preserve audit evidence**: critical events are written as structured JSONL logs for debugging, tracing, and review.
- **Stay runnable as an engineering project**: CLI commands, config wizard, audit monitor, and Conda environment are included.

## Highlights

| Feature | Description |
| --- | --- |
| Tool risk policies | Uses `RiskLevel` and `ToolPolicy` to describe tool risk, approval needs, dry-run support, and autonomy limits |
| Permission audit | Emits a `permission_check` event before tool execution so high-risk actions remain traceable |
| Sandboxed execution | Restricts file operations and shell execution to the `workspace/office` workspace |
| Safer path validation | Uses resolved real paths and common-path checks to reduce traversal and same-prefix bypass risk |
| Safe calculator | Evaluates math expressions through an AST whitelist instead of `eval` |
| Live audit monitor | Uses a Rich terminal monitor to inspect model inputs, tool calls, tool results, and system events |

## Security Governance Flow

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

This flow keeps tool use from being a direct model-to-execution jump. Each action is split into risk description, permission check, controlled execution, and audit logging.

## Runtime Components

| Component | Description |
| --- | --- |
| CLI entry | Provides `clawguard config`, `clawguard run`, `clawguard monitor`, and related commands |
| Agent loop | Uses LangGraph to coordinate model responses, tool calls, and state transitions |
| Tool registry | Registers built-in tools and attaches risk policy metadata |
| Sandbox tools | Handles controlled file operations and shell execution within runtime boundaries |
| Audit logger | Writes critical events to JSONL logs for later search and replay |
| Monitor | Displays model inputs, tool calls, tool results, and system actions in the terminal |

## Governance Boundaries

ClawGuard focuses on runtime governance for agentic tool use. It does not replace model-level safety; instead, it adds practical boundaries around execution:

- **Path boundary**: file operations must remain inside the controlled workspace.
- **Command boundary**: shell tools restrict dangerous commands and unexpected execution patterns.
- **Permission boundary**: tool execution records risk levels and permission-check events, leaving room for human approval extensions.
- **Audit boundary**: critical behavior is stored as structured events instead of only appearing in terminal output.

These boundaries make ClawGuard closer to a verifiable agent runtime than a prompt-only safety wrapper.

## Quick Start

### 1. Create the Conda environment

```powershell
cd E:\LLM\Projects\ClawGuard
conda env create -f environment.yml
conda activate clawguard
```

If the environment already exists:

```powershell
conda activate clawguard
pip install -e .
```

### 2. Configure the model

Copy the environment template:

```powershell
copy .env.example .env
```

Edit `.env` with your provider and API key:

```env
DEFAULT_PROVIDER=aliyun
DEFAULT_MODEL=glm-5
OPENAI_API_KEY=your-api-key
OPENAI_API_BASE=https://coding.dashscope.aliyuncs.com/v1
```

Or use the interactive configuration wizard:

```powershell
clawguard config
```

### Supported model configuration

ClawGuard manages model settings through `.env` and supports OpenAI-compatible APIs, Anthropic, and Ollama-style local runtimes.

| Variable | Description |
| --- | --- |
| `DEFAULT_PROVIDER` | Provider name, such as `openai`, `anthropic`, `aliyun`, `tencent`, `z.ai`, or `ollama` |
| `DEFAULT_MODEL` | Default model name |
| `OPENAI_API_KEY` | API key for OpenAI or OpenAI-compatible providers |
| `OPENAI_API_BASE` | Base URL for OpenAI-compatible APIs |
| `ANTHROPIC_API_KEY` | Anthropic API key |
| `OLLAMA_BASE_URL` | Local Ollama service URL |

### 3. Start the agent

```powershell
clawguard run
```

### 4. Open the audit monitor

```powershell
clawguard monitor
```

## Security Model

| Capability | Purpose |
| --- | --- |
| Risk levels | Classifies tool risk as `safe`, `low`, `medium`, `high`, or `critical` |
| Tool policies | Describes approval, dry-run, rate-limit, and autonomous-deny behavior |
| Permission audit | Emits a `permission_check` audit event before tool execution |
| Sandbox tools | Restricts file and shell actions to the controlled workspace |
| Safe calculator | Evaluates expressions through an AST whitelist |
| Behavior logs | Stores searchable and replayable JSONL behavior logs |

## Audit Event Example

```json
{
  "event_type": "permission_check",
  "tool": "execute_office_shell",
  "risk_level": "high",
  "requires_approval": true,
  "allowed": false
}
```

Field meanings:

| Field | Description |
| --- | --- |
| `event_type` | Audit event type |
| `tool` | Tool that triggered the event |
| `risk_level` | Risk level of the current tool call |
| `requires_approval` | Whether human approval is required |
| `allowed` | Whether the current policy allows execution to continue |

## License

MIT
