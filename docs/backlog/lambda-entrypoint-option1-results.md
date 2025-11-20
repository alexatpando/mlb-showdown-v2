# Lambda Entrypoint - Option 1 Results (Delete/Recreate)

**Date**: January 20, 2025  
**Approach**: Option 1 - Delete and Recreate Stack  
**Status**: ❌ Failed - Still getting Runtime.InvalidEntrypoint after recreation

## Actions Taken

### 1. Deleted Stack
- ✅ Stack `mlb-showdown-backend` deleted successfully
- ✅ Waited for deletion to complete

### 2. Rebuilt and Redeployed
- ✅ Rebuilt SAM template with `sam build --use-container`
- ✅ Packaged template with ImageConfig.Command specified
- ✅ Created fresh stack with CloudFormation

### 3. Result
- ❌ **Same error**: `Runtime.InvalidEntrypoint - ProcessSpawnFailed`
- ❌ ImageUri and ImageConfig still show as `null` in Lambda function
- ✅ Stack created successfully
- ✅ Lambda function exists and is Active

## Tested Variations

### Variation 1: With ImageConfig in SAM Template
- ImageConfig.Command specified in `backend.yaml`
- Result: ImageConfig still null, function fails

### Variation 2: Without ImageConfig in SAM Template  
- Removed ImageConfig from `backend.yaml`
- Relied only on Dockerfile CMD: `["handlers.router.lambda_handler"]`
- Result: **Same error** - function still fails

## Key Findings

1. **Local Testing Works**: ✅ `sam local invoke` executes successfully
   - Handler is found and executed
   - Container image is correct
   - Dockerfile CMD works in local environment

2. **Container Image is Correct**: ✅
   - CMD: `["handlers.router.lambda_handler"]`
   - Entrypoint: `[/lambda-entrypoint.sh]`
   - Image exists in ECR with correct configuration
   - Verified with `docker inspect`

3. **Lambda Function Configuration**: ❌
   - PackageType: `Image` ✅
   - Code.ImageUri: `null` ❌ (should have ECR URI)
   - ImageConfig: `null` ❌ (should have Command or use Dockerfile CMD)
   - State: `Active` ✅
   - LastUpdateStatus: `Successful` ✅

4. **Error Persists**: ❌
   - `Runtime.InvalidEntrypoint - ProcessSpawnFailed`
   - Happens regardless of ImageConfig in template
   - Happens even when relying on Dockerfile CMD

## Hypothesis

Since local testing works but deployed Lambda fails with the same error even after:
- Recreating the stack
- With and without ImageConfig
- With Dockerfile CMD (which works locally)

The issue might be:

1. **Lambda Service Issue**: Lambda container execution environment differs from local in a way that breaks the entrypoint
2. **Image Manifest Issue**: The ECR image manifest might have an issue that only affects Lambda execution
3. **Architecture Mismatch**: Even though we build for `linux/amd64`, there might be a subtle architecture issue
4. **Lambda Runtime Interface Issue**: The Lambda runtime interface might not be finding/executing the handler correctly

## Comparison: Local vs Deployed

| Aspect | Local (`sam local invoke`) | Deployed Lambda |
|--------|---------------------------|-----------------|
| Container image | ✅ Works | ❌ Fails |
| Dockerfile CMD | ✅ Executes | ❌ Not executed |
| Handler found | ✅ Yes | ❌ No |
| Entrypoint script | ✅ Works | ❌ Fails |
| Error | ✅ None | ❌ Runtime.InvalidEntrypoint |

## Next Steps / Recommendations

Since all standard approaches have failed:

1. **Investigate Lambda Container Image Requirements**
   - Check AWS documentation for exact requirements
   - Verify image manifest format
   - Check if there are any Lambda-specific requirements we're missing

2. **Try Different Base Image**
   - Test with a different Lambda base image version
   - Check if Python 3.12 base image has known issues

3. **Simplify Handler Structure**
   - Try moving handler to root level (`app.py` with `handler.lambda_handler`)
   - Test if the nested `handlers.router.lambda_handler` path is causing issues

4. **Check ECR Image Permissions**
   - Verify Lambda execution role has permission to pull from ECR
   - Check if image is publicly accessible or needs private access

5. **Review AWS Service Health**
   - Check for known Lambda container image issues
   - Verify region-specific issues

6. **Alternative Approach**
   - Consider using Lambda Layers for dependencies
   - Use zip-based deployment if possible
   - Or use a different deployment method (Terraform, CDK, etc.)

## Critical Question

**Why does `sam local invoke` work but deployed Lambda fails with identical container image?**

This suggests the issue is not with the container image itself, but with how Lambda service executes it vs how SAM local runtime executes it.


