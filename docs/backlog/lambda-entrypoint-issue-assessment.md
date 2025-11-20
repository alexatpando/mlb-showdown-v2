# Lambda Entrypoint Issue - Comprehensive Assessment

**Date**: January 2025  
**Status**: In Progress - Diagnosing Root Cause  
**Error**: `Runtime.InvalidEntrypoint` - `ProcessSpawnFailed`

## Current Issue Statement

### Primary Problem
The Lambda container function is failing to start with `Runtime.InvalidEntrypoint` - `ProcessSpawnFailed`. Lambda cannot spawn the handler process, even though:
- ✅ The handler module exists in the container
- ✅ The handler can be imported successfully in the container
- ✅ The Dockerfile CMD is set correctly: `["handlers.router.lambda_handler"]`
- ✅ The SAM template specifies `ImageConfig.Command: ["handlers.router.lambda_handler"]`

### Current State

**What's Working:**
- ✅ VPC configuration successfully removed
- ✅ Lambda function deployed without VPC (`VpcConfig: null`)
- ✅ Stack deployment successful (`UPDATE_COMPLETE`)
- ✅ Container image builds successfully
- ✅ Handler code structure is correct
- ✅ Handler can be imported in container (`python3 -c "from handlers.router import lambda_handler"` works)

**What's Failing:**
- ❌ Lambda cannot spawn the handler process (`ProcessSpawnFailed`)
- ❌ ImageConfig shows as `null` in deployed Lambda function (even though specified in SAM template)
- ❌ All API requests return `{"message": "Internal Server Error"}`
- ❌ Lambda logs show only `Runtime.InvalidEntrypoint` errors (no handler execution logs)

### Lambda Function Configuration

```json
{
  "FunctionName": "mlb-showdown-backend-CardsFunction-yN1GiQeqnGNf",
  "PackageType": "Image",
  "ImageUri": null,  // ❌ Should have ECR URI
  "ImageConfig": null,  // ❌ Should have Command
  "Handler": null,  // Expected for container images
  "VpcConfig": {
    "SubnetIds": [],
    "SecurityGroupIds": []  // ✅ Successfully removed VPC
  },
  "LastUpdateStatus": "Successful"
}
```

**Critical Finding**: `ImageUri` and `ImageConfig` are both `null`, suggesting the container image isn't being properly associated with the Lambda function, or the deployment isn't using the container image correctly.

## Constraints and Requirements

### Technical Constraints

1. **Must use container-based Lambda**
   - Required for `psycopg` binary dependency (exceeds 50MB zip limit)
   - Must use `PackageType: Image`
   - Must store image in ECR

2. **Must use AWS SAM**
   - Project uses SAM templates for infrastructure
   - Must follow SAM conventions for container images
   - Must use `sam build` and `sam deploy` workflow

3. **Python 3.12 base image**
   - Using `public.ecr.aws/lambda/python:3.12`
   - Handler must be Python-compatible
   - Must support psycopg3 (`psycopg[binary,pool]>=3.1.8`)

4. **Handler path structure**
   - Handler file: `backend/serverless/functions/handlers/router.py`
   - Handler function: `lambda_handler(event, context)`
   - Handler path: `handlers.router.lambda_handler`
   - Cannot easily change (would require refactoring)

5. **No VPC configuration**
   - Lambda must run outside VPC (for cost savings)
   - Must access RDS via public endpoint
   - Must access Secrets Manager via public API

### Deployment Constraints

1. **Architecture mismatch**
   - Local machine: ARM64 (Apple Silicon)
   - Lambda requirement: x86_64
   - Must build for correct platform (`--platform linux/amd64`)

2. **SAM build process**
   - Uses `sam build --use-container` for cross-platform builds
   - SAM packages template and pushes to ECR automatically
   - Must ensure correct image URI in packaged template

3. **ECR repository**
   - Repository: `471112678468.dkr.ecr.us-east-1.amazonaws.com/mlb-showdown-cards`
   - Images tagged with: `cardsfunction-<hash>-latest`
   - Must ensure image is pushed before deployment

## Root Cause Analysis

### Hypothesis 1: ImageConfig Not Being Applied ❌ (Most Likely)

**Evidence:**
- ImageConfig shows as `null` in Lambda function configuration
- Even when specified in SAM template, it doesn't appear in deployed function
- Manual `aws lambda update-function-configuration --image-config` returns empty object `{}`

**Possible Causes:**
- CloudFormation/SAM transform issue - ImageConfig might not be passed correctly
- ImageConfig format incorrect for container images
- Lambda function might need to be recreated (not just updated) for container image changes

### Hypothesis 2: Container Image Format Issue

**Evidence:**
- Image builds successfully
- Handler imports work in container
- Entrypoint script exists: `/lambda-entrypoint.sh`
- Docker CMD is set: `["handlers.router.lambda_handler"]`

**Possible Causes:**
- Architecture mismatch in deployed image (x86_64 vs ARM64)
- Image manifest format incompatible with Lambda
- Missing or incorrect entrypoint in container

### Hypothesis 3: Handler Path/Import Issue

**Evidence:**
- Handler imports work when tested: `python3 -c "from handlers.router import lambda_handler"` ✅
- Handler file exists: `handlers/router.py` ✅
- Handler function exists: `def lambda_handler(event, context)` ✅

**Unlikely but possible:**
- Lambda runtime can't find handler module at runtime
- PYTHONPATH issue in Lambda environment
- Import errors not shown in logs (fails before logging)

### Hypothesis 4: Lambda Function Update Issue

**Evidence:**
- Function shows `LastUpdateStatus: Successful`
- But `ImageUri` and `ImageConfig` are `null`
- Previous deployments may have cached old configuration

**Possible Solution:**
- Delete and recreate Lambda function (via CloudFormation)
- Or force Lambda to update container image

## If Starting From Scratch - Recommended Approach

### Phase 1: Validate Container Image Locally

**Before deploying**, validate everything works locally:

1. **Build and test container locally**:
   ```bash
   cd backend/serverless/functions
   docker build --platform linux/amd64 -t mlb-showdown-handler:test .
   docker run --rm mlb-showdown-handler:test \
     python3 -c "from handlers.router import lambda_handler; print('✅ Handler import works')"
   ```

2. **Test with SAM Local**:
   ```bash
   cd infrastructure/sam
   sam build --template backend.yaml --use-container
   sam local invoke CardsFunction --event test-event.json
   ```
   This validates the entire stack works before deploying to AWS.

3. **Verify entrypoint manually**:
   ```bash
   docker run --rm --entrypoint /lambda-entrypoint.sh mlb-showdown-handler:test handlers.router.lambda_handler
   ```

### Phase 2: Simplify SAM Template

**Minimal working template** for container Lambda:

```yaml
CardsFunction:
  Type: AWS::Serverless::Function
  Properties:
    PackageType: Image
    # Don't specify ImageConfig.Command - let Dockerfile CMD handle it
    # ImageConfig:
    #   Command: ["handlers.router.lambda_handler"]
  Metadata:
    Dockerfile: Dockerfile
    DockerContext: ../../backend/serverless/functions
```

**Or, if ImageConfig is needed:**

```yaml
CardsFunction:
  Type: AWS::Serverless::Function
  Properties:
    PackageType: Image
    ImageConfig:
      Command:
        - handlers.router.lambda_handler
  Metadata:
    Dockerfile: Dockerfile
    DockerContext: ../../backend/serverless/functions
```

### Phase 3: Use Standard SAM Deploy Workflow

**Deploy using SAM CLI (not manual CloudFormation)**:

```bash
# 1. Build
cd infrastructure/sam
sam build --template backend.yaml --use-container

# 2. Deploy (SAM handles ECR push and ImageConfig correctly)
sam deploy --config-env backend

# 3. Verify
aws lambda get-function-configuration \
  --function-name mlb-showdown-backend-CardsFunction-XXX \
  --query '[ImageConfig,Code.ImageUri]'
```

**Why this is better:**
- SAM CLI handles ECR push correctly
- SAM CLI ensures ImageConfig is formatted correctly
- SAM CLI validates the template before deploying
- SAM CLI handles image URI resolution automatically

### Phase 4: Verify Deployment Step-by-Step

After deployment, verify each component:

1. **Lambda Function**:
   ```bash
   aws lambda get-function-configuration \
     --function-name <function-name> \
     --query '[PackageType,Code.ImageUri,ImageConfig]'
   ```
   Should show: `Image`, `<ecr-uri>`, `{"Command": ["handlers.router.lambda_handler"]}`

2. **ECR Image**:
   ```bash
   aws ecr describe-images \
     --repository-name mlb-showdown-cards \
     --query 'imageDetails[0].[imageTags,imageDigest]'
   ```

3. **Lambda Logs**:
   ```bash
   aws logs tail /aws/lambda/<function-name> --follow
   ```

4. **Test Invocation**:
   ```bash
   aws lambda invoke \
     --function-name <function-name> \
     --payload '{"rawPath":"/products","requestContext":{"http":{"method":"GET"}}}' \
     response.json
   ```

## Recommended Next Steps

### Option A: Fix Current Deployment (Quick)

1. **Force Lambda function update**:
   ```bash
   # Update function configuration directly
   aws lambda update-function-configuration \
     --function-name mlb-showdown-backend-CardsFunction-yN1GiQeqnGNf \
     --image-config '{"Command":["handlers.router.lambda_handler"]}' \
     --region us-east-1
   ```

2. **Update function code (force new container image)**:
   ```bash
   # Push latest image
   aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin 471112678468.dkr.ecr.us-east-1.amazonaws.com
   docker tag cardsfunction:latest 471112678468.dkr.ecr.us-east-1.amazonaws.com/mlb-showdown-cards:latest
   docker push 471112678468.dkr.ecr.us-east-1.amazonaws.com/mlb-showdown-cards:latest
   
   # Update function
   aws lambda update-function-code \
     --function-name mlb-showdown-backend-CardsFunction-yN1GiQeqnGNf \
     --image-uri 471112678468.dkr.ecr.us-east-1.amazonaws.com/mlb-showdown-cards:latest \
     --region us-east-1
   ```

### Option B: Clean Redeploy (Recommended)

1. **Delete current stack** (or just Lambda function):
   ```bash
   aws cloudformation delete-stack \
     --stack-name mlb-showdown-backend \
     --region us-east-1
   ```

2. **Rebuild and redeploy with SAM**:
   ```bash
   cd infrastructure/sam
   sam build --template backend.yaml --use-container
   sam deploy --config-env backend --guided  # First time to set up
   sam deploy --config-env backend  # Subsequent deployments
   ```

3. **Verify deployment**:
   - Check ImageConfig is set correctly
   - Test Lambda invocation
   - Check CloudWatch logs

### Option C: Alternative Architecture (If Container Issues Persist)

If container images continue to fail, consider:

1. **Lambda Layers** (if psycopg can fit):
   - Package psycopg in Lambda Layer
   - Use zip-based deployment
   - Simpler, but may exceed 50MB limit

2. **Lambda Function URL with FastAPI** (alternative approach):
   - Deploy FastAPI app as container Lambda
   - Different handler pattern
   - May require code refactoring

3. **Use RDS Data API** (if supported):
   - Access RDS via HTTP API (no psycopg needed)
   - Simpler deployment
   - Different database access pattern

## Key Lessons Learned

1. **Test locally first**: Always use `sam local invoke` before deploying
2. **Use SAM deploy**: Don't manually use CloudFormation for SAM-managed resources
3. **Verify ImageConfig**: Check that ImageConfig is actually applied after deployment
4. **Architecture matters**: Always build for x86_64 for Lambda (not local ARM64)
5. **Container images are complex**: More moving parts than zip deployments

## Critical Questions to Answer

1. **Why is ImageConfig null?**
   - Is SAM transform not applying it?
   - Is CloudFormation stripping it?
   - Is Lambda API rejecting it?

2. **Why can't Lambda spawn the process?**
   - Is the entrypoint script correct?
   - Is the handler path correct?
   - Is there a permission issue?

3. **Is the container image compatible?**
   - Is it built for the correct architecture?
   - Is the image manifest correct?
   - Does ECR have the right image?

## Diagnostic Commands

```bash
# Check Lambda configuration
aws lambda get-function-configuration \
  --function-name mlb-showdown-backend-CardsFunction-yN1GiQeqnGNf \
  --region us-east-1 \
  --query '[PackageType,Code.ImageUri,ImageConfig,Handler,VpcConfig]'

# Check ECR images
aws ecr describe-images \
  --repository-name mlb-showdown-cards \
  --region us-east-1 \
  --query 'imageDetails[*].[imageTags,imagePushedAt]' \
  --output table

# Check CloudFormation template
aws cloudformation get-template \
  --stack-name mlb-showdown-backend \
  --region us-east-1 \
  --query 'TemplateBody' \
  --output text | grep -A 5 ImageConfig

# Test container locally
docker run --rm --entrypoint /lambda-entrypoint.sh \
  cardsfunction:latest handlers.router.lambda_handler
```

## Recommended Path Forward

**Most likely fix**: The issue is that ImageConfig isn't being applied correctly. 

**Recommended action**:
1. Test container locally with `sam local invoke` to validate it works
2. Use `sam deploy` (not manual CloudFormation) to ensure proper ImageConfig handling
3. If still failing, consider recreating the Lambda function entirely (delete and redeploy stack)
4. As last resort, investigate if there's a known issue with SAM container images + ImageConfig.Command


