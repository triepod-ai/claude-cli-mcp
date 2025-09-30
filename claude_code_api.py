#!/usr/bin/env python3
"""
Claude Code REST API - Direct wrapper without MCP overhead
Simple FastAPI server that wraps Claude Code CLI
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional
import subprocess
import json
import asyncio
import tempfile

app = FastAPI(
    title="Claude Code CLI API",
    description="Direct REST API wrapper for Claude Code CLI with model selection and think modes",
    version="1.0.0"
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QueryRequest(BaseModel):
    prompt: str = Field(
        ...,
        description="Natural language question or task for Claude Code CLI to execute. Can be any query, coding task, analysis request, or multi-step operation. Claude will use available tools (Read, Write, Edit, Bash, etc.) to complete the task autonomously."
    )
    model: Optional[str] = Field(
        "",
        description="Claude model identifier. Options: 'claude-3-5-sonnet-20241022' (balanced, recommended for most tasks), 'claude-3-5-haiku-20241022' (fastest, lowest cost, good for simple queries), 'claude-3-opus-20240229' (most capable, best for complex reasoning and analysis). Leave empty to use default model from Claude Code configuration."
    )
    think_mode: Optional[str] = Field(
        "none",
        description="DEPRECATED: Think modes are not supported in current Claude CLI. Parameter kept for API compatibility but has no effect. Use 'none' (default)."
    )
    max_turns: Optional[int] = Field(
        3,
        description="DEPRECATED: Max turns configuration is not supported in current Claude CLI. Parameter kept for API compatibility but has no effect. Claude CLI manages conversation turns internally based on task complexity."
    )
    system_prompt: Optional[str] = Field(
        "",
        description="Custom system prompt to append to Claude's default instructions. Use to modify Claude's behavior, add role context (e.g., 'You are a senior Python developer'), or provide task-specific constraints. Applied via --append-system-prompt flag."
    )
    allowed_tools: Optional[str] = Field(
        "",
        description="Comma-separated list of Claude Code tool names to restrict usage. Examples: 'Read,Write,Bash', 'Edit,Grep,Glob'. Leave empty to allow all tools. Useful for restricting Claude's capabilities for security or testing. Passed via --allowedTools flag."
    )
    verbose: Optional[bool] = Field(
        False,
        description="Enable verbose debugging output from Claude Code CLI. When true, includes detailed execution information in stderr. Default false for cleaner responses."
    )

class QueryResponse(BaseModel):
    success: bool = Field(description="True if query executed successfully, false otherwise")
    result: str = Field(description="Claude's response text. May be empty if Claude used tools (Write, Edit, Bash) without generating text output. Check session logs for tool usage details.")
    cost_usd: float = Field(description="Total API cost in USD for this query execution, including all turns and tool calls")
    duration_ms: int = Field(description="Total execution time in milliseconds from request to completion")
    num_turns: int = Field(description="Number of agentic turns Claude took to complete the task. Higher values indicate more complex multi-step operations.")
    session_id: str = Field(description="Unique session identifier (UUID format) for this query execution. Use for tracking and debugging.")
    model_used: str = Field(description="Actual Claude model used for execution. Returns 'default' if no model was specified in request.")
    think_mode: str = Field(description="Think mode that was requested. Always 'none' in current implementation since think modes are not supported.")

@app.get("/")
async def root():
    return {
        "service": "Claude Code CLI API",
        "version": "1.0.0",
        "endpoints": {
            "POST /query": "Execute Claude Code query",
            "GET /models": "List available models",
            "GET /think-modes": "List think modes",
            "GET /health": "Health check"
        }
    }

@app.get("/health")
async def health():
    return {"status": "healthy", "service": "claude-code-api"}

@app.get("/models")
async def list_models():
    """List all available Claude models with detailed selection guidance for LLMs.

    Returns comprehensive model information to help LLMs make optimal model selection
    decisions based on task complexity, cost constraints, and performance requirements.

    MODEL SELECTION CRITERIA:
    - Task Complexity: Simple queries -> Haiku, Balanced -> Sonnet, Complex reasoning -> Opus
    - Cost Optimization: Haiku (lowest cost), Sonnet (moderate), Opus (highest cost)
    - Speed Requirements: Haiku (fastest), Sonnet (moderate), Opus (slowest)
    - Quality Needs: Opus (highest quality), Sonnet (high quality), Haiku (good quality)

    RECOMMENDED USAGE:
    - Use Haiku (claude-3-5-haiku-20241022) for: Simple questions, basic code generation,
      straightforward file operations, quick lookups
    - Use Sonnet (claude-3-5-sonnet-20241022) for: Most tasks, balanced cost/performance,
      moderate complexity code, analysis tasks
    - Use Opus (claude-3-opus-20240229) for: Complex reasoning, architectural decisions,
      difficult debugging, multi-system analysis
    """
    models = {
        "claude-3-5-sonnet-20241022": {
            "description": "Latest Sonnet model - balanced performance and cost",
            "recommended_for": ["most tasks", "default choice", "moderate complexity"],
            "relative_cost": "moderate",
            "relative_speed": "moderate",
            "capabilities": ["code generation", "analysis", "multi-file operations", "reasoning"]
        },
        "claude-3-5-haiku-20241022": {
            "description": "Fast Haiku model - optimized for speed and cost",
            "recommended_for": ["simple queries", "basic tasks", "high-volume operations"],
            "relative_cost": "lowest",
            "relative_speed": "fastest",
            "capabilities": ["simple questions", "basic code generation", "quick lookups"]
        },
        "claude-3-opus-20240229": {
            "description": "Most capable Opus model - complex reasoning and analysis",
            "recommended_for": ["complex reasoning", "architectural decisions", "difficult problems"],
            "relative_cost": "highest",
            "relative_speed": "slowest",
            "capabilities": ["advanced reasoning", "complex debugging", "system design", "thorough analysis"]
        }
    }
    return {
        "models": models,
        "default": "claude-3-5-sonnet-20241022",
        "selection_guidance": "Use Haiku for simple tasks, Sonnet for most tasks, Opus only for complex reasoning"
    }

@app.get("/think-modes")
async def list_think_modes():
    """DEPRECATED: List think modes (not supported in current Claude CLI).

    Think modes (--think, --think-hard, --ultrathink) are not available in the current
    version of Claude Code CLI. This endpoint is maintained for API compatibility only.

    CURRENT BEHAVIOR:
    - All think_mode values are accepted but ignored
    - Claude CLI manages reasoning depth internally based on task complexity
    - No additional tokens or cost associated with think mode selection
    - Always use 'none' as the think_mode parameter value

    HISTORICAL CONTEXT:
    These modes were designed for different levels of analytical depth:
    - 'think': Multi-file analysis (~4K tokens) - NOT AVAILABLE
    - 'think-hard': Deep system analysis (~10K tokens) - NOT AVAILABLE
    - 'ultrathink': Maximum depth (~32K tokens) - NOT AVAILABLE

    FOR LLM TOOL USERS:
    Do not attempt to use think modes in your queries. The parameter is kept for
    backward compatibility but has no effect on execution. Claude CLI automatically
    determines appropriate reasoning depth based on task requirements.
    """
    return {
        "status": "deprecated",
        "modes": {
            "none": "Standard execution (only supported mode)"
        },
        "default": "none",
        "note": "Think modes are not supported in current Claude CLI version. Parameter accepted for compatibility but has no effect."
    }

@app.post("/query", response_model=QueryResponse)
async def query_claude(request: QueryRequest):
    """Execute Claude Code CLI query with full agentic capabilities.

    CAPABILITIES:
    - Natural language task execution with autonomous tool usage
    - Multi-turn agentic operations (file operations, code analysis, bash commands)
    - Model selection for cost/performance optimization
    - Custom system prompts for specialized behavior
    - Tool restriction for security constraints

    EXECUTION FLOW:
    1. Claude Code receives prompt and analyzes task requirements
    2. Autonomously selects and uses tools (Read, Write, Edit, Bash, Grep, Glob, etc.)
    3. Performs multi-turn operations as needed to complete task
    4. Returns structured response with result, cost, timing, and metadata

    RESPONSE CHARACTERISTICS:
    - Duration: 2-5 seconds for simple queries, 20-60 seconds for complex multi-step tasks
    - Cost: Varies by model (Haiku ~$0.02-0.05, Sonnet ~$0.05-0.15, Opus higher)
    - Turns: Automatically managed by Claude based on task complexity
    - Result: May be empty if Claude performed file operations without text output

    USE CASES:
    - Code generation and modification
    - File analysis and searching
    - Multi-file refactoring operations
    - System information gathering
    - Automated debugging and testing
    - Documentation generation

    PERFORMANCE TIPS:
    - Use Haiku for simple, straightforward queries (fastest, cheapest)
    - Use Sonnet for balanced performance on most tasks (recommended default)
    - Use Opus only for complex reasoning that requires highest capability
    - Provide clear, specific prompts for better efficiency
    - Use system_prompt to add context without repeating in every query

    ERROR HANDLING:
    - Returns 500 with error details if Claude CLI execution fails
    - Returns 504 if query exceeds 300 second timeout
    - Returns structured error messages for invalid parameters
    """
    
    # Build command
    cmd = [
        "claude",
        "-p", request.prompt,
        "--output-format", "json"
    ]

    # Note: --max-turns flag doesn't exist in Claude CLI
    # Keeping max_turns parameter for API compatibility but not passing to CLI
    
    # Add optional parameters
    if request.model:
        cmd.extend(["--model", request.model])

    # Note: Think modes (--think, --think-hard, --ultrathink) are not supported in Claude CLI
    # Keeping parameter for API compatibility but not passing to CLI

    if request.system_prompt:
        cmd.extend(["--append-system-prompt", request.system_prompt])
    
    if request.allowed_tools:
        cmd.extend(["--allowedTools", request.allowed_tools])
    
    if request.verbose:
        cmd.append("--verbose")
    
    try:
        # Run in clean temp directory to avoid CLAUDE.md context loading
        with tempfile.TemporaryDirectory() as tmpdir:
            # Use asyncio subprocess for non-blocking execution
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=tmpdir
            )
            
            # Wait with timeout
            try:
                stdout, stderr = await asyncio.wait_for(
                    process.communicate(),
                    timeout=300
                )
            except asyncio.TimeoutError:
                process.kill()
                await process.wait()
                raise HTTPException(status_code=504, detail="Request timed out after 300 seconds")
            
            # Check for errors
            if process.returncode != 0:
                error_msg = stderr.decode('utf-8')
                raise HTTPException(status_code=500, detail=f"Claude CLI error: {error_msg}")
            
            # Parse JSON response
            result_text = stdout.decode('utf-8')
            try:
                result = json.loads(result_text)
            except json.JSONDecodeError as e:
                raise HTTPException(status_code=500, detail=f"Failed to parse Claude response: {e}")
            
            # Extract and return structured response
            if result.get('type') == 'result':
                return QueryResponse(
                    success=True,
                    result=result.get('result', ''),
                    cost_usd=result.get('total_cost_usd', 0),
                    duration_ms=result.get('duration_ms', 0),
                    num_turns=result.get('num_turns', 0),
                    session_id=result.get('session_id', ''),
                    model_used=request.model or "default",
                    think_mode=request.think_mode or "none"
                )
            else:
                raise HTTPException(status_code=500, detail="Unexpected response format from Claude CLI")
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Unexpected error: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=9145)
