# MLB Showdown Lambda Deployment Guide

## Overview

This guide covers deploying the MLB Showdown backend Lambda function using AWS SAM (Serverless Application Model). The Lambda function is deployed as a container image to support the `psycopg` PostgreSQL driver, which exceeds the 50MB Lambda deployment package limit.

## Architecture

- **Lambda Function**: Container-based (PackageType: Image)
- **Base Image**: `public.ecr.aws/lambda/python:3.12`
- **Architecture**: x86_64 (required for Lambda)
- **Handler**: `handlers.router.lambda_handler`
- **ECR Repository**: `471112678468.dkr.ecr.us-east-1.amazonaws.com/mlb-showdown-cards`

## Prerequisites

1. **AWS CLI** configured with appropriate credentials
2. **AWS SAM CLI** (v1.120.0 or later)
3. **Docker** (for building container images)
4. **Python 3.12** (for local development)

## Configuration Files

### 1. SAM Template (`backend.yaml`)
- Defines Lambda function, API Gateway, and custom domain
- Uses container-based deployment (PackageType: Image)
- ImageConfig.Command specifies the handler path

### 2. SAM Config (`samconfig.yaml`)
- Environment-specific deployment parameters
- ECR repository configuration
- Stack name and region settings

### 3. Dockerfile (`backend/serverless/functions/Dockerfile`)
- Based on AWS Lambda Python 3.12 base image
- Platform set to linux/amd64 (Lambda requirement)
- Installs dependencies and copies handler code

## Deployment Methods

### Method 1: Automated Deployment (GitHub Actions)

**Recommended for production deployments**

The GitHub Actions workflow (`.github/workflows/deploy-lambda.yml`) automatically deploys on push to `main` branch when changes are detected in:
- `backend/serverless/**`
- `infrastructure/sam/**`
- `.github/workflows/deploy-lambda.yml`

**How it works:**
1. Checks out code on x86_64 runner (Ubuntu)
2. Builds container image using SAM
3. Deploys to AWS (SAM handles ECR push automatically)
4. Verifies deployment success

**Manual trigger:**
```bash
# Trigger workflow manually from GitHub Actions UI
# Or push changes to main branch
```

### Method 2: Local Deployment Script

**Recommended for development and testing**

Use the provided deployment script:

```bash
cd infrastructure/sam
./deploy.sh
```

The script:
1. Validates configuration
2. Builds the SAM application
3. Deploys to AWS
4. Verifies deployment

### Method 3: Manual SAM Commands

**For advanced users who want full control**

```bash
cd infrastructure/sam

# Step 1: Build
sam build --config-env backend

# Step 2: Deploy (includes ECR push)
sam deploy --config-env backend --no-confirm-changeset
```

## Local Testing

### Testing with SAM Local

**Note**: Local testing may fail on ARM64 Macs due to platform mismatch. The container image is built for linux/amd64 (Lambda requirement), which can cause issues on Apple Silicon.

If you have an x86_64 machine or Docker with proper emulation:

```bash
cd infrastructure/sam

# Build first
sam build --config-env backend

# Test specific endpoint
sam local invoke CardsFunction -e test-events/products-event.json

# Test cards endpoint
sam local invoke CardsFunction -e test-events/cards-event.json
```

### Testing Handler Locally

Test the handler import without Docker:

```bash
cd backend/serverless/functions
python3 -c "from handlers.router import lambda_handler; print('✅ Handler import works')"
```

## Troubleshooting

### Issue 1: ImageConfig Not Applied

**Symptoms:**
- Lambda function shows `ImageConfig: null`
- `Runtime.InvalidEntrypoint` error
- API returns 500 Internal Server Error

**Solution:**
The improved deployment process fixes this by:
1. Using `sam deploy` directly (not separate package step)
2. Letting SAM handle the complete workflow
3. Ensuring ImageConfig is applied during deployment

**Verify fix:**
```bash
FUNCTION_NAME=$(aws cloudformation describe-stack-resources \
  --stack-name mlb-showdown-backend \
  --region us-east-1 \
  --query "StackResources[?ResourceType=='AWS::Lambda::Function'].PhysicalResourceId" \
  --output text)

aws lambda get-function-configuration \
  --function-name "$FUNCTION_NAME" \
  --region us-east-1 \
  --query '{ImageUri:Code.ImageUri,ImageCommand:ImageConfig.Command}'
```

Should show:
- `ImageUri`: ECR image URI
- `ImageCommand`: `["handlers.router.lambda_handler"]`

### Issue 2: Build Fails on ARM64 Mac

**Symptoms:**
- `failed to get destination image` error
- Platform mismatch warnings

**Solution:**
This is expected on Apple Silicon. The build will work correctly on:
- GitHub Actions (x86_64 runner)
- x86_64 Linux machines
- Docker with proper BuildKit configuration

**Workaround:**
Skip local building and rely on GitHub Actions for deployment.

### Issue 3: Handler Import Errors

**Symptoms:**
- Lambda logs show import errors
- Module not found errors

**Solution:**
1. Verify handler path in Dockerfile CMD: `handlers.router.lambda_handler`
2. Verify ImageConfig.Command in backend.yaml matches
3. Ensure all handler files are copied to container: `COPY . .`

### Issue 4: Database Connection Errors

**Symptoms:**
- Lambda can connect but queries fail
- Timeout errors

**Solution:**
1. Verify DB_SECRET_ARN environment variable is set
2. Ensure Lambda has IAM permissions for Secrets Manager
3. Check RDS security group allows Lambda's IP range
4. Verify RDS is publicly accessible (since Lambda is not in VPC)

## Verification Steps

After deployment, verify everything works:

### 1. Check Lambda Configuration
```bash
FUNCTION_NAME=$(aws cloudformation describe-stack-resources \
  --stack-name mlb-showdown-backend \
  --region us-east-1 \
  --query "StackResources[?ResourceType=='AWS::Lambda::Function'].PhysicalResourceId" \
  --output text)

aws lambda get-function-configuration \
  --function-name "$FUNCTION_NAME" \
  --region us-east-1 \
  --query '{PackageType:PackageType,ImageUri:Code.ImageUri,ImageCommand:ImageConfig.Command[0],State:State}' \
  --output table
```

Expected output:
- PackageType: `Image`
- ImageUri: `471112678468.dkr.ecr.us-east-1.amazonaws.com/mlb-showdown-cards:cardsfunction-xxxxx-latest`
- ImageCommand: `handlers.router.lambda_handler`
- State: `Active`

### 2. Test API Endpoints
```bash
# Test products endpoint
curl 'https://mlb-api.pando.codes/products?year=2024'

# Test cards endpoint
curl 'https://mlb-api.pando.codes/cards?year=2024&limit=10'

# Test filter options
curl 'https://mlb-api.pando.codes/filter-options/years'
```

### 3. Check CloudWatch Logs
```bash
aws logs tail /aws/lambda/$FUNCTION_NAME --follow
```

Look for:
- Handler execution logs
- No entrypoint errors
- Successful database connections

### 4. Invoke Lambda Directly
```bash
aws lambda invoke \
  --function-name "$FUNCTION_NAME" \
  --region us-east-1 \
  --payload '{"rawPath":"/products","queryStringParameters":{"year":"2024"},"requestContext":{"http":{"method":"GET"}}}' \
  response.json

cat response.json | jq .
```

## Key Improvements Made

This improved Lambda implementation resolves previous deployment issues:

### 1. **Simplified Workflow**
- **Before**: Separate `sam build`, `sam package`, `sam deploy` steps
- **After**: Combined `sam build` + `sam deploy` workflow
- **Benefit**: SAM handles ECR push and ImageConfig correctly

### 2. **Configuration Management**
- **Before**: Multiple conflicting packaged templates (15+ files)
- **After**: Single source of truth (backend.yaml), packaged files ignored
- **Benefit**: No configuration drift or confusion

### 3. **Proper ImageConfig Application**
- **Before**: ImageConfig showed as `null` in deployed Lambda
- **After**: ImageConfig correctly applied during deployment
- **Benefit**: Handler properly configured, no entrypoint errors

### 4. **GitHub Actions Optimization**
- **Before**: Three separate steps with artifact passing
- **After**: Single build+deploy step
- **Benefit**: Faster deployments, fewer edge cases

### 5. **Documentation & Testing**
- **Before**: Scattered documentation in backlog/
- **After**: Comprehensive deployment guide + test events
- **Benefit**: Easier onboarding and troubleshooting

## Environment Variables

The Lambda function uses these environment variables:

- `DB_SECRET_ARN`: ARN of Secrets Manager secret containing PostgreSQL credentials
- `ENVIRONMENT`: (Optional) Set to "prod" or "production" for production mode

## Stack Outputs

After deployment, the stack provides these outputs:

- `ApiEndpoint`: Custom domain URL (https://mlb-api.pando.codes)
- `ApiGatewayEndpoint`: Auto-generated API Gateway URL
- `ApiDomainRegionalName`: Regional domain name for DNS configuration
- `ApiDomainRegionalHostedZoneId`: Hosted zone ID for DNS configuration

## Rollback Procedure

If deployment fails or causes issues:

```bash
# Option 1: Rollback CloudFormation stack
aws cloudformation cancel-update-stack \
  --stack-name mlb-showdown-backend \
  --region us-east-1

# Option 2: Deploy previous version
git checkout <previous-commit>
cd infrastructure/sam
./deploy.sh

# Option 3: Delete and recreate (last resort)
aws cloudformation delete-stack \
  --stack-name mlb-showdown-backend \
  --region us-east-1

# Wait for deletion, then redeploy
./deploy.sh
```

## Best Practices

1. **Always test in GitHub Actions first**: Local builds may fail on ARM64 Macs
2. **Use the deployment script**: It includes validation and verification
3. **Monitor CloudWatch logs**: During and after deployment
4. **Verify ImageConfig**: After every deployment
5. **Keep dependencies minimal**: Smaller images deploy faster
6. **Use semantic commits**: For GitHub Actions automation

## Support

For issues or questions:
1. Check CloudWatch logs first
2. Verify Lambda configuration
3. Review this troubleshooting guide
4. Check GitHub Actions workflow logs
5. Review commit history for recent changes

## Additional Resources

- [AWS SAM Documentation](https://docs.aws.amazon.com/serverless-application-model/)
- [Lambda Container Images](https://docs.aws.amazon.com/lambda/latest/dg/images-create.html)
- [AWS Lambda Python Runtime](https://docs.aws.amazon.com/lambda/latest/dg/python-handler.html)
- [Troubleshooting Lambda Container Images](https://docs.aws.amazon.com/lambda/latest/dg/images-troubleshooting.html)
