# LLM Integration Guide - Claude Code MCP API

**Status**: ✅ Fully functional and tested (2025-09-30)

## Overview

This API allows LLMs to programmatically interact with Claude Code CLI through standard HTTP/REST calls. All tools are exposed via POST endpoints with JSON request/response format.

---

## Quick Start for LLMs

**Base URL**: `http://localhost:9145`

**All endpoints require**:
- Method: `POST`
- Header: `Content-Type: application/json`

**Available Tools**:
1. `list_models` - Get available Claude models
2. `explain_think_modes` - Get think mode documentation
3. `query_claude` - Execute Claude Code queries

---

## Tool 1: list_models

**Purpose**: Retrieve available Claude models for experimentation

**Endpoint**: `POST /list_models`

**Request**:
```json
{}
```

**Response**:
```json
{
  "available_models": {
    "claude-3-5-sonnet-20241022": "Latest Sonnet (recommended for most tasks)",
    "claude-3-5-haiku-20241022": "Fast Haiku (good for simple tasks)",
    "claude-3-opus-20240229": "Most capable Opus (best for complex reasoning)",
    "claude-3-sonnet-20240229": "Original Sonnet",
    "claude-3-haiku-20240307": "Original Haiku"
  },
  "usage": "Use the model name as the 'model' parameter in query_claude",
  "note": "Leave model empty to use default model from your Claude Code config"
}
```

**Response Time**: < 1 second

**Example cURL**:
```bash
curl -X POST http://localhost:9145/list_models \
  -H "Content-Type: application/json" \
  -d '{}'
```

---

## Tool 2: explain_think_modes

**Purpose**: Get documentation on available think modes

**Endpoint**: `POST /explain_think_modes`

**Request**:
```json
{}
```

**Response**:
```json
{
  "think_modes": {
    "none": "Standard Claude Code execution (default)",
    "think": "Multi-file analysis (~4K tokens) - enables Sequential MCP for structured problem-solving",
    "think-hard": "Deep architectural analysis (~10K tokens) - system-wide analysis with cross-module dependencies",
    "ultrathink": "Critical system redesign analysis (~32K tokens) - maximum depth analysis for complex problems"
  },
  "usage": "Use the think mode name as the 'think_mode' parameter in query_claude",
  "auto_activation": {
    "think": "Auto-activates with: import chains >5 files, cross-module calls >10 references",
    "think-hard": "Auto-activates with: system refactoring, bottlenecks >3 modules, security vulnerabilities",
    "ultrathink": "Auto-activates with: legacy modernization, critical vulnerabilities, performance degradation >50%"
  }
}
```

**Response Time**: < 1 second

**Example cURL**:
```bash
curl -X POST http://localhost:9145/explain_think_modes \
  -H "Content-Type: application/json" \
  -d '{}'
```

---

## Tool 3: query_claude

**Purpose**: Execute Claude Code queries with model and think mode control

**Endpoint**: `POST /query_claude`

### Request Schema

```json
{
  "prompt": "string (required)",
  "model": "string (optional)",
  "think_mode": "string (optional, default: 'none')",
  "max_turns": "integer (optional, default: 3)",
  "system_prompt": "string (optional)",
  "allowed_tools": "string (optional)",
  "verbose": "boolean (optional, default: false)"
}
```

### Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `prompt` | string | ✅ Yes | - | The query to send to Claude Code |
| `model` | string | No | "" | Model to use (see list_models) |
| `think_mode` | string | No | "none" | Think mode: none, think, think-hard, ultrathink |
| `max_turns` | integer | No | 3 | Maximum agentic turns (1-10) |
| `system_prompt` | string | No | "" | Custom system prompt |
| `allowed_tools` | string | No | "" | Comma-separated allowed tools |
| `verbose` | boolean | No | false | Enable verbose output |

### Response Schema

```json
{
  "success": true,
  "result": "Claude's response text...",
  "cost_usd": 0.001234,
  "duration_ms": 1523,
  "num_turns": 1,
  "session_id": "abc123",
  "model_used": "claude-3-5-sonnet-20241022",
  "think_mode": "none"
}
```

### Response Fields

| Field | Type | Description |
|-------|------|-------------|
| `success` | boolean | Whether the request succeeded |
| `result` | string | Claude's response text |
| `cost_usd` | number | Total cost in USD |
| `duration_ms` | number | Execution time in milliseconds |
| `num_turns` | integer | Number of agentic turns used |
| `session_id` | string | Unique session identifier |
| `model_used` | string | Model that was used |
| `think_mode` | string | Think mode that was applied |

### Response Time

- Simple queries: 5-30 seconds
- Think mode queries: 20-60 seconds
- Ultrathink queries: 60-300 seconds
- **Timeout**: 300 seconds (5 minutes)

### Example Requests

#### Minimal Query
```json
{
  "prompt": "What is 2+2?"
}
```

#### With Model Selection
```json
{
  "prompt": "Explain quantum computing",
  "model": "claude-3-5-sonnet-20241022"
}
```

#### With Think Mode
```json
{
  "prompt": "Design a REST API for a todo app",
  "think_mode": "think",
  "model": "claude-3-5-sonnet-20241022"
}
```

#### With System Prompt
```json
{
  "prompt": "How do I center a div?",
  "system_prompt": "You are a senior frontend developer",
  "model": "claude-3-5-haiku-20241022"
}
```

#### Full Parameters
```json
{
  "prompt": "Analyze this codebase structure",
  "model": "claude-3-opus-20240229",
  "think_mode": "think-hard",
  "max_turns": 5,
  "system_prompt": "You are a code reviewer",
  "verbose": false
}
```

### Example cURL
```bash
curl -X POST http://localhost:9145/query_claude \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "What is machine learning?",
    "model": "claude-3-5-sonnet-20241022",
    "think_mode": "none"
  }'
```

---

## Error Handling

### Validation Errors (422)

**Missing Required Field**:
```json
{
  "detail": [
    {
      "type": "missing",
      "loc": ["body", "prompt"],
      "msg": "Field required"
    }
  ]
}
```

### Execution Errors (500)

**Claude Code CLI Error**:
```json
{
  "success": false,
  "error": "Claude Code Error (exit 1): API key invalid"
}
```

**Timeout Error**:
```json
{
  "success": false,
  "error": "Error: Request timed out after 300 seconds"
}
```

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `ANTHROPIC_API_KEY not set` | Missing API key | Set environment variable |
| `Invalid model name` | Wrong model identifier | Check `list_models` |
| `Timeout after 300s` | Query too complex | Use simpler prompt or lower max_turns |
| `Connection refused` | Server not running | Start with `~/start-claude-cli-mcp.sh` |

---

## Testing

### Quick Test
```bash
./test_api_quick.sh
```

**Tests**:
- ✅ Server health
- ✅ OpenAPI spec validity
- ✅ list_models endpoint
- ✅ explain_think_modes endpoint
- ✅ query_claude validation

### Full Test Suite
```bash
./test_api.sh
```

**Additional tests**:
- Model selection
- Think modes
- System prompts
- Error handling
- Response structure

---

## LLM Tool Call Format

When calling from an LLM framework, use this format:

### OpenAI Function Calling
```json
{
  "name": "query_claude",
  "description": "Execute Claude Code queries with model selection",
  "parameters": {
    "type": "object",
    "properties": {
      "prompt": {
        "type": "string",
        "description": "Query to send to Claude Code"
      },
      "model": {
        "type": "string",
        "enum": [
          "claude-3-5-sonnet-20241022",
          "claude-3-5-haiku-20241022",
          "claude-3-opus-20240229"
        ],
        "description": "Claude model to use"
      },
      "think_mode": {
        "type": "string",
        "enum": ["none", "think", "think-hard", "ultrathink"],
        "description": "Analysis depth mode"
      }
    },
    "required": ["prompt"]
  }
}
```

### Anthropic MCP Tool
```json
{
  "name": "query_claude",
  "description": "Execute Claude Code queries with model selection and think modes",
  "input_schema": {
    "type": "object",
    "properties": {
      "prompt": {
        "type": "string",
        "description": "Query to send to Claude Code"
      },
      "model": {
        "type": "string",
        "description": "Model to use (e.g., claude-3-5-sonnet-20241022)"
      },
      "think_mode": {
        "type": "string",
        "enum": ["none", "think", "think-hard", "ultrathink"],
        "description": "Think mode: none, think, think-hard, ultrathink"
      }
    },
    "required": ["prompt"]
  }
}
```

### LangChain Tool
```python
from langchain.tools import Tool

claude_code_tool = Tool(
    name="query_claude",
    description="Execute Claude Code queries with model selection",
    func=lambda prompt, model="", think_mode="none": requests.post(
        "http://localhost:9145/query_claude",
        json={"prompt": prompt, "model": model, "think_mode": think_mode}
    ).json()["result"]
)
```

---

## Performance Considerations

### Response Times
- **list_models**: < 1s (no API call)
- **explain_think_modes**: < 1s (no API call)
- **query_claude**: 5-300s (depends on complexity)

### Cost Optimization
- Use `claude-3-5-haiku-20241022` for simple tasks (lowest cost)
- Use `claude-3-5-sonnet-20241022` for balanced performance
- Use `claude-3-opus-20240229` only for complex reasoning

### Think Mode Usage
- `none`: Standard execution (fastest, cheapest)
- `think`: Multi-file analysis (+4K tokens)
- `think-hard`: System-wide analysis (+10K tokens)
- `ultrathink`: Maximum depth (+32K tokens)

### Concurrency
- API supports concurrent requests
- Each request spawns independent Claude Code CLI process
- No shared state between requests

---

## Troubleshooting

### Server Won't Start
```bash
# Check if port is in use
lsof -i :9145

# Kill existing process
pkill -f "mcpo.*9145"

# Restart
~/start-claude-cli-mcp.sh
```

### API Key Issues
```bash
# Check if key is set
env | grep ANTHROPIC_API_KEY

# Set temporarily
export ANTHROPIC_API_KEY="your-key"

# Or set permanently in ~/.bashrc
echo 'export ANTHROPIC_API_KEY="your-key"' >> ~/.bashrc
```

### Verify Server Health
```bash
# Check server
curl http://localhost:9145/docs

# Check OpenAPI
curl http://localhost:9145/openapi.json | jq .

# Test simple endpoint
curl -X POST http://localhost:9145/list_models \
  -H "Content-Type: application/json" -d '{}'
```

---

## Documentation

- **Interactive Docs**: http://localhost:9145/docs
- **OpenAPI Spec**: http://localhost:9145/openapi.json
- **Testing Plan**: [TESTING_PLAN.md](TESTING_PLAN.md)
- **Project Status**: [PROJECT_STATUS.md](PROJECT_STATUS.md)
- **Development Guide**: [CLAUDE.md](CLAUDE.md)

---

## Summary for LLMs

**To use this API**:

1. ✅ Ensure server is running on port 9145
2. ✅ All endpoints require POST method
3. ✅ All requests/responses use JSON format
4. ✅ Required header: `Content-Type: application/json`
5. ✅ Only `prompt` parameter is required for queries
6. ✅ Response always includes `result` field with Claude's answer
7. ✅ Metadata includes cost, duration, model used
8. ✅ Timeout is 300 seconds (5 minutes)

**Endpoint paths** (no prefix needed):
- `/list_models`
- `/explain_think_modes`
- `/query_claude`

**Minimal working example**:
```bash
curl -X POST http://localhost:9145/query_claude \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Hello!"}'
```