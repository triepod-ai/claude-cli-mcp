# Claude Code MCP Testing Plan

## Issue Identified
**Problem**: Endpoints returning `{"detail":"Not Found"}` or `{"detail":{"message":"Unexpected error","error":""}}`

**Root Cause**: The MCPO server is running but endpoints are at root level (e.g., `/query_claude`) not with `/claude-code/` prefix as documented.

**Status**: ✅ Server is running, MCP server initializes correctly, but endpoint routing needs verification

---

## Comprehensive Testing Plan for LLM Tool Invocation

### Objective
Ensure Claude Code MCP tools are reliably callable by other LLMs through the REST API, with proper error handling, response formatting, and timeout management.

---

## Phase 1: Endpoint Discovery & Validation

### Test 1.1: OpenAPI Spec Verification
**Goal**: Confirm all tools are properly exposed in OpenAPI spec

```bash
# Check OpenAPI spec
curl -s http://localhost:9145/openapi.json | jq '.paths | keys'

# Expected: ["/query_claude", "/list_models", "/explain_think_modes"]
```

**Success Criteria**:
- All 3 endpoints present in OpenAPI spec
- Correct HTTP methods (POST for all tools)
- Proper schema definitions for request/response

### Test 1.2: Endpoint Path Resolution
**Goal**: Determine correct endpoint paths

```bash
# Test root-level paths
curl -s -X POST http://localhost:9145/query_claude \
  -H "Content-Type: application/json" \
  -d '{"prompt": "test"}'

# Test with namespace prefix (if configured)
curl -s -X POST http://localhost:9145/claude-code/query_claude \
  -H "Content-Type: application/json" \
  -d '{"prompt": "test"}'
```

**Success Criteria**:
- Identify working endpoint paths
- Update documentation with correct paths
- Verify consistent path structure

---

## Phase 2: Basic Functionality Tests

### Test 2.1: list_models (GET equivalent)
**Goal**: Verify simplest endpoint works (no external API call)

```bash
# Test list_models
curl -s -X POST http://localhost:9145/list_models

# Expected: JSON with available models
```

**Success Criteria**:
- Returns JSON with model list
- Response time < 1 second
- No external API dependency

### Test 2.2: explain_think_modes (GET equivalent)
**Goal**: Verify documentation endpoint

```bash
# Test explain_think_modes
curl -s -X POST http://localhost:9145/explain_think_modes

# Expected: JSON with think mode descriptions
```

**Success Criteria**:
- Returns JSON with think mode details
- Response time < 1 second
- Clear documentation format

### Test 2.3: query_claude - Minimal Query
**Goal**: Verify simplest Claude Code invocation

```bash
# Minimal query (should use defaults)
curl -s -X POST http://localhost:9145/query_claude \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What is 2+2?"}'

# Expected: JSON with result, cost_usd, duration_ms
```

**Success Criteria**:
- Returns valid JSON response
- Contains "result" field with Claude's answer
- Includes metadata: cost_usd, duration_ms, model_used
- Response time < 60 seconds
- No error messages

---

## Phase 3: Parameter Validation Tests

### Test 3.1: Model Selection
**Goal**: Verify different models work

```bash
# Test each model
for model in "claude-3-5-sonnet-20241022" "claude-3-5-haiku-20241022" "claude-3-opus-20240229"; do
  echo "Testing: $model"
  curl -s -X POST http://localhost:9145/query_claude \
    -H "Content-Type: application/json" \
    -d "{\"prompt\": \"Say hello\", \"model\": \"$model\"}" \
    | jq '{model: .model_used, result: .result[:50]}'
done
```

**Success Criteria**:
- All 3 models return successful responses
- model_used field matches requested model
- Different response styles/quality observed

### Test 3.2: Think Modes
**Goal**: Verify think mode flags work

```bash
# Test each think mode
for mode in "none" "think" "think-hard" "ultrathink"; do
  echo "Testing think mode: $mode"
  curl -s -X POST http://localhost:9145/query_claude \
    -H "Content-Type: application/json" \
    -d "{\"prompt\": \"Analyze this: 2+2\", \"think_mode\": \"$mode\"}" \
    | jq '{think_mode: .think_mode, duration_ms: .duration_ms}'
done
```

**Success Criteria**:
- All modes return valid responses
- Response times increase with think depth
- No errors for any mode

### Test 3.3: System Prompts
**Goal**: Verify custom system prompts work

```bash
curl -s -X POST http://localhost:9145/query_claude \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "How do I center a div?",
    "system_prompt": "You are a senior frontend developer. Always respond with exactly 3 words.",
    "model": "claude-3-5-haiku-20241022"
  }' | jq '.result'
```

**Success Criteria**:
- Response reflects system prompt influence
- No errors or warnings

### Test 3.4: Max Turns
**Goal**: Verify max_turns parameter works

```bash
curl -s -X POST http://localhost:9145/query_claude \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Count to 10",
    "max_turns": 1,
    "model": "claude-3-5-haiku-20241022"
  }' | jq '{num_turns: .num_turns, result: .result[:100]}'
```

**Success Criteria**:
- num_turns respects max_turns parameter
- Response completes without errors

---

## Phase 4: Error Handling Tests

### Test 4.1: Invalid Model
**Goal**: Verify graceful error handling

```bash
curl -s -X POST http://localhost:9145/query_claude \
  -H "Content-Type: application/json" \
  -d '{"prompt": "test", "model": "invalid-model-name"}'
```

**Expected Behavior**:
- Clear error message indicating invalid model
- No server crash or timeout

### Test 4.2: Empty Prompt
**Goal**: Verify prompt validation

```bash
curl -s -X POST http://localhost:9145/query_claude \
  -H "Content-Type: application/json" \
  -d '{"prompt": ""}'
```

**Expected Behavior**:
- Error message or minimal response
- No crash or hang

### Test 4.3: Invalid Think Mode
**Goal**: Verify think mode validation

```bash
curl -s -X POST http://localhost:9145/query_claude \
  -H "Content-Type: application/json" \
  -d '{"prompt": "test", "think_mode": "super-duper-think"}'
```

**Expected Behavior**:
- Either uses default or returns clear error
- No crash

### Test 4.4: Missing Required Fields
**Goal**: Verify schema validation

```bash
curl -s -X POST http://localhost:9145/query_claude \
  -H "Content-Type: application/json" \
  -d '{}'
```

**Expected Behavior**:
- 422 validation error
- Clear message about missing "prompt"

---

## Phase 5: LLM Integration Tests

### Test 5.1: MCP Tool Schema Validation
**Goal**: Verify MCP tool schemas are LLM-compatible

**Manual Check**:
```bash
curl -s http://localhost:9145/openapi.json | jq '.components.schemas'
```

**Validation Criteria**:
- All required parameters marked correctly
- Clear descriptions for each parameter
- Proper types (string, integer, boolean)
- Default values documented

### Test 5.2: Simulated LLM Tool Call
**Goal**: Test exact JSON format an LLM would send

```bash
# Simulate what an LLM would send based on OpenAPI spec
curl -s -X POST http://localhost:9145/query_claude \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Explain quantum computing briefly",
    "model": "claude-3-5-sonnet-20241022",
    "think_mode": "none",
    "max_turns": 3,
    "system_prompt": "",
    "allowed_tools": "",
    "verbose": false
  }'
```

**Success Criteria**:
- Response format matches OpenAPI spec
- All metadata fields present
- Result is properly formatted text

### Test 5.3: Response Parsing Test
**Goal**: Verify LLMs can extract result reliably

```bash
# Test that result is always at consistent path
curl -s -X POST http://localhost:9145/query_claude \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Say hi"}' \
  | jq -e '.result' > /dev/null && echo "✅ Result field exists" || echo "❌ Result field missing"
```

**Success Criteria**:
- `.result` field always present on success
- `.result` is always a string
- Error responses have consistent structure

---

## Phase 6: Performance & Reliability Tests

### Test 6.1: Timeout Handling
**Goal**: Verify 300s timeout works

```bash
# Long-running query
timeout 350s curl -s -X POST http://localhost:9145/query_claude \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Write a complete implementation of a distributed database system",
    "think_mode": "ultrathink",
    "model": "claude-3-opus-20240229"
  }'
```

**Success Criteria**:
- Returns timeout error after 300s
- Server remains responsive
- Clear timeout error message

### Test 6.2: Concurrent Requests
**Goal**: Verify server handles multiple requests

```bash
# Send 3 concurrent requests
for i in {1..3}; do
  (curl -s -X POST http://localhost:9145/query_claude \
    -H "Content-Type: application/json" \
    -d "{\"prompt\": \"Request $i: What is $i + $i?\"}" \
    | jq '{request: '$i', result: .result[:50]}') &
done
wait
```

**Success Criteria**:
- All requests complete successfully
- Responses are independent (no cross-contamination)
- Server remains stable

### Test 6.3: Cost Tracking Accuracy
**Goal**: Verify cost metadata is accurate

```bash
# Run multiple queries and track costs
for model in "claude-3-5-haiku-20241022" "claude-3-5-sonnet-20241022"; do
  curl -s -X POST http://localhost:9145/query_claude \
    -H "Content-Type: application/json" \
    -d "{\"prompt\": \"Hello\", \"model\": \"$model\"}" \
    | jq '{model: .model_used, cost_usd: .cost_usd}'
done
```

**Success Criteria**:
- Haiku costs < Sonnet costs
- Non-zero costs reported
- Costs match Anthropic pricing tiers

---

## Phase 7: Documentation Tests

### Test 7.1: Interactive Docs Accessibility
**Goal**: Verify Swagger UI works

```bash
# Check docs endpoint
curl -s http://localhost:9145/docs | grep -q "swagger-ui" && echo "✅ Docs available" || echo "❌ Docs broken"
```

**Success Criteria**:
- Swagger UI loads correctly
- All 3 tools visible
- "Try it out" functionality works

### Test 7.2: OpenAPI Spec Completeness
**Goal**: Verify spec has all needed info for LLMs

```bash
curl -s http://localhost:9145/openapi.json | jq '{
  title: .info.title,
  version: .info.version,
  tool_count: (.paths | length),
  schemas: (.components.schemas | keys | length)
}'
```

**Success Criteria**:
- Clear title and version
- All 3 tools documented
- Complete schema definitions

---

## Automated Test Suite

### Create test_api.sh
```bash
#!/bin/bash
# Automated test suite for Claude Code MCP API

set -euo pipefail

BASE_URL="http://localhost:9145"
PASSED=0
FAILED=0

test_endpoint() {
  local name="$1"
  local method="$2"
  local path="$3"
  local data="$4"
  local expected="$5"

  echo -n "Testing: $name ... "

  response=$(curl -s -X "$method" "$BASE_URL$path" \
    -H "Content-Type: application/json" \
    -d "$data" 2>&1)

  if echo "$response" | grep -q "$expected"; then
    echo "✅ PASS"
    ((PASSED++))
  else
    echo "❌ FAIL"
    echo "  Response: $response"
    ((FAILED++))
  fi
}

# Run tests
echo "🧪 Claude Code MCP API Test Suite"
echo "=================================="

test_endpoint "List Models" "POST" "/list_models" "{}" "claude-3-5-sonnet"
test_endpoint "Explain Think Modes" "POST" "/explain_think_modes" "{}" "think_modes"
test_endpoint "Basic Query" "POST" "/query_claude" '{"prompt":"2+2"}' "result"
test_endpoint "Model Selection" "POST" "/query_claude" '{"prompt":"hi","model":"claude-3-5-haiku-20241022"}' "result"

echo ""
echo "Results: $PASSED passed, $FAILED failed"
[ $FAILED -eq 0 ] && exit 0 || exit 1
```

---

## Testing Checklist for LLM Compatibility

- [ ] **Phase 1**: All endpoints discoverable via OpenAPI
- [ ] **Phase 2**: All 3 tools return valid responses
- [ ] **Phase 3**: All parameters work as documented
- [ ] **Phase 4**: Error handling is graceful and informative
- [ ] **Phase 5**: LLM tool call format is correct
- [ ] **Phase 6**: Performance meets requirements (timeouts, concurrency)
- [ ] **Phase 7**: Documentation is complete and accurate
- [ ] **Automated**: Test suite runs successfully

---

## Next Steps

1. **Fix Current Issue**: Determine correct endpoint paths
2. **Run Phase 1-2**: Validate basic functionality
3. **Create test_api.sh**: Implement automated test suite
4. **Run Full Suite**: Execute all phases
5. **Document Results**: Update README with correct usage
6. **Test with Real LLM**: Try calling from ChatGPT, Claude, etc.

---

## Expected LLM Tool Call Format

When an LLM calls this API, it should format requests like:

```json
{
  "method": "POST",
  "url": "http://localhost:9145/query_claude",
  "headers": {
    "Content-Type": "application/json"
  },
  "body": {
    "prompt": "User's question or task",
    "model": "claude-3-5-sonnet-20241022",
    "think_mode": "none",
    "max_turns": 3
  }
}
```

**Success Response Format**:
```json
{
  "success": true,
  "result": "Claude's response text...",
  "cost_usd": 0.001234,
  "duration_ms": 1523,
  "num_turns": 1,
  "session_id": "abc123",
  "model_used": "claude-3-5-sonnet-20241022",
  "think_mode": "none"
}
```