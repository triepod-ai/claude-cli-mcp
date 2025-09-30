# Claude Code Direct REST API

🧪 **Experimental REST API for Claude Code CLI** - Perfect for learning and experimentation with different models and think modes!

## 🎯 What This Does

Direct FastAPI wrapper around Claude Code CLI (bypasses MCP protocol for better performance). This lets you:

- **Experiment with different Claude models** (Sonnet, Haiku, Opus)
- **Try different think modes** (think, think-hard, ultrathink)
- **Use Claude Code programmatically** through HTTP requests
- **Get auto-generated API documentation**

## 🚀 Quick Start

1. **Prerequisites:**
   ```bash
   # Install Claude Code CLI
   npm install -g @anthropic-ai/claude-code

   # Set your API key
   export ANTHROPIC_API_KEY="your-key-here"
   ```

2. **Install and Start:**
   ```bash
   # Create virtual environment and install dependencies
   python3 -m venv venv
   source venv/bin/activate
   pip install fastapi uvicorn

   # Start the server
   ~/start-claude-api.sh
   # OR run directly:
   source venv/bin/activate && python3 claude_code_api.py
   ```

3. **Try It Out:**
   - 📖 **Interactive Docs:** http://localhost:9145/docs
   - 🧪 **Quick Test:** `curl -s http://localhost:9145/health`

## 🎮 Experimentation Features

### Available Models
- `claude-3-5-sonnet-20241022` - Latest, balanced (recommended)
- `claude-3-5-haiku-20241022` - Fast for simple tasks
- `claude-3-opus-20240229` - Most capable for complex reasoning

### Think Modes
- `think` - Multi-file analysis (~4K tokens)
- `think-hard` - Deep architectural analysis (~10K tokens)
- `ultrathink` - Maximum depth analysis (~32K tokens)

## 🔧 API Usage

**Base URL**: `http://localhost:9145` (all endpoints require POST method)

### Basic Query
```bash
curl -X POST http://localhost:9145/query \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What is 2+2?", "max_turns": 1}'
```

### With Model Selection
```bash
curl -X POST http://localhost:9145/query \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Design a REST API",
    "model": "claude-3-opus-20240229",
    "think_mode": "think-hard"
  }'
```

### With Custom System Prompt
```bash
curl -X POST http://localhost:9145/query \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "How do I center a div?",
    "system_prompt": "You are a senior frontend developer",
    "model": "claude-3-5-sonnet-20241022"
  }'
```

## 📋 Available Endpoints

- `POST /query` - Main query with all options
- `GET /models` - List available models
- `GET /think-modes` - Explain think modes
- `GET /health` - Health check
- `GET /` - API info
- `GET /docs` - Interactive API documentation
- `GET /openapi.json` - OpenAPI specification

## 🧪 Example Experiments

1. **Quick Test:**
   ```bash
   curl -s http://localhost:9145/health
   curl -s http://localhost:9145/models | jq '.'
   ```

2. **Compare Models:**
   ```bash
   # Haiku (fast, cheap)
   curl -X POST http://localhost:9145/query \
     -H "Content-Type: application/json" \
     -d '{"prompt": "What is 2+2?", "model": "claude-3-5-haiku-20241022", "max_turns": 1}'

   # Sonnet (balanced)
   curl -X POST http://localhost:9145/query \
     -H "Content-Type: application/json" \
     -d '{"prompt": "What is 2+2?", "model": "claude-3-5-sonnet-20241022", "max_turns": 1}'
   ```

3. **Think Mode Comparison:**
   ```bash
   # Try same complex prompt with different think modes
   curl -X POST http://localhost:9145/query \
     -H "Content-Type: application/json" \
     -d '{"prompt": "Design a distributed system", "think_mode": "ultrathink"}'
   ```

4. **Cost Analysis:**
   ```bash
   # Check response for cost_usd and duration_ms
   curl -X POST http://localhost:9145/query \
     -H "Content-Type: application/json" \
     -d '{"prompt": "Quick question"}' | jq '{cost: .cost_usd, time: .duration_ms}'
   ```

## 🛠️ Files

- `claude_code_api.py` - Direct FastAPI wrapper (NEW - replaces MCP approach)
- `~/start-claude-api.sh` - Startup script
- `venv/` - Python virtual environment
- `claude_code_mcp_server.py` - Legacy MCP server (deprecated due to subprocess issues)
- `mcpo-config.json` - Legacy MCPO configuration (deprecated)

## 🔍 Troubleshooting

**Server won't start:**
- Check `ANTHROPIC_API_KEY` is set
- Ensure Claude Code CLI works: `claude -p "test"`
- Verify virtual environment is activated

**API calls timing out:**
- The direct FastAPI approach fixes the MCP timeout issues
- Queries should complete in 3-10 seconds for simple prompts
- Check server logs for any errors

**Think modes not working:**
- Make sure you're using the exact strings: `think`, `think-hard`, `ultrathink`
- Check Claude Code CLI supports these flags in your version

## 📝 Architecture Notes

**Why Direct API Instead of MCP?**
- FastMCP has issues with long-running subprocess execution
- Even with async subprocess, queries hung indefinitely in MCP protocol
- Direct FastAPI approach bypasses MCP overhead and works reliably
- Simple prompts complete in 3-10 seconds vs. 30+ second timeouts with MCP

## 💡 Next Steps

- Try different model + think mode combinations
- Experiment with system prompts for different roles
- Build your own client scripts
- Compare response quality and costs across models

Perfect for learning how different Claude models behave with various prompting strategies!