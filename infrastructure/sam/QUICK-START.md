# Quick Start Guide - Lambda Deployment

## TL;DR

Deploy the Lambda function in 2 steps:

```bash
cd infrastructure/sam
./deploy.sh
```

Or push to `main` branch and GitHub Actions will deploy automatically.

## Common Commands

### Deploy to AWS
```bash
cd infrastructure/sam
./deploy.sh
```

### Check Deployment Status
```bash
aws cloudformation describe-stacks \
  --stack-name mlb-showdown-backend \
  --region us-east-1 \
  --query 'Stacks[0].StackStatus'
```

### View Lambda Configuration
```bash
# Get function name
FUNCTION_NAME=$(aws cloudformation describe-stack-resources \
  --stack-name mlb-showdown-backend \
  --region us-east-1 \
  --query "StackResources[?ResourceType=='AWS::Lambda::Function'].PhysicalResourceId" \
  --output text)

# Check configuration
aws lambda get-function-configuration \
  --function-name "$FUNCTION_NAME" \
  --region us-east-1
```

### View Logs
```bash
# Get function name first (see above)
aws logs tail /aws/lambda/$FUNCTION_NAME --follow
```

### Test API
```bash
# Products endpoint
curl 'https://mlb-api.pando.codes/products?year=2024'

# Cards endpoint
curl 'https://mlb-api.pando.codes/cards?year=2024&limit=10'

# Filter options
curl 'https://mlb-api.pando.codes/filter-options/years'
```

## Troubleshooting Quick Fixes

### Issue: Deployment fails with "No changes to deploy"
```bash
# Force deployment
cd infrastructure/sam
sam deploy --config-env backend --force-upload
```

### Issue: ImageConfig shows as null
```bash
# Redeploy from scratch
aws cloudformation delete-stack --stack-name mlb-showdown-backend --region us-east-1
# Wait 5 minutes for deletion
cd infrastructure/sam
./deploy.sh
```

### Issue: API returns 500 errors
```bash
# Check logs
FUNCTION_NAME=$(aws cloudformation describe-stack-resources \
  --stack-name mlb-showdown-backend \
  --region us-east-1 \
  --query "StackResources[?ResourceType=='AWS::Lambda::Function'].PhysicalResourceId" \
  --output text)

aws logs tail /aws/lambda/$FUNCTION_NAME --follow
```

### Issue: Handler import errors
```bash
# Verify handler locally
cd backend/serverless/functions
python3 -c "from handlers.router import lambda_handler; print('✅ OK')"
```

## File Structure

```
infrastructure/sam/
├── backend.yaml              # SAM template (main config)
├── samconfig.yaml           # SAM deployment config
├── deploy.sh               # Deployment script
├── DEPLOYMENT.md          # Full deployment guide
├── IMPROVEMENTS.md        # What we fixed
├── QUICK-START.md        # This file
└── test-events/          # Test event files
    ├── products-event.json
    └── cards-event.json

backend/serverless/functions/
├── Dockerfile            # Lambda container config
├── requirements.txt     # Python dependencies
├── handlers/           # Lambda handlers
│   ├── router.py      # Main router
│   ├── products.py
│   ├── cards.py
│   └── ...
└── common/            # Shared code
    ├── postgres.py    # Database connection
    └── ...
```

## Environment Variables

The Lambda function uses:
- `DB_SECRET_ARN` - PostgreSQL credentials in Secrets Manager
- `ENVIRONMENT` - (Optional) "prod" or "production" for production mode

## Important URLs

- **API**: https://mlb-api.pando.codes
- **ECR Repository**: `471112678468.dkr.ecr.us-east-1.amazonaws.com/mlb-showdown-cards`
- **Region**: us-east-1
- **Stack Name**: mlb-showdown-backend

## Need Help?

1. Check `DEPLOYMENT.md` for comprehensive guide
2. Check `IMPROVEMENTS.md` for what changed
3. View CloudWatch logs for runtime errors
4. Check GitHub Actions logs for deployment errors

## Key Points

- ✅ GitHub Actions deploys automatically on push to `main`
- ✅ Local deployment requires AWS CLI and SAM CLI
- ✅ ImageConfig must be set correctly for Lambda to work
- ✅ Container images are built for x86_64 (not ARM64)
- ⚠️  Local builds may fail on ARM64 Macs (use GitHub Actions)
