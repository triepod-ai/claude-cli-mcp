#!/bin/bash
# Quick start script for Claude Code MCP + MCPO experimentation

set -e  # Exit on any error

echo "🚀 Starting Claude Code MCP Server + MCPO Proxy..."

# Check requirements
if ! command -v claude &> /dev/null; then
    echo "❌ Claude Code CLI not found. Please install with: npm install -g @anthropic-ai/claude-code"
    exit 1
fi

if [ -z "$ANTHROPIC_API_KEY" ]; then
    echo "❌ ANTHROPIC_API_KEY environment variable not set"
    echo "   Please set it with: export ANTHROPIC_API_KEY='your-key-here'"
    exit 1
fi

echo "✅ Claude Code CLI found"
echo "✅ API key configured"

# Install Python dependencies if needed
if ! python3 -c "import fastmcp" 2>/dev/null; then
    echo "📦 Installing Python dependencies..."
    pip3 install -r requirements.txt
fi

echo "✅ Dependencies installed"

# Test Claude Code works
echo "🧪 Testing Claude Code CLI..."
if ! claude -p "Hello" --output-format json >/dev/null 2>&1; then
    echo "❌ Claude Code CLI test failed"
    echo "   Make sure your API key is valid and Claude Code is working"
    exit 1
fi

echo "✅ Claude Code CLI working"

# Start MCPO in background
echo "🌐 Starting MCPO proxy on port 9145..."
mcpo --config mcpo-config.json --port 9145 &
MCPO_PID=$!

# Give MCPO time to start
sleep 3

# Test if MCPO is responding
if curl -s http://localhost:9140/health >/dev/null 2>&1; then
    echo "✅ MCPO proxy started successfully"
else
    echo "⚠️  MCPO may still be starting..."
fi

echo ""
echo "🎉 Setup complete! Try these URLs:"
echo "   📖 API Documentation: http://localhost:9145/claude-code/docs"
echo "   🧪 Test endpoint: http://localhost:9145/claude-code/list_models"
echo ""
echo "💡 Example API call:"
echo "   curl -X POST http://localhost:9145/claude-code/query_claude \\"
echo "     -H 'Content-Type: application/json' \\"
echo "     -d '{\"prompt\": \"What is 2+2?\", \"model\": \"claude-3-5-sonnet-20241022\", \"think_mode\": \"think\"}'"
echo ""
echo "🛑 To stop the server: kill $MCPO_PID"
echo "   (or press Ctrl+C if running in foreground)"

# Keep script running to show PID
trap "echo ''; echo '🛑 Stopping MCPO...'; kill $MCPO_PID 2>/dev/null; exit 0" INT
echo "💤 MCPO running with PID: $MCPO_PID (Press Ctrl+C to stop)"
wait $MCPO_PID