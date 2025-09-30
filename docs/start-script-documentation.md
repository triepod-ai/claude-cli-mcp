# Claude Code CLI MCP Startup Script Documentation

## Overview

The `start-claude-cli-mcp.sh` script is a streamlined startup utility that exposes Claude Code CLI functionality through a REST API. It follows the standardized pattern used across the MCP ecosystem, delegating to a universal `start-mcp-api.sh` script while providing Claude Code-specific initialization and validation.

### System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│ start-claude-cli-mcp.sh                                         │
│ ├─ Environment validation                                       │
│ ├─ Claude Code CLI availability check                          │
│ ├─ MCP server file verification                                │
│ └─ Delegation to start-mcp-api.sh                              │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│ start-mcp-api.sh (Universal)                                    │
│ ├─ Port availability check                                     │
│ ├─ MCPO availability verification                              │
│ └─ uvx mcpo execution with configured parameters               │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│ MCPO (Model Context Protocol OpenAPI)                          │
│ ├─ MCP-to-REST API translation                                 │
│ ├─ OpenAPI documentation generation                            │
│ └─ CORS and HTTP handling                                      │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│ claude_code_mcp_server.py                                       │
│ ├─ query_claude tool (main functionality)                      │
│ ├─ list_models tool (model information)                        │
│ ├─ explain_think_modes tool (mode documentation)               │
│ └─ Claude Code CLI subprocess execution                        │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│ Claude Code CLI                                                 │
│ └─ Direct interaction with Anthropic's Claude models           │
└─────────────────────────────────────────────────────────────────┘
```

## Prerequisites

### Required Dependencies

1. **Claude Code CLI**
   ```bash
   npm install -g @anthropic-ai/claude-code
   ```

2. **Python Environment**
   ```bash
   pip install -r requirements.txt
   ```
   Required packages:
   - `mcp` (Model Context Protocol framework)
   - `fastmcp` (FastMCP server implementation)
   - `pydantic` (Data validation)

3. **MCPO (MCP-to-OpenAPI)**
   - Available via `uvx` (automatically handled)
   - No manual installation required

4. **System Tools**
   - `bash` shell
   - `netstat` (for port checking)
   - Standard UNIX utilities

### Optional Configuration

- **ANTHROPIC_API_KEY**: Environment variable for API authentication
  - Not strictly required as Claude Code may use its own authentication
  - Recommended for consistent behavior

## Usage Instructions

### Basic Startup

```bash
# Navigate to the script location
cd /home/bryan

# Execute the startup script
./start-claude-cli-mcp.sh
```

### Advanced Usage

#### Custom Port Configuration

```bash
# Use a different port (default is 9145)
MCP_PORT=9150 ./start-claude-cli-mcp.sh
```

#### With Environment Setup

```bash
# Ensure API key is set
export ANTHROPIC_API_KEY="your-api-key-here"
./start-claude-cli-mcp.sh
```

#### Background Execution

```bash
# Run in background with logging
nohup ./start-claude-cli-mcp.sh > claude-mcp.log 2>&1 &

# Check status
tail -f claude-mcp.log
```

## Configuration Options

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `MCP_PORT` | 9145 | Port for the REST API server |
| `MCP_HOST` | 0.0.0.0 | Host address to bind to |
| `ANTHROPIC_API_KEY` | - | API key for Claude access (optional) |

### Script Constants

The script uses these hardcoded paths and values:

- **Working Directory**: `/home/bryan/mcp-servers/claude-cli-mcp`
- **MCP Server File**: `claude_code_mcp_server.py`
- **Universal Script**: `~/start-mcp-api.sh`

### MCPO Configuration

The script automatically configures MCPO with:

```bash
uvx mcpo \
  --port 9145 \
  --host 0.0.0.0 \
  --cors-allow-origins "*" \
  --name "Claude Code CLI API" \
  --description "OpenAPI endpoints for Claude Code CLI MCP server" \
  --version "1.0.0" \
  -- python3 claude_code_mcp_server.py
```

## API Endpoints

Once started, the following REST API endpoints are available:

### Base URL
- **Local Access**: `http://localhost:9145`
- **Network Access**: `http://{host-ip}:9145`

### Available Endpoints

#### 1. Main Query Endpoint
```http
POST /tools/call
Content-Type: application/json

{
  "name": "query_claude",
  "arguments": {
    "prompt": "Your question here",
    "model": "claude-3-5-sonnet-20241022",
    "think_mode": "think",
    "max_turns": 3,
    "system_prompt": "",
    "allowed_tools": "",
    "verbose": false
  }
}
```

#### 2. Model Information
```http
POST /tools/call
Content-Type: application/json

{
  "name": "list_models",
  "arguments": {}
}
```

#### 3. Think Mode Documentation
```http
POST /tools/call
Content-Type: application/json

{
  "name": "explain_think_modes",
  "arguments": {}
}
```

#### 4. Interactive Documentation
```http
GET /docs
```

### Response Format

Successful responses include:

```json
{
  "success": true,
  "result": "Claude's response here",
  "cost_usd": 0.001234,
  "duration_ms": 1500,
  "num_turns": 1,
  "session_id": "session-uuid",
  "model_used": "claude-3-5-sonnet-20241022",
  "think_mode": "think"
}
```

## Available Models

- **claude-3-5-sonnet-20241022**: Latest Sonnet (recommended)
- **claude-3-5-haiku-20241022**: Fast Haiku (simple tasks)
- **claude-3-opus-20240229**: Most capable Opus (complex reasoning)
- **claude-3-sonnet-20240229**: Original Sonnet
- **claude-3-haiku-20240307**: Original Haiku

## Think Modes

- **none**: Standard execution (default)
- **think**: Multi-file analysis (~4K tokens)
- **think-hard**: Deep architectural analysis (~10K tokens)
- **ultrathink**: Critical system redesign analysis (~32K tokens)

## Troubleshooting

### Common Issues

#### 1. Script Fails to Start

**Symptoms**: Script exits with error messages

**Solutions**:
```bash
# Check Claude Code CLI installation
claude --version

# Verify MCP server file exists
ls -la /home/bryan/mcp-servers/claude-cli-mcp/claude_code_mcp_server.py

# Test universal script
~/start-mcp-api.sh --help
```

#### 2. Port Already in Use

**Symptoms**: "Port 9145 is already in use"

**Solutions**:
```bash
# Check what's using the port
netstat -tulpn | grep :9145

# Kill existing process
pkill -f 'mcpo.*port 9145'

# Or use different port
MCP_PORT=9146 ./start-claude-cli-mcp.sh
```

#### 3. Claude Code CLI Not Found

**Symptoms**: "Claude Code CLI not found"

**Solutions**:
```bash
# Install globally
npm install -g @anthropic-ai/claude-code

# Verify installation
which claude
claude --help
```

#### 4. Authentication Issues

**Symptoms**: API calls return authentication errors

**Solutions**:
```bash
# Set API key
export ANTHROPIC_API_KEY="your-key-here"

# Test Claude Code CLI directly
claude -p "test prompt"

# Check Claude Code's authentication
claude auth status
```

#### 5. Python Dependencies Missing

**Symptoms**: Import errors when starting

**Solutions**:
```bash
cd /home/bryan/mcp-servers/claude-cli-mcp
pip install -r requirements.txt

# Or install specific packages
pip install mcp fastmcp pydantic
```

### Diagnostic Commands

```bash
# Test full pipeline
curl -X POST http://localhost:9145/tools/call \
  -H "Content-Type: application/json" \
  -d '{"name": "list_models", "arguments": {}}'

# Check server logs
tail -f claude-mcp.log

# Verify MCP server directly
python3 claude_code_mcp_server.py

# Test Claude Code CLI
claude -p "Hello, world!" --output-format json
```

## Integration with Broader System

### MCP Ecosystem

This script is part of a broader MCP server ecosystem:

- **Port 9134**: Qdrant MCP (vector database)
- **Port 9135**: Desktop Commander MCP (Windows filesystem)
- **Port 9145**: Claude Code CLI MCP (this service)
- **Port 9xxx**: Other specialized MCP services

### Universal Patterns

All MCP startup scripts follow the same pattern:

1. **Service-specific validation** (dependencies, files, configuration)
2. **Working directory setup** (cd to service directory)
3. **Delegation to universal script** with service command and name

### MCPO Integration

MCPO (Model Context Protocol OpenAPI) provides:

- **Automatic OpenAPI documentation** generation
- **REST API translation** from MCP protocol
- **CORS support** for web applications
- **Interactive documentation** at `/docs` endpoint

## Security Considerations

### Network Access

- Server binds to `0.0.0.0:9145` by default
- **CORS enabled** for all origins (`*`)
- **No built-in authentication** - relies on Claude Code CLI auth

### API Key Handling

- API keys passed through environment variables
- **Not logged** in script output
- Handled by Claude Code CLI internally

### Process Security

- Subprocess execution with 300-second timeout
- **Limited to Claude Code CLI commands**
- No shell injection vulnerabilities in current implementation

## Performance Characteristics

### Resource Usage

- **Memory**: ~50-100MB for MCP server and MCPO
- **CPU**: Minimal when idle, scales with request complexity
- **Network**: HTTP keepalive, JSON responses

### Response Times

- **Simple queries**: 1-3 seconds
- **Think mode queries**: 5-30 seconds depending on complexity
- **Model loading**: Handled by Claude Code CLI (first request may be slower)

### Scalability

- **Single-threaded** MCP server (suitable for development/experimentation)
- **Request queuing** handled by MCPO
- **No built-in rate limiting** - relies on Anthropic API limits

## Development and Maintenance

### Log Files

The script generates logs when run in background:

```bash
# Start with logging
nohup ./start-claude-cli-mcp.sh > claude-mcp.log 2>&1 &

# Monitor logs
tail -f claude-mcp.log

# Rotate logs (manual)
mv claude-mcp.log claude-mcp.log.$(date +%Y%m%d)
```

### Updates and Maintenance

#### Updating Claude Code CLI

```bash
npm update -g @anthropic-ai/claude-code
# Restart the service
pkill -f 'claude_code_mcp_server'
./start-claude-cli-mcp.sh
```

#### Updating Python Dependencies

```bash
cd /home/bryan/mcp-servers/claude-cli-mcp
pip install -r requirements.txt --upgrade
# Restart service
```

#### Updating MCP Server

The MCP server (`claude_code_mcp_server.py`) can be modified while running:

1. **Stop** the current service
2. **Edit** the server file
3. **Restart** using the startup script

### Integration Testing

```bash
# Test script functionality
./test-examples.sh

# Manual API testing
curl -X POST http://localhost:9145/tools/call \
  -H "Content-Type: application/json" \
  -d '{
    "name": "query_claude",
    "arguments": {
      "prompt": "What is 2+2?",
      "model": "claude-3-5-haiku-20241022"
    }
  }'
```

## Future Enhancements

### Planned Improvements

1. **Authentication middleware** for secure access
2. **Rate limiting** configuration options
3. **Health check endpoints** for monitoring
4. **Metrics collection** and export
5. **Docker containerization** for easier deployment

### Extension Points

The current architecture allows for:

- **Custom system prompts** per request
- **Tool filtering** via allowed_tools parameter
- **Response format customization** through Claude Code CLI options
- **Multi-model comparison** through parallel requests

---

*This documentation covers the complete startup script functionality within the broader Claude Code CLI MCP + MCPO API system. For implementation details, refer to the source code and related documentation files in the project directory.*