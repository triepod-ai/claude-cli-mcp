#!/bin/bash
# Quick test suite - tests that don't require Claude API calls

set -euo pipefail

BASE_URL="http://localhost:9145"

echo "🧪 Claude Code MCP API - Quick Test Suite"
echo "=========================================="
echo ""

echo "Test 1: Server Health"
curl -s http://localhost:9145/docs | grep -q "swagger-ui" && echo "✅ Server responding" || echo "❌ Server not responding"

echo ""
echo "Test 2: OpenAPI Spec"
curl -s http://localhost:9145/openapi.json | jq -e '.paths' >/dev/null && echo "✅ OpenAPI spec valid" || echo "❌ OpenAPI spec invalid"

echo ""
echo "Test 3: List Models Endpoint"
response=$(curl -s -X POST $BASE_URL/list_models)
echo "$response" | jq -e '.available_models' >/dev/null && echo "✅ List models working" || echo "❌ List models failed"
echo "Available models:"
echo "$response" | jq '.available_models | keys[]'

echo ""
echo "Test 4: Explain Think Modes Endpoint"
response=$(curl -s -X POST $BASE_URL/explain_think_modes)
echo "$response" | jq -e '.think_modes' >/dev/null && echo "✅ Think modes working" || echo "❌ Think modes failed"
echo "Think modes:"
echo "$response" | jq '.think_modes | keys[]'

echo ""
echo "Test 5: Query Endpoint Structure"
response=$(curl -s -X POST $BASE_URL/query_claude \
  -H "Content-Type: application/json" \
  -d '{}' 2>&1)
echo "$response" | grep -q "detail" && echo "✅ Query endpoint validates input" || echo "❌ Query endpoint broken"

echo ""
echo "Test 6: OpenAPI Endpoint Paths"
echo "Checking available paths:"
curl -s http://localhost:9145/openapi.json | jq '.paths | keys[]'

echo ""
echo "=========================================="
echo "✅ Basic tests complete!"
echo ""
echo "LLM Integration Summary:"
echo "  • Endpoints: /list_models, /explain_think_modes, /query_claude"
echo "  • Method: POST for all endpoints"
echo "  • Headers: Content-Type: application/json"
echo "  • Docs: http://localhost:9145/docs"
echo ""
echo "Sample LLM tool call:"
cat << 'EOF'
{
  "method": "POST",
  "url": "http://localhost:9145/query_claude",
  "headers": {"Content-Type": "application/json"},
  "body": {
    "prompt": "Your question here",
    "model": "claude-3-5-sonnet-20241022",
    "think_mode": "none"
  }
}
EOF