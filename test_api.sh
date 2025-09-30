#!/bin/bash
# Automated test suite for Claude Code MCP API
# Tests LLM compatibility and basic functionality

set -euo pipefail

BASE_URL="http://localhost:9145"
PASSED=0
FAILED=0
TESTS_RUN=0

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

test_endpoint() {
  local name="$1"
  local method="$2"
  local path="$3"
  local data="$4"
  local expected="$5"
  local max_wait="${6:-30}"  # Default 30s timeout

  ((TESTS_RUN++))
  echo -n "Test $TESTS_RUN: $name ... "

  # Run with timeout
  response=$(timeout "$max_wait" curl -s -X "$method" "$BASE_URL$path" \
    -H "Content-Type: application/json" \
    -d "$data" 2>&1 || echo "TIMEOUT")

  if [ "$response" = "TIMEOUT" ]; then
    echo -e "${RED}❌ TIMEOUT${NC}"
    echo "  Expected: $expected"
    ((FAILED++))
  elif echo "$response" | grep -q "$expected"; then
    echo -e "${GREEN}✅ PASS${NC}"
    ((PASSED++))
  else
    echo -e "${RED}❌ FAIL${NC}"
    echo "  Expected: $expected"
    echo "  Response: $(echo "$response" | head -c 200)..."
    ((FAILED++))
  fi
}

test_response_structure() {
  local name="$1"
  local path="$2"
  local data="$3"
  local required_field="$4"

  ((TESTS_RUN++))
  echo -n "Test $TESTS_RUN: $name ... "

  response=$(curl -s -X POST "$BASE_URL$path" \
    -H "Content-Type: application/json" \
    -d "$data" 2>&1)

  if echo "$response" | jq -e ".$required_field" >/dev/null 2>&1; then
    echo -e "${GREEN}✅ PASS${NC}"
    ((PASSED++))
  else
    echo -e "${RED}❌ FAIL${NC}"
    echo "  Missing field: .$required_field"
    echo "  Response: $(echo "$response" | jq . 2>/dev/null || echo "$response")"
    ((FAILED++))
  fi
}

echo "🧪 Claude Code MCP API Test Suite"
echo "=================================="
echo ""

# Phase 1: Server Health
echo -e "${YELLOW}Phase 1: Server Health${NC}"
test_endpoint "Server Responds" "GET" "/docs" "" "swagger-ui" 5
test_endpoint "OpenAPI Available" "GET" "/openapi.json" "" "paths" 5
echo ""

# Phase 2: Basic Functionality (no Claude API calls)
echo -e "${YELLOW}Phase 2: Basic Functionality${NC}"
test_endpoint "List Models" "POST" "/list_models" "{}" "claude-3-5-sonnet" 5
test_endpoint "Explain Think Modes" "POST" "/explain_think_modes" "{}" "think_modes" 5
echo ""

# Phase 3: Response Structure Validation
echo -e "${YELLOW}Phase 3: Response Structure${NC}"
test_response_structure "List Models Has Structure" "/list_models" "{}" "available_models"
test_response_structure "Think Modes Has Structure" "/explain_think_modes" "{}" "think_modes"
echo ""

# Phase 4: Simple Claude Queries (requires API key)
echo -e "${YELLOW}Phase 4: Claude API Integration${NC}"
if [ -z "${ANTHROPIC_API_KEY:-}" ]; then
  echo -e "${YELLOW}⚠️  ANTHROPIC_API_KEY not set - skipping Claude API tests${NC}"
else
  test_endpoint "Basic Query" "POST" "/query_claude" '{"prompt":"What is 2+2? Answer with just the number."}' "result" 60
  test_endpoint "Model Selection" "POST" "/query_claude" '{"prompt":"Say hi","model":"claude-3-5-haiku-20241022"}' "result" 60
  test_response_structure "Query Response Structure" "/query_claude" '{"prompt":"test"}' "result"
  test_response_structure "Query Has Cost" "/query_claude" '{"prompt":"test"}' "cost_usd"
  test_response_structure "Query Has Duration" "/query_claude" '{"prompt":"test"}' "duration_ms"
fi
echo ""

# Phase 5: Error Handling
echo -e "${YELLOW}Phase 5: Error Handling${NC}"
test_endpoint "Handles Missing Prompt" "POST" "/query_claude" '{}' "detail" 5
test_endpoint "Handles Invalid JSON" "POST" "/query_claude" 'invalid{json' "detail" 5
echo ""

# Summary
echo "=================================="
echo -e "Results: ${GREEN}$PASSED passed${NC}, ${RED}$FAILED failed${NC} (out of $TESTS_RUN tests)"
echo ""

if [ $FAILED -eq 0 ]; then
  echo -e "${GREEN}✅ All tests passed!${NC}"
  echo ""
  echo "API is ready for LLM integration:"
  echo "  - All endpoints responding correctly"
  echo "  - Response structures are valid JSON"
  echo "  - Error handling is working"
  echo ""
  echo "Next steps:"
  echo "  1. Test with actual LLM tool calls"
  echo "  2. Verify OpenAPI spec completeness"
  echo "  3. Test concurrent requests"
  exit 0
else
  echo -e "${RED}❌ Some tests failed${NC}"
  echo ""
  echo "Review failed tests above and:"
  echo "  1. Check server logs in logs/ directory"
  echo "  2. Verify MCPO is running: ps aux | grep mcpo"
  echo "  3. Check endpoint paths in OpenAPI: curl -s $BASE_URL/openapi.json | jq '.paths | keys'"
  exit 1
fi