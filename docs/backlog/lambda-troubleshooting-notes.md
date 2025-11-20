# Lambda Error Troubleshooting Notes

**Date**: January 2025  
**Status**: In Progress - Log Group Not Created Yet

## Current Situation

1. **Lambda Function**: `mlb-showdown-backend-CardsFunction-yN1GiQeqnGNf`
2. **VPC Configuration**: Successfully removed (`VpcConfig: null` ✅)
3. **Stack Status**: `UPDATE_COMPLETE` ✅
4. **API Response**: `{"message":"Internal Server Error"}`
5. **Log Group**: Not created yet for current function

## Issue Analysis

### Function Configuration
- **Name**: `mlb-showdown-backend-CardsFunction-yN1GiQeqnGNf`
- **VPC Config**: `null` (removed successfully)
- **Role**: `mlb-showdown-backend-CardsFunctionRole-2JQInyC95N2d`
- **Permissions**: Has `AWSLambdaBasicExecutionRole` (CloudWatch Logs access)
- **Runtime**: Container image (Python 3.12)
- **Timeout**: 30 seconds
- **Memory**: 256 MB
- **Last Modified**: 2025-11-19T20:54:30
- **Last Update Status**: Successful

### Log Groups Found
- Old function: `/aws/lambda/mlb-showdown-backend-CardsFunction-WUMVdVNHsfDO` (has stored bytes: 75185)
- Current function: **No log group created yet**

### Possible Causes

1. **Lambda Not Invoking**: Function might not be receiving requests
2. **Cold Start Error**: Error during initialization before logs are created
3. **Container Image Issue**: Container might be failing to start
4. **Secrets Manager Access**: Lambda might not be able to access Secrets Manager
5. **Database Connection**: Lambda might not be able to connect to RDS
6. **Permission Issue**: Lambda execution role might be missing permissions

## Next Steps for Troubleshooting

### 1. Check Lambda Function State
```bash
aws lambda get-function --function-name mlb-showdown-backend-CardsFunction-yN1GiQeqnGNf --region us-east-1 --query 'Configuration.[State,StateReason,StateReasonCode]'
```

### 2. Test Lambda Invocation Directly
```bash
# Create a test event
echo '{"rawPath":"/products","requestContext":{"http":{"method":"GET"}}}' > /tmp/test-event.json

# Invoke Lambda
aws lambda invoke \
  --function-name mlb-showdown-backend-CardsFunction-yN1GiQeqnGNf \
  --region us-east-1 \
  --payload file:///tmp/test-event.json \
  /tmp/lambda-response.json

# Check response
cat /tmp/lambda-response.json
```

### 3. Check IAM Role Permissions
- Verify Secrets Manager permissions
- Verify VPC permissions (if any) removed
- Verify CloudWatch Logs permissions

### 4. Check Container Image
- Verify image exists in ECR
- Verify image URI in CloudFormation stack
- Test container locally if possible

### 5. Check RDS Security Group
- Verify `0.0.0.0/0:5432` rule is active
- Test database connectivity from outside VPC

### 6. Check API Gateway Configuration
- Verify API Gateway routes are correct
- Check API Gateway logs if enabled
- Verify Lambda integration configuration

### 7. Enable Enhanced Monitoring
- Enable X-Ray tracing (already enabled)
- Check X-Ray traces for errors
- Enable API Gateway access logs

## Commands to Run

### Check Function Configuration
```bash
aws lambda get-function-configuration \
  --function-name mlb-showdown-backend-CardsFunction-yN1GiQeqnGNf \
  --region us-east-1 \
  --query '[FunctionName,VpcConfig,Role,LastUpdateStatus,State]'
```

### Check IAM Role Permissions
```bash
aws iam list-attached-role-policies \
  --role-name mlb-showdown-backend-CardsFunctionRole-2JQInyC95N2d \
  --region us-east-1

aws iam list-role-policies \
  --role-name mlb-showdown-backend-CardsFunctionRole-2JQInyC95N2d \
  --region us-east-1
```

### Test Database Connection
```bash
# From outside VPC, test RDS connection
psql -h card-scraper-postgres.c1e88awu02ir.us-east-1.rds.amazonaws.com \
  -U scraper_admin \
  -d card_scraper \
  -c "SELECT 1;"
```

### Check API Gateway Integration
```bash
aws apigatewayv2 get-integrations \
  --api-id qkdayes6ga \
  --region us-east-1

aws apigatewayv2 get-integration \
  --api-id qkdayes6ga \
  --integration-id <integration-id> \
  --region us-east-1
```

## Likely Root Causes

1. **Database Connection Failure**: Lambda can't connect to RDS
   - Security group not allowing connections
   - Wrong RDS endpoint in Secrets Manager
   - Network connectivity issue

2. **Secrets Manager Access Failure**: Lambda can't read secret
   - IAM permissions missing
   - Secret doesn't exist
   - Wrong secret ARN

3. **Container Startup Failure**: Container fails to start
   - Missing dependencies
   - Environment variables missing
   - Handler not found

4. **Code Error**: Python code has an error
   - Import errors
   - Database connection error
   - Missing environment variables

## Recommended Actions

1. **Wait for Log Group**: Sometimes log groups take time to create
   - Wait 5-10 minutes
   - Make multiple API calls
   - Check CloudWatch Logs console

2. **Test Lambda Directly**: Invoke function directly to see error
   - Use `aws lambda invoke` command
   - Check response and error message

3. **Check CloudWatch Console**: Use AWS Console to check logs
   - Navigate to CloudWatch → Logs
   - Look for new log groups
   - Check for any errors

4. **Verify Network**: Test RDS connectivity
   - Test from local machine
   - Verify security group rules
   - Check RDS endpoint

5. **Review Code**: Check Lambda handler code
   - Verify imports
   - Check database connection code
   - Verify environment variables

