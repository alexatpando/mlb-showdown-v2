# Lambda Entrypoint Error - Troubleshooting Summary

**Date**: January 2025  
**Error**: `Runtime.InvalidEntrypoint` - `ProcessSpawnFailed`

## Error Found in Logs

```
Error Type: Runtime.InvalidEntrypoint
Error Message: RequestId: ... Error: ProcessSpawnFailed
```

## Root Cause

The Lambda container image cannot start the handler process. For Lambda container images using the Python base image (`public.ecr.aws/lambda/python:3.12`), the handler must be specified correctly in the SAM template `ImageConfig.Command`.

## Solution Applied

1. **Dockerfile**: Kept CMD as `["handlers.router.lambda_handler"]`
2. **SAM Template**: Added `ImageConfig.Command: ["handlers.router.lambda_handler"]`

The handler is now specified in BOTH places:
- Dockerfile CMD (as fallback)
- SAM template ImageConfig.Command (takes precedence)

## Next Steps

After rebuilding and redeploying with the ImageConfig.Command specified, verify:
1. Container image is rebuilt with handler command
2. SAM template includes ImageConfig.Command
3. Stack is updated with new configuration
4. Lambda logs show successful invocation

## Files Modified

- `backend/serverless/functions/Dockerfile` - CMD format
- `infrastructure/sam/backend.yaml` - Added ImageConfig.Command

## Verification

Once deployed, check:
```bash
# Test API
curl https://mlb-api.pando.codes/products

# Check logs
aws logs tail /aws/lambda/mlb-showdown-backend-CardsFunction-yN1GiQeqnGNf --region us-east-1 --since 5m
```

