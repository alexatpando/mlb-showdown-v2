# Lambda Entrypoint - Option 2 Results

**Date**: January 20, 2025  
**Approach**: Option 2 - Direct AWS CLI Updates  
**Status**: ❌ Failed - ImageConfig remains null after all update attempts

## Attempts Made

### 1. Update Function Code
```bash
aws lambda update-function-code \
  --function-name mlb-showdown-backend-CardsFunction-yN1GiQeqnGNf \
  --image-uri 471112678468.dkr.ecr.us-east-1.amazonaws.com/mlb-showdown-cards:cardsfunction-690ed7d2af06-latest
```
**Result**: ✅ CodeSha256 updated to match image digest, but ImageUri still shows null

### 2. Update ImageConfig (JSON string)
```bash
aws lambda update-function-configuration \
  --image-config '{"Command":["handlers.router.lambda_handler"]}'
```
**Result**: ❌ Returns "Successful" but ImageConfig remains null

### 3. Update ImageConfig (file)
```bash
aws lambda update-function-configuration \
  --image-config file:///tmp/image-config.json
```
**Result**: ❌ Returns "Successful" but ImageConfig remains null

### 4. Update ImageConfig (CLI parameter format)
```bash
aws lambda update-function-configuration \
  --image-config Command=handlers.router.lambda_handler
```
**Result**: ❌ Still returns null

## Findings

1. **Function code IS updating**: CodeSha256 changes to match image digest ✅
2. **ImageConfig NEVER updates**: Always returns null despite successful update responses ❌
3. **Error persists**: Still getting `Runtime.InvalidEntrypoint - ProcessSpawnFailed` ❌

## Lambda Function Configuration

```json
{
  "FunctionName": "mlb-showdown-backend-CardsFunction-yN1GiQeqnGNf",
  "PackageType": "Image",
  "Code": {
    "ImageUri": null,  // ❌ Should be ECR URI
    "ImageSha256": "690ed7d2af06e8a0062a3a552478e323279999108b809fd33b41b284836dbbd7"  // ✅ Matches ECR digest
  },
  "ImageConfig": null,  // ❌ Should have Command
  "LastUpdateStatus": "Successful"
}
```

**Critical Finding**: `Code.ImageUri` is null even though `CodeSha256` is set and matches the ECR image digest. This suggests Lambda knows about the image but the ImageUri field isn't being populated.

## Hypothesis

The Lambda function may have been created in a broken state where:
1. ImageConfig cannot be set after creation (Lambda bug or limitation)
2. ImageUri field is stuck as null despite image being associated
3. Function needs complete recreation rather than update

## Evidence Supporting Recreation

1. ✅ Local testing works perfectly (proves container is correct)
2. ✅ Container image exists and is correct in ECR
3. ❌ All update attempts fail to set ImageConfig
4. ❌ ImageUri remains null despite CodeSha256 being set
5. ❌ Error persists across all update attempts

## Recommendation

**Proceed with Option 1**: Delete and recreate the Lambda function (or entire stack) to ensure it's created with correct ImageConfig from the start.

This appears to be a Lambda service issue where container-based functions cannot have ImageConfig updated after creation, requiring fresh creation with ImageConfig specified initially.


