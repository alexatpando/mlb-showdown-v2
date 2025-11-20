#!/bin/bash
set -e

# MLB Showdown Backend - Deployment Script
# This script builds and deploys the Lambda container function

echo "=========================================="
echo "MLB Showdown Backend Deployment"
echo "=========================================="
echo ""

# Configuration
REGION="us-east-1"
STACK_NAME="mlb-showdown-backend"
SAM_CONFIG_ENV="backend"

# Check if we're in the correct directory
if [ ! -f "backend.yaml" ]; then
    echo "❌ Error: backend.yaml not found"
    echo "Please run this script from the infrastructure/sam directory"
    exit 1
fi

# Check if backend/serverless/functions exists
if [ ! -d "../../backend/serverless/functions" ]; then
    echo "❌ Error: backend/serverless/functions directory not found"
    echo "Expected path: ../../backend/serverless/functions"
    exit 1
fi

echo "✓ Configuration validated"
echo ""

# Step 1: Build
echo "Step 1: Building SAM application..."
echo "----------------------------------------"
sam build --config-env "$SAM_CONFIG_ENV"

if [ ! -d ".aws-sam/build" ]; then
    echo "❌ Error: Build failed - no build directory created"
    exit 1
fi

echo "✓ Build completed successfully"
echo ""

# Step 2: Deploy
echo "Step 2: Deploying to AWS..."
echo "----------------------------------------"
echo "Stack: $STACK_NAME"
echo "Region: $REGION"
echo ""

sam deploy \
    --config-env "$SAM_CONFIG_ENV" \
    --no-confirm-changeset \
    --no-fail-on-empty-changeset

echo ""
echo "✓ Deployment completed successfully"
echo ""

# Step 3: Verify
echo "Step 3: Verifying deployment..."
echo "----------------------------------------"

# Get function name
FUNCTION_NAME=$(aws cloudformation describe-stack-resources \
    --stack-name "$STACK_NAME" \
    --region "$REGION" \
    --query "StackResources[?ResourceType=='AWS::Lambda::Function'].PhysicalResourceId" \
    --output text)

if [ -z "$FUNCTION_NAME" ]; then
    echo "⚠️  Warning: Could not find Lambda function name"
    echo "Stack may still be deploying. Check AWS Console."
    exit 0
fi

echo "Lambda Function: $FUNCTION_NAME"
echo ""

# Check function configuration
echo "Checking Lambda configuration..."
aws lambda get-function-configuration \
    --function-name "$FUNCTION_NAME" \
    --region "$REGION" \
    --query '{PackageType:PackageType,ImageUri:Code.ImageUri,ImageCommand:ImageConfig.Command[0],State:State}' \
    --output table

echo ""
echo "=========================================="
echo "✅ Deployment Complete!"
echo "=========================================="
echo ""
echo "To test the API:"
echo "  curl 'https://mlb-api.pando.codes/products?year=2024'"
echo ""
echo "To view logs:"
echo "  aws logs tail /aws/lambda/$FUNCTION_NAME --follow"
echo ""
