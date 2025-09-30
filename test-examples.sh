#!/bin/bash
# Test examples for Claude Code MCP API experimentation

BASE_URL="http://localhost:9145/claude-code"

echo "🧪 Claude Code MCP API Test Examples"
echo "====================================="
echo ""

# Test 1: List available models
echo "📋 1. List Available Models:"
curl -s "$BASE_URL/list_models" | jq '.'
echo ""

# Test 2: Explain think modes
echo "🧠 2. Explain Think Modes:"
curl -s "$BASE_URL/explain_think_modes" | jq '.'
echo ""

# Test 3: Simple query with default model
echo "💬 3. Simple Query (Default Model):"
curl -s -X POST "$BASE_URL/query_claude" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What is 2 + 2? Explain your reasoning."}' | jq '.result'
echo ""

# Test 4: Query with specific model
echo "🎯 4. Query with Specific Model (Sonnet):"
curl -s -X POST "$BASE_URL/query_claude" \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Explain quantum computing in simple terms",
    "model": "claude-3-5-sonnet-20241022"
  }' | jq '.result'
echo ""

# Test 5: Query with think mode
echo "🤔 5. Query with Think Mode:"
curl -s -X POST "$BASE_URL/query_claude" \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Design a simple REST API for a todo app",
    "think_mode": "think",
    "model": "claude-3-5-sonnet-20241022"
  }' | jq '.result'
echo ""

# Test 6: Complex query with ultrathink
echo "🚀 6. Complex Query with Ultrathink Mode:"
curl -s -X POST "$BASE_URL/query_claude" \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Analyze the trade-offs between microservices and monolithic architecture",
    "think_mode": "ultrathink",
    "model": "claude-3-opus-20240229",
    "max_turns": 2
  }' | jq '.result'
echo ""

# Test 7: Query with system prompt
echo "🎭 7. Query with Custom System Prompt:"
curl -s -X POST "$BASE_URL/query_claude" \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "How do I center a div?",
    "system_prompt": "You are a senior frontend developer. Always provide modern, best-practice solutions.",
    "model": "claude-3-5-sonnet-20241022"
  }' | jq '.result'
echo ""

# Test 8: Full response with metadata
echo "📊 8. Full Response with Cost and Timing:"
curl -s -X POST "$BASE_URL/query_claude" \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Write a Python function to calculate fibonacci numbers",
    "model": "claude-3-5-haiku-20241022",
    "think_mode": "none"
  }' | jq '{result: .result, cost: .cost_usd, duration_ms: .duration_ms, model: .model_used}'
echo ""

echo "✅ All tests completed!"
echo ""
echo "💡 Try your own experiments:"
echo "   - Different models: haiku (fast), sonnet (balanced), opus (powerful)"
echo "   - Think modes: think (structured), think-hard (deep), ultrathink (comprehensive)"
echo "   - Custom system prompts for specific roles"
echo ""
echo "📖 View interactive docs at: http://localhost:9145/claude-code/docs"