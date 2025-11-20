#!/bin/bash
set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Get stack name from samconfig.yaml or use default
STACK_NAME="${STACK_NAME:-mlb-showdown-backend}"
REGION="${AWS_REGION:-us-east-1}"

echo "Verifying Lambda deployment for stack: $STACK_NAME"
echo "Region: $REGION"
echo ""

# Get Lambda function name from CloudFormation stack
echo "Retrieving Lambda function name from stack..."
FUNCTION_NAME=$(aws cloudformation describe-stack-resources \
  --stack-name "$STACK_NAME" \
  --region "$REGION" \
  --query "StackResources[?ResourceType=='AWS::Lambda::Function'].PhysicalResourceId" \
  --output text 2>/dev/null)

if [ -z "$FUNCTION_NAME" ]; then
  echo -e "${RED}❌ Error: Could not find Lambda function in stack $STACK_NAME${NC}"
  exit 1
fi

echo -e "${GREEN}✓ Found Lambda function: $FUNCTION_NAME${NC}"
echo ""

# Check Lambda function configuration
echo "Checking Lambda function configuration..."
CONFIG=$(aws lambda get-function-configuration \
  --function-name "$FUNCTION_NAME" \
  --region "$REGION" \
  --query '[PackageType,Code.ImageUri,ImageConfig,State,LastUpdateStatus]' \
  --output json 2>/dev/null)

if [ $? -ne 0 ]; then
  echo -e "${RED}❌ Error: Could not retrieve Lambda function configuration${NC}"
  exit 1
fi

PACKAGE_TYPE=$(echo "$CONFIG" | jq -r '.[0]')
IMAGE_URI=$(echo "$CONFIG" | jq -r '.[1]')
IMAGE_CONFIG=$(echo "$CONFIG" | jq -r '.[2]')
STATE=$(echo "$CONFIG" | jq -r '.[3]')
UPDATE_STATUS=$(echo "$CONFIG" | jq -r '.[4]')

echo "  Package Type: $PACKAGE_TYPE"
echo "  State: $STATE"
echo "  Last Update Status: $UPDATE_STATUS"
echo "  Image URI: ${IMAGE_URI:-<not set>}"
echo "  Image Config: ${IMAGE_CONFIG:-<not set>}"

# Verify PackageType
if [ "$PACKAGE_TYPE" != "Image" ]; then
  echo -e "${RED}❌ Error: PackageType is not 'Image' (got: $PACKAGE_TYPE)${NC}"
  exit 1
fi
echo -e "${GREEN}✓ PackageType is correct${NC}"

# Verify ImageUri
if [ "$IMAGE_URI" == "null" ] || [ -z "$IMAGE_URI" ]; then
  echo -e "${RED}❌ Error: ImageUri is not set${NC}"
  exit 1
fi
echo -e "${GREEN}✓ ImageUri is set: $IMAGE_URI${NC}"

# Verify ImageConfig
if [ "$IMAGE_CONFIG" == "null" ] || [ -z "$IMAGE_CONFIG" ]; then
  echo -e "${YELLOW}⚠ Warning: ImageConfig is not set (will use Dockerfile CMD)${NC}"
else
  IMAGE_COMMAND=$(echo "$IMAGE_CONFIG" | jq -r '.Command[0]' 2>/dev/null || echo "")
  if [ -n "$IMAGE_COMMAND" ] && [ "$IMAGE_COMMAND" != "null" ]; then
    echo -e "${GREEN}✓ ImageConfig.Command is set: $IMAGE_COMMAND${NC}"
  else
    echo -e "${YELLOW}⚠ Warning: ImageConfig.Command is not set${NC}"
  fi
fi

# Verify function state
if [ "$STATE" != "Active" ]; then
  echo -e "${YELLOW}⚠ Warning: Function state is '$STATE' (expected 'Active')${NC}"
else
  echo -e "${GREEN}✓ Function is Active${NC}"
fi

# Verify update status
if [ "$UPDATE_STATUS" != "Successful" ]; then
  echo -e "${RED}❌ Error: Last update status is '$UPDATE_STATUS' (expected 'Successful')${NC}"
  exit 1
fi
echo -e "${GREEN}✓ Last update was successful${NC}"

echo ""

# Test Lambda invocation
echo "Testing Lambda function invocation..."
TEST_EVENT='{"rawPath":"/products","requestContext":{"http":{"method":"GET"}}}'

INVOCATION_RESULT=$(aws lambda invoke \
  --function-name "$FUNCTION_NAME" \
  --region "$REGION" \
  --payload "$TEST_EVENT" \
  --cli-binary-format raw-in-base64-out \
  /tmp/lambda-response.json 2>&1)

if [ $? -ne 0 ]; then
  echo -e "${RED}❌ Error: Lambda invocation failed${NC}"
  echo "$INVOCATION_RESULT"
  exit 1
fi

# Check response
if [ -f /tmp/lambda-response.json ]; then
  RESPONSE=$(cat /tmp/lambda-response.json)
  STATUS_CODE=$(echo "$RESPONSE" | jq -r '.statusCode' 2>/dev/null || echo "")
  
  if [ -n "$STATUS_CODE" ] && [ "$STATUS_CODE" != "null" ]; then
    if [ "$STATUS_CODE" == "200" ]; then
      echo -e "${GREEN}✓ Lambda invocation successful (status: $STATUS_CODE)${NC}"
    else
      echo -e "${YELLOW}⚠ Lambda invocation returned status: $STATUS_CODE${NC}"
      echo "Response: $RESPONSE"
    fi
  else
    echo -e "${YELLOW}⚠ Could not parse Lambda response${NC}"
    echo "Response: $RESPONSE"
  fi
  rm -f /tmp/lambda-response.json
else
  echo -e "${YELLOW}⚠ Could not read Lambda response file${NC}"
fi

echo ""

# Check CloudWatch Logs
echo "Checking CloudWatch Logs..."
LOG_GROUP="/aws/lambda/$FUNCTION_NAME"
LOG_GROUPS=$(aws logs describe-log-groups \
  --log-group-name-prefix "$LOG_GROUP" \
  --region "$REGION" \
  --query 'logGroups[?logGroupName==`'"$LOG_GROUP"'`].logGroupName' \
  --output text 2>/dev/null)

if [ -n "$LOG_GROUPS" ]; then
  echo -e "${GREEN}✓ CloudWatch Log Group exists: $LOG_GROUP${NC}"
  
  # Get recent log streams
  RECENT_LOGS=$(aws logs tail "$LOG_GROUP" \
    --region "$REGION" \
    --since 5m \
    --format short 2>/dev/null | head -20)
  
  if [ -n "$RECENT_LOGS" ]; then
    echo "  Recent log entries:"
    echo "$RECENT_LOGS" | sed 's/^/    /'
  else
    echo "  No recent log entries (function may not have been invoked recently)"
  fi
else
  echo -e "${YELLOW}⚠ CloudWatch Log Group not found (may be created on first invocation)${NC}"
fi

echo ""
echo -e "${GREEN}✓ Deployment verification complete!${NC}"

