# Claude Code MCP + MCPO API - Implementation Plan

## 🎯 Project Overview
Create a REST API for Claude Code CLI using:
1. **MCP Server Wrapper** - Python FastMCP wrapper around Claude Code CLI
2. **MCPO Proxy** - Convert MCP tools to REST endpoints with auto-generated docs
3. **Local Development Focus** - Simple, practical implementation for local use

## 📋 Implementation Tasks

### Phase 1: Core MCP Server (Priority: HIGH)
- [ ] **Setup project structure**
  - [ ] Create `claude_code_mcp_server.py`
  - [ ] Add `requirements.txt` with `fastmcp` dependency
  - [ ] Create `mcpo-config.json` configuration file
  - [ ] Add basic `README.md` with setup instructions

- [ ] **Implement basic MCP tools**
  - [ ] `query_claude` - Basic Claude Code query with options
    - Parameters: prompt, output_format, max_turns, system_prompt, allowed_tools
    - Handle JSON parsing and error responses
    - Add proper timeout handling (300s default)
  - [ ] `continue_session` - Session continuation/resume
    - Parameters: prompt, session_id (default "recent")
    - Support both --continue and --resume modes
  - [ ] Test MCP server standalone (before MCPO integration)

- [ ] **Error handling and validation**
  - [ ] Subprocess timeout handling
  - [ ] JSON parsing error recovery
  - [ ] Claude Code CLI error message forwarding
  - [ ] Input parameter validation via Pydantic

### Phase 2: MCPO Integration (Priority: HIGH)
- [ ] **MCPO setup and configuration**
  - [ ] Install MCPO: `pip install mcpo`
  - [ ] Create MCPO configuration pointing to MCP server
  - [ ] Test MCPO proxy startup and MCP server connection
  - [ ] Verify auto-generated OpenAPI docs at `/docs`

- [ ] **REST API testing**
  - [ ] Test `POST /claude-code/query_claude` endpoint
  - [ ] Test `POST /claude-code/continue_session` endpoint
  - [ ] Verify JSON request/response format
  - [ ] Test error handling via REST API
  - [ ] Document all available endpoints

- [ ] **Interactive documentation**
  - [ ] Verify Swagger/OpenAPI docs work at `/claude-code/docs`
  - [ ] Test parameter validation through web interface
  - [ ] Add usage examples in API documentation

### Phase 3: Enhanced Features (Priority: MEDIUM)
- [ ] **Additional MCP tools**
  - [ ] `list_sessions` - Get available session IDs
  - [ ] `get_session_info` - Session metadata and history
  - [ ] `execute_with_mcp` - Claude Code with custom MCP config
  - [ ] `run_with_subagent` - Invoke specific Claude Code subagents

- [ ] **Advanced CLI options support**
  - [ ] `--permission-mode` parameter support
  - [ ] `--mcp-config` file support for custom MCP servers
  - [ ] `--verbose` mode with detailed logging
  - [ ] `--append-system-prompt` in addition to `--system-prompt`

- [ ] **Session management improvements**
  - [ ] Session persistence tracking
  - [ ] Session cleanup utilities
  - [ ] Session metadata storage (created, last_used, etc.)

### Phase 4: Local Development Experience (Priority: MEDIUM)
- [ ] **Development tooling**
  - [ ] Create `start.sh` script for easy startup
  - [ ] Add `test-api.sh` with curl examples
  - [ ] Create `docker-compose.yml` for containerized setup (optional)
  - [ ] Add environment variable configuration

- [ ] **Documentation and examples**
  - [ ] Complete README with quick start guide
  - [ ] Add example scripts for common workflows
  - [ ] Document all available parameters and options
  - [ ] Create troubleshooting guide

- [ ] **Integration examples**
  - [ ] Git hook examples (pre-commit code review)
  - [ ] Simple web interface example (optional)
  - [ ] CLI client examples in different languages
  - [ ] Automation script templates

### Phase 5: Production Readiness (Priority: LOW)
- [ ] **Security and reliability**
  - [ ] Basic API key authentication (optional)
  - [ ] Input sanitization for dangerous commands
  - [ ] Rate limiting considerations
  - [ ] Request logging and monitoring

- [ ] **Deployment options**
  - [ ] Docker container setup
  - [ ] Systemd service configuration
  - [ ] Basic nginx reverse proxy example
  - [ ] Environment-based configuration

- [ ] **Monitoring and maintenance**
  - [ ] Health check endpoint
  - [ ] Basic metrics collection
  - [ ] Log rotation and management
  - [ ] Backup/restore procedures for sessions

## 🏗️ Project Structure
```
claude-cli-mcp/
├── claude_code_mcp_server.py      # Main MCP server implementation
├── mcpo-config.json               # MCPO configuration
├── requirements.txt               # Python dependencies
├── README.md                      # Setup and usage guide
├── todo.md                        # This file
├── scripts/
│   ├── start.sh                   # Easy startup script
│   ├── test-api.sh               # API testing examples
│   └── install.sh                # Dependency installation
├── examples/
│   ├── git-hooks/                # Git integration examples
│   ├── automation/               # Automation script templates
│   └── clients/                  # Client examples (curl, python, js)
└── docs/
    ├── api-reference.md          # Detailed API documentation
    └── troubleshooting.md        # Common issues and solutions
```

## 🎯 Success Criteria

### Minimum Viable Product (MVP)
- [x] ~~Research Claude Code CLI capabilities~~ ✅
- [x] ~~Design MCPO architecture~~ ✅
- [x] ~~Create implementation plan~~ ✅
- [ ] Working MCP server with `query_claude` tool
- [ ] MCPO proxy serving REST API on port 9140
- [ ] Auto-generated OpenAPI docs accessible
- [ ] Basic error handling and validation
- [ ] Simple README with setup instructions

### Full Featured Version
- [ ] All Claude Code CLI options supported
- [ ] Session management working
- [ ] Comprehensive API documentation
- [ ] Example integrations and use cases
- [ ] Production deployment options
- [ ] Monitoring and maintenance tools

## 🚀 Immediate Next Steps

### Option A: Start with MCP Server (Recommended)
1. **Create the basic MCP server** (`claude_code_mcp_server.py`)
2. **Test it standalone** before adding MCPO
3. **Add MCPO integration** once MCP server works
4. **Iterate and expand features**

### Option B: Prototype First Approach
1. **Create minimal working prototype** (just `query_claude` tool)
2. **Test end-to-end with MCPO** to prove concept
3. **Expand features incrementally**
4. **Add polish and documentation**

### Option C: Documentation Driven Development
1. **Write comprehensive README first** with examples
2. **Create API documentation** defining desired endpoints
3. **Implement to match documentation**
4. **Test against documented examples**

## ⚠️ Potential Challenges

### Technical Risks
- **Claude Code CLI changes** - API might change between versions
- **Session persistence** - Complex session state management
- **Error handling complexity** - Many failure modes to handle gracefully
- **Performance** - Subprocess overhead for each request

### Development Risks
- **Scope creep** - Easy to over-engineer for local development
- **Authentication complexity** - Adding auth might complicate simple use cases
- **Documentation maintenance** - Keeping docs in sync with implementation
- **Testing complexity** - End-to-end testing requires actual Claude Code setup

### Mitigation Strategies
- **Start simple** - MVP first, features second
- **Test incrementally** - Verify each component works before integration
- **Document assumptions** - Note Claude Code version dependencies
- **Keep it local-focused** - Don't optimize for problems you don't have yet