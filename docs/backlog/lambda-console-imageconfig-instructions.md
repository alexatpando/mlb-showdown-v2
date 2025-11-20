# Setting ImageConfig via AWS Console

**Date**: January 20, 2025  
**Purpose**: Manual ImageConfig configuration to test if console works where CLI/CloudFormation fails

## Steps to Set ImageConfig in AWS Console

1. **Navigate to Lambda Function**
   - Go to AWS Console → Lambda
   - Open function: `mlb-showdown-backend-CardsFunction-Fb5yztcZruMI`

2. **Access Image Configuration**
   - Click on **Configuration** tab
   - Click on **Image** in the left sidebar
   - Click **Edit** button

3. **Set Image Configuration**
   - **Command**: Enter `handlers.router.lambda_handler`
     - This is the handler path (module.function)
     - Do NOT include brackets or quotes
     - Just the string: `handlers.router.lambda_handler`
   - **ENTRYPOINT**: Leave as default `/lambda-entrypoint.sh`
     - Do NOT override this unless absolutely necessary
     - The base image already has this set correctly

4. **Save Changes**
   - Click **Save**
   - Wait for configuration update to complete

5. **Verify Configuration**
   ```bash
   FUNC=$(aws lambda list-functions --region us-east-1 --query 'Functions[?contains(FunctionName, `mlb-showdown-backend-CardsFunction`)].FunctionName' --output text | head -1)
   aws lambda get-function-configuration --function-name "$FUNC" --region us-east-1 --query '[ImageConfig,Code.ImageUri]' --output json | python3 -m json.tool
   ```
   
   Should show:
   ```json
   [
       {
           "Command": ["handlers.router.lambda_handler"]
       },
       "471112678468.dkr.ecr.us-east-1.amazonaws.com/mlb-showdown-cards:..."
   ]
   ```

6. **Test Function**
   ```bash
   curl -s "https://mlb-api.pando.codes/products?year=2024" | python3 -m json.tool
   ```

## Expected Outcomes

### If Console Works:
✅ **ImageConfig is set successfully**  
✅ **Function executes without Runtime.InvalidEntrypoint**  
→ **Conclusion**: Lambda service issue with programmatic updates (CLI/CloudFormation)  
→ **Solution**: Use console for ImageConfig, or find why CloudFormation doesn't apply it

### If Console Fails:
❌ **Same error or ImageConfig still null**  
→ **Conclusion**: Deeper Lambda service or image configuration issue  
→ **Next**: Investigate image manifest, architecture, or Lambda runtime requirements

## Current Dockerfile Configuration

```dockerfile
FROM public.ecr.aws/lambda/python:3.12

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["handlers.router.lambda_handler"]
```

**Handler Path**: `handlers.router.lambda_handler`
- Module: `handlers.router`
- Function: `lambda_handler`

## Notes

- The base image (`public.ecr.aws/lambda/python:3.12`) has ENTRYPOINT set to `/lambda-entrypoint.sh`
- The entrypoint script expects the handler path as the first argument
- Dockerfile CMD provides: `["handlers.router.lambda_handler"]`
- ImageConfig.Command should override Dockerfile CMD if set

## Verification Commands

After setting in console:

```bash
# Check ImageConfig
aws lambda get-function-configuration \
  --function-name mlb-showdown-backend-CardsFunction-Fb5yztcZruMI \
  --region us-east-1 \
  --query '[ImageConfig,LastUpdateStatus]' \
  --output json

# Test function
aws lambda invoke \
  --function-name mlb-showdown-backend-CardsFunction-Fb5yztcZruMI \
  --region us-east-1 \
  --cli-binary-format raw-in-base64-out \
  --payload '{"rawPath":"/products","queryStringParameters":{"year":"2024"},"requestContext":{"http":{"method":"GET"}}}' \
  response.json

cat response.json | python3 -m json.tool

# Test API
curl -s "https://mlb-api.pando.codes/products?year=2024" | python3 -m json.tool
```


