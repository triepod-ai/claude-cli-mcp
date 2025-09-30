#!/usr/bin/env python3
"""
Claude Code MCP Server - Simple wrapper for experimentation
Exposes Claude Code CLI through MCP for model selection and think modes
"""

from mcp.server.fastmcp import FastMCP, Context
from typing import Annotated, Optional
import subprocess
import json
import asyncio
import tempfile
import os
from pydantic import Field

class ClaudeCodeMCP(FastMCP):
    def __init__(self):
        super().__init__(
            name="claude-code-mcp",
            instructions="MCP server for Claude Code CLI experimentation with model selection and think modes"
        )
        self.setup_tools()

    def setup_tools(self):
        async def query_claude(
            ctx: Context,
            prompt: Annotated[str, Field(description="The question or task to send to Claude Code CLI. Can be any natural language query or instruction.")],
            model: Annotated[str, Field(default="", description="Claude model to use. Options: claude-3-5-sonnet-20241022 (recommended, balanced), claude-3-5-haiku-20241022 (fast, simple tasks), claude-3-opus-20240229 (most capable, complex reasoning). Leave empty for default model from config.")] = "",
            think_mode: Annotated[str, Field(default="none", description="Analysis depth mode. Options: 'none' (standard execution, default), 'think' (multi-file analysis, ~4K tokens), 'think-hard' (deep architectural analysis, ~10K tokens), 'ultrathink' (maximum depth analysis, ~32K tokens). Use higher modes for complex system-wide analysis.")] = "none",
            max_turns: Annotated[int, Field(default=3, description="Maximum number of agentic turns Claude Code can take (1-10). Higher values allow more tool usage and iterative problem solving but increase cost and time.")] = 3,
            system_prompt: Annotated[str, Field(default="", description="Optional custom system prompt to modify Claude's behavior (e.g., 'You are a senior frontend developer' or 'Focus on security concerns').")] = "",
            allowed_tools: Annotated[str, Field(default="", description="Optional comma-separated list of allowed Claude Code tools (e.g., 'Read,Write,Bash'). Leave empty to allow all tools.")] = "",
            verbose: Annotated[bool, Field(default=False, description="Enable verbose output for debugging. Shows detailed execution information.")] = False,
        ) -> str:
            """Execute a Claude Code CLI query with full control over model selection, think modes, and execution parameters.

            This tool allows you to programmatically access Claude Code CLI with model experimentation capabilities.

            Response includes:
            - result: Claude's answer text
            - cost_usd: Total API cost in USD
            - duration_ms: Execution time in milliseconds
            - num_turns: Number of agentic turns used
            - session_id: Unique session identifier
            - model_used: Model that processed the request
            - think_mode: Think mode that was applied

            Typical response time: 5-30 seconds for simple queries, 20-60 seconds with think modes, up to 300 seconds maximum (timeout).

            Use cases:
            - Quick questions: Use default model with think_mode='none'
            - Code analysis: Use think_mode='think' for multi-file analysis
            - System design: Use think_mode='think-hard' or 'ultrathink' for architectural decisions
            - Cost optimization: Use claude-3-5-haiku-20241022 for simple tasks
            - Complex reasoning: Use claude-3-opus-20240229 for difficult problems"""

            await ctx.debug(f"Executing Claude query with model: {model or 'default'}, think_mode: {think_mode}")

            # Build command
            cmd = ["claude", "-p", prompt, "--output-format", "json", "--max-turns", str(max_turns)]

            # Add model selection
            if model:
                cmd.extend(["--model", model])

            # Add think mode flags (based on CLAUDE.md documentation)
            if think_mode == "think":
                cmd.append("--think")
            elif think_mode == "think-hard":
                cmd.append("--think-hard")
            elif think_mode == "ultrathink":
                cmd.append("--ultrathink")

            # Add other options
            if system_prompt:
                cmd.extend(["--system-prompt", system_prompt])

            if allowed_tools:
                cmd.extend(["--allowedTools", allowed_tools])

            if verbose:
                cmd.append("--verbose")

            await ctx.debug(f"Running command: {' '.join(cmd)}")

            try:
                # Run Claude Code CLI from a clean temporary directory
                # This prevents automatic loading of CLAUDE.md files which causes significant slowdown
                # Use asyncio subprocess to avoid blocking the event loop
                with tempfile.TemporaryDirectory() as tmpdir:
                    # Create async subprocess
                    process = await asyncio.create_subprocess_exec(
                        *cmd,
                        stdout=asyncio.subprocess.PIPE,
                        stderr=asyncio.subprocess.PIPE,
                        cwd=tmpdir
                    )

                    # Wait for completion with timeout
                    try:
                        stdout, stderr = await asyncio.wait_for(
                            process.communicate(),
                            timeout=300
                        )
                    except asyncio.TimeoutError:
                        process.kill()
                        await process.wait()
                        return "Error: Request timed out after 300 seconds"

                    # Decode output
                    stdout_text = stdout.decode('utf-8')
                    stderr_text = stderr.decode('utf-8')

                if process.returncode == 0:
                    try:
                        # Parse JSON response
                        json_result = json.loads(stdout_text)

                        # Extract key information for easy reading
                        if json_result.get('type') == 'result':
                            response = {
                                "success": True,
                                "result": json_result.get('result', ''),
                                "cost_usd": json_result.get('total_cost_usd', 0),
                                "duration_ms": json_result.get('duration_ms', 0),
                                "num_turns": json_result.get('num_turns', 0),
                                "session_id": json_result.get('session_id', ''),
                                "model_used": model or "default",
                                "think_mode": think_mode
                            }
                            return json.dumps(response, indent=2)
                        else:
                            return json.dumps(json_result, indent=2)

                    except json.JSONDecodeError as e:
                        return f"JSON Parse Error: {e}\nRaw output:\n{stdout_text}"
                else:
                    return f"Claude Code Error (exit {process.returncode}):\n{stderr_text}"

            except Exception as e:
                return f"Unexpected error: {str(e)}"

        async def list_models(ctx: Context) -> str:
            """List all available Claude models with descriptions and recommended use cases.

            Returns a JSON object containing:
            - available_models: Dictionary of model names with descriptions
            - usage: Instructions on how to use model names
            - note: Information about default model behavior

            Use this tool to:
            - Discover what models are available before calling query_claude
            - Understand the trade-offs between different models
            - Choose the right model for your specific task

            Response is immediate (< 1 second) as it doesn't call the Claude API."""
            models = {
                "claude-3-5-sonnet-20241022": "Latest Sonnet (recommended for most tasks)",
                "claude-3-5-haiku-20241022": "Fast Haiku (good for simple tasks)",
                "claude-3-opus-20240229": "Most capable Opus (best for complex reasoning)",
                "claude-3-sonnet-20240229": "Original Sonnet",
                "claude-3-haiku-20240307": "Original Haiku"
            }

            result = {
                "available_models": models,
                "usage": "Use the model name as the 'model' parameter in query_claude",
                "note": "Leave model empty to use default model from your Claude Code config"
            }

            return json.dumps(result, indent=2)

        async def explain_think_modes(ctx: Context) -> str:
            """Explain all available think modes with detailed descriptions, token costs, and auto-activation triggers.

            Returns a JSON object containing:
            - think_modes: Dictionary of mode names with full descriptions including token usage
            - usage: Instructions on how to specify think modes in query_claude
            - auto_activation: Conditions that trigger each think mode automatically

            Think mode overview:
            - 'none' (default): Standard execution, fastest, lowest cost
            - 'think': Multi-file analysis (~4K tokens), good for code reviews
            - 'think-hard': Deep system analysis (~10K tokens), for architecture work
            - 'ultrathink': Maximum depth (~32K tokens), for critical system redesigns

            Use this tool to:
            - Understand when to use each think mode
            - Learn about token costs and performance implications
            - Discover auto-activation conditions for advanced use cases

            Response is immediate (< 1 second) as it doesn't call the Claude API."""
            think_modes = {
                "none": "Standard Claude Code execution (default)",
                "think": "Multi-file analysis (~4K tokens) - enables Sequential MCP for structured problem-solving",
                "think-hard": "Deep architectural analysis (~10K tokens) - system-wide analysis with cross-module dependencies",
                "ultrathink": "Critical system redesign analysis (~32K tokens) - maximum depth analysis for complex problems"
            }

            result = {
                "think_modes": think_modes,
                "usage": "Use the think mode name as the 'think_mode' parameter in query_claude",
                "auto_activation": {
                    "think": "Auto-activates with: import chains >5 files, cross-module calls >10 references",
                    "think-hard": "Auto-activates with: system refactoring, bottlenecks >3 modules, security vulnerabilities",
                    "ultrathink": "Auto-activates with: legacy modernization, critical vulnerabilities, performance degradation >50%"
                }
            }

            return json.dumps(result, indent=2)

        # Register tools with enhanced descriptions for LLM discoverability
        self.tool(description="Execute Claude Code CLI queries with full control: choose models (Sonnet/Haiku/Opus), set think modes (none/think/think-hard/ultrathink), customize system prompts. Returns result with cost/timing metadata. Use for any task requiring Claude Code capabilities.")(query_claude)
        self.tool(description="List all available Claude models with descriptions and use case recommendations. Call this first to understand model options before using query_claude. Instant response, no API cost.")(list_models)
        self.tool(description="Explain think modes (none/think/think-hard/ultrathink) with token costs and auto-activation triggers. Use to understand which think mode to choose for your task complexity. Instant response, no API cost.")(explain_think_modes)

if __name__ == "__main__":
    import sys
    import os

    # Set unbuffered output for MCP protocol compliance
    os.environ['PYTHONUNBUFFERED'] = '1'

    server = ClaudeCodeMCP()

    # Run the server with stdio transport (required for MCPO)
    try:
        server.run(transport="stdio")
    except KeyboardInterrupt:
        # Don't print to stdout during shutdown (MCP protocol compliance)
        sys.exit(0)