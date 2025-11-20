# Lambda Entrypoint Issue - Current Status

**Date**: January 20, 2025  
**Status**: ⚠️ Container works locally, but deployed version fails

## ✅ What's Working

1. **Local Testing**: ✅ **PASSING**
   ```bash
   sam local invoke CardsFunction
   # Handler executes successfully
   # Returns proper responses
   ```

2. **Container Image**: ✅ **VALID**
   - Builds successfully
   - Handler imports correctly
   - Dockerfile CMD is correct: `["handlers.router.lambda_handler"]`

3. **SAM Template**: ✅ **CORRECT**
   - ImageConfig.Command is specified
   - PackageType: Image is set

## ❌ What's Failing

1. **Deployed Lambda Configuration**: ❌ **ImageConfig/ImageUri are null**
   ```json
   {
     "PackageType": "Image",
     "ImageUri": null,      // Should be ECR URI
     "ImageConfig": null,   // Should have Command
     "Handler": null
   }
   ```

2. **Lambda Function Execution**: ❌ **Runtime.InvalidEntrypoint**
   - Error: `ProcessSpawnFailed`
   - Handler cannot be spawned
   - All API calls return Internal Server Error

## Root Cause

**Hypothesis**: CloudFormation is not applying ImageConfig/ImageUri during stack updates. This is a known issue with container-based Lambda functions - they sometimes need to be recreated rather than updated.

## Evidence

1. ✅ Local test works perfectly (proves container is correct)
2. ✅ Packaged template has correct ImageUri and ImageConfig
3. ❌ Deployed Lambda shows null for both
4. ❌ Manual `aws lambda update-function-configuration --image-config` returns empty object

## Next Steps

### Option 1: Delete and Recreate Lambda Function (Recommended)

Since container images often need fresh deployment:

```bash
# 1. Delete just the Lambda function (not entire stack)
aws cloudformation update-stack \
  --stack-name mlb-showdown-backend \
  --template-body file://packaged-sam-final.yaml \
  --use-previous-template \
  --capabilities CAPABILITY_IAM CAPABILITY_AUTO_EXPAND \
  --parameters ParameterKey=DbSecretArn,UsePreviousValue=true \
  ParameterKey=CertificateArn,UsePreviousValue=true \
  ParameterKey=DomainName,UsePreviousValue=true \
  ParameterKey=HostedZoneId,UsePreviousValue=true \
  ParameterKey=Region,UsePreviousValue=true

# 2. Or delete entire stack and redeploy
aws cloudformation delete-stack --stack-name mlb-showdown-backend --region us-east-1
# Wait for deletion...
sam build --template backend.yaml --use-container
sam package --template .aws-sam/build/template.yaml --image-repositories CardsFunction=471112678468.dkr.ecr.us-east-1.amazonaws.com/mlb-showdown-cards --output-template-file packaged.yaml --resolve-s3
sam deploy --template-file packaged.yaml --stack-name mlb-showdown-backend --capabilities CAPABILITY_IAM CAPABILITY_AUTO_EXPAND --parameter-overrides DbSecretArn=arn:aws:secretsmanager:us-east-1:471112678468:secret:card-scraper/postgres-g5RY7f CertificateArn=arn:aws:acm:us-east-1:471112678468:certificate/3aa86f40-8088-4585-a7aa-f8541c71eddc
```

### Option 2: Update Function Code Directly (Quick Fix)

Bypass CloudFormation and update directly:

```bash
# Get latest image from ECR
LATEST_IMAGE=$(aws ecr describe-images \
  --repository-name mlb-showdown-cards \
  --region us-east-1 \
  --query 'sort_by(imageDetails,&imagePushedAt)[-1].imageTags[0]' \
  --output text)

IMAGE_URI="471112678468.dkr.ecr.us-east-1.amazonaws.com/mlb-showdown-cards:${LATEST_IMAGE}"

# Update function code
aws lambda update-function-code \
  --function-name mlb-showdown-backend-CardsFunction-yN1GiQeqnGNf \
  --image-uri "$IMAGE_URI" \
  --region us-east-1

# Update function configuration
aws lambda update-function-configuration \
  --function-name mlb-showdown-backend-CardsFunction-yN1GiQeqnGNf \
  --image-config '{"Command":["handlers.router.lambda_handler"]}' \
  --region us-east-1
```

### Option 3: Use SAM Deploy (Full Workflow)

Ensure SAM handles everything:

```bash
cd infrastructure/sam
sam build --template backend.yaml --use-container
sam deploy --config-env backend
# This should handle ECR push and ImageConfig correctly
```

## Verification Steps

After fixing, verify:

1. **Lambda Configuration**:
   ```bash
   aws lambda get-function-configuration \
     --function-name mlb-showdown-backend-CardsFunction-yN1GiQeqnGNf \
     --query '[Code.ImageUri,ImageConfig]'
   ```
   Should show: ECR URI and `{"Command": ["handlers.router.lambda_handler"]}`

2. **Test API**:
   ```bash
   curl "https://mlb-api.pando.codes/products?year=2024"
   ```

3. **Check Logs**:
   ```bash
   aws logs tail /aws/lambda/mlb-showdown-backend-CardsFunction-yN1GiQeqnGNf --follow
   ```

## Key Finding

**✅ The container image is 100% correct** - local testing proves this.  
**❌ The deployment configuration is not being applied** - this is a CloudFormation/SAM deployment issue, not a code issue.

## Recommendation

Use **Option 2** (direct AWS CLI update) as a quick fix to verify it works, then investigate why CloudFormation isn't applying the configuration during stack updates.


