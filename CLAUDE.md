# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This project creates a REST API wrapper around Claude Code CLI using the MCP (Model Context Protocol) + MCPO architecture. It allows programmatic access to Claude Code with model selection, think modes, and experimentation capabilities.

**Key Architecture Components:**
- **MCP Server** (`claude_code_mcp_server.py`): FastMCP-based wrapper that executes `claude` CLI commands
- **MCPO Proxy**: Transforms MCP tools into REST API endpoints with auto-generated OpenAPI docs
- **Configuration** (`mcpo-config.json`): Connects MCPO to the MCP server process

## Development Commands

### Server Management
```bash
# Start the complete system (recommended)
./start.sh                    # Auto-handles dependencies, starts on port 9145
~/start-claude-cli-mcp.sh     # Alternative startup script

# Manual startup for debugging
python3 claude_code_mcp_server.py                # Test MCP server directly
mcpo --config mcpo-config.json --port 9145       # Start MCPO proxy
```

### Testing and Validation
```bash
# Run all example API calls
./test-examples.sh

# Test individual endpoints
curl -X POST http://localhost:9145/claude-code/query_claude \
  -H "Content-Type: application/json" \
  -d '{"prompt": "test", "model": "claude-3-5-sonnet-20241022"}'

curl -s http://localhost:9145/claude-code/list_models | jq '.'
```

### Dependency Management
```bash
# Install Python dependencies
pip install -r requirements.txt

# Verify Claude Code CLI availability
claude -p "test" --output-format json
```

## Architecture Details

### Request Flow
1. HTTP POST → MCPO Proxy (port 9145)
2. MCPO → MCP Server (stdio communication)
3. MCP Server → `claude` CLI subprocess
4. Claude Code CLI → Anthropic API
5. Response flows back through the chain with JSON formatting

### MCP Server Design
The `ClaudeCodeMCP` class uses FastMCP framework and implements three tools:
- `query_claude`: Main interface with full parameter support (model, think_mode, system_prompt, etc.)
- `list_models`: Returns available Claude models
- `explain_think_modes`: Documents think mode capabilities

**Critical Implementation Detail**: The server MUST run with `transport="stdio"` for MCPO compatibility. This configures FastMCP to use stdin/stdout for JSON-RPC communication with MCPO. Without this, you'll get `anyio.ClosedResourceError` when calling tools via the REST API.

### Key Parameters
- **Models**: `claude-3-5-sonnet-20241022` (default), `claude-3-5-haiku-20241022`, `claude-3-opus-20240229`
- **Think Modes**: `none`, `think`, `think-hard`, `ultrathink` (maps to CLI flags)
- **Output**: Always JSON format with cost/timing metadata

### Configuration
- **Port**: 9145 (updated from original 9140)
- **Environment**: `ANTHROPIC_API_KEY` passed through to MCP server
- **MCPO Config**: Single server definition pointing to the Python MCP server

## Testing Strategy

The `test-examples.sh` script provides 8 test scenarios covering:
1. Model listing and think mode explanation
2. Basic queries with default settings
3. Model-specific queries
4. Think mode variations
5. Custom system prompts
6. Full response metadata extraction

**Expected Behavior:**
- All endpoints require POST method (no GET support)
- Query execution can take 10-30+ seconds (normal for Claude Code CLI)
- Responses include `cost_usd`, `duration_ms`, and `model_used` metadata
- OpenAPI documentation auto-generated at `/claude-code/docs`

## Architecture Notes

**MCPO Integration**: This project demonstrates the MCPO pattern for zero-code transformation of MCP servers to REST APIs. The configuration in `mcpo-config.json` is minimal but sufficient for full API generation.

**Error Handling**: The MCP server includes timeout handling, JSON parsing validation, and proper subprocess management for the Claude CLI calls.

**Development Focus**: Designed for experimentation and learning rather than production use. Ideal for comparing model behaviors, testing think modes, and understanding Claude Code CLI capabilities through a programmatic interface.