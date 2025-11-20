# SAM Infrastructure - MLB Showdown

This directory contains AWS SAM templates for deploying the MLB Showdown infrastructure.

## Directory Structure

```
infrastructure/sam/
├── backend.yaml         # Backend application resources (Lambda functions, HTTP API)
├── foundation.yaml      # Legacy VPC infrastructure (deprecated - not needed)
├── frontend.yaml        # Frontend infrastructure (placeholder for future implementation)
├── samconfig.yaml       # Multi-environment SAM configuration
└── README.md            # This file
```

## Templates

### backend.yaml
Contains backend application resources:
- HTTP API (API Gateway)
- Lambda functions (container-based, no VPC)
- API routes and endpoints
- Custom domain configuration

**This is the main stack** - deploy this for the backend API.

### foundation.yaml (Deprecated)
⚠️ **No longer needed** - The simplified architecture removes VPC networking to reduce costs by ~$60-90/month.

Previous VPC infrastructure (NAT Gateway, VPC Endpoints, Security Groups) has been removed as Lambda now connects directly to RDS via public endpoint and Secrets Manager via public API.

### frontend.yaml
Placeholder template for future frontend infrastructure (CloudFront, S3, etc.).

## Prerequisites

- AWS SAM CLI installed
- AWS credentials configured
- Access to the Secrets Manager secret containing PostgreSQL credentials
- **RDS PostgreSQL instance set to "Publicly accessible"** (see deployment notes)
- ACM certificate for `*.pando.codes` in `us-east-1` region (required for API Gateway)
- Route53 hosted zone for `pando.codes` (optional - only needed if using Route53 for DNS)

## Configuration

The `samconfig.yaml` file contains deployment configurations:

1. **backend** - Backend application stack (main deployment)
2. **foundation** - Legacy VPC stack (deprecated, no longer needed)
3. **frontend** - Frontend infrastructure stack (placeholder)

## Deployment

### Simplified Architecture (No VPC)

The backend uses a simplified architecture without VPC networking:
- **Lambda**: Runs in AWS-managed default environment (no VPC, no ENI charges)
- **RDS**: Publicly accessible endpoint (configured via RDS Console)
- **Secrets Manager**: Accessed via public API (free)
- **Benefits**: ~$60-90/month cost savings, faster Lambda cold starts, simpler architecture

### 1. Prerequisites: Configure RDS

Before deploying, ensure your RDS PostgreSQL instance is publicly accessible:

**Via AWS Console:**
1. Go to RDS Console → Your PostgreSQL instance
2. Click "Modify"
3. Under "Connectivity":
   - ✅ Check "Publicly accessible"
   - Note the public endpoint (different from private endpoint)
4. Click "Continue" → "Modify DB Instance"

**Update Secrets Manager Secret:**
Update your secret (`card-scraper/postgres-g5RY7f`) with the **public** RDS endpoint if it changed.

**Configure RDS Security Group:**
Allow inbound PostgreSQL (port 5432) from appropriate sources:
- For testing: Allow from `0.0.0.0/0` (all IPs)
- For production: Restrict to Lambda execution IP ranges or specific IPs

### 2. Get ACM Certificate ARN

Get your ACM certificate ARN for `*.pando.codes`:

```bash
aws acm list-certificates --region us-east-1 \
  --query 'CertificateSummaryList[?DomainName==`*.pando.codes`].CertificateArn' \
  --output text
```

**Note:** If your domain is hosted by Route53, you can also get the hosted zone ID (optional):

```bash
aws route53 list-hosted-zones-by-name --dns-name pando.codes \
  --query 'HostedZones[0].Id' \
  --output text | sed 's|/hostedzone/||'
```

### 3. Deploy Backend Application Stack

**Important:** Always run `sam build` before deploying to ensure the container image is built correctly.

#### Option A: GitHub Actions (Recommended for CI/CD)

The project includes a GitHub Actions workflow (`.github/workflows/deploy-lambda.yml`) that automatically builds and deploys on pushes to `main`. This is the **recommended approach** because:

- ✅ Builds on x86_64 (matches Lambda architecture) - no cross-platform issues
- ✅ Automated deployments
- ✅ Consistent build environment
- ✅ No local setup required

**Setup:**
1. Add GitHub Secrets: `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY`
2. Push changes to `main` branch - deployment happens automatically
3. Or trigger manually via GitHub Actions UI

See `.github/workflows/README.md` for detailed setup instructions.

#### Option B: Local Deployment

For local development and testing:

```bash
# Option 1: Use the deployment script (recommended for local)
cd infrastructure/sam
./deploy-container.sh

# Option 2: Manual deployment
# Step 1: Build the container image (x86_64 for Lambda)
# Note: On ARM64/Apple Silicon, use --use-container or buildx
sam build --template backend.yaml

# Step 2: Deploy the stack (SAM handles ECR push automatically)
sam deploy --config-env backend --force-upload
```

**Key Points:**
- On ARM64/Apple Silicon: The deployment script handles cross-platform builds automatically
- `sam deploy` automatically handles pushing the container image to ECR
- The `ImageConfig.Command` is specified in the SAM template, ensuring reliable handler execution
- After deployment, run `./verify-deployment.sh` to verify the Lambda function is configured correctly

**Note:** The deployment script (`deploy-container.sh`) simplifies the process to two commands: build and deploy. The separate `sam package` step is no longer needed as `sam deploy` handles container images correctly.

### 4. Configure DNS (if using external DNS provider)

If your domain is hosted outside of AWS (e.g., Porkbun, Cloudflare, etc.), you need to manually create a DNS record:

1. Get the regional domain name and hosted zone ID from the stack outputs:

```bash
aws cloudformation describe-stacks \
  --stack-name mlb-showdown-backend \
  --query 'Stacks[0].Outputs[?OutputKey==`ApiDomainRegionalName` || OutputKey==`ApiDomainRegionalHostedZoneId`]' \
  --output table
```

2. In your DNS provider (Porkbun), create a **CNAME record** (or **ALIAS record** if supported) with:
   - **Name/Host:** `mlb-api` (or `@` if setting up at root domain)
   - **Type:** CNAME (or ALIAS if your provider supports it)
   - **Value/Target:** The `ApiDomainRegionalName` from the output above (e.g., `d-abc123xyz.execute-api.us-east-1.amazonaws.com`)
   - **TTL:** 300 (or your preferred value)

   **Note:** 
   - If your DNS provider supports ALIAS records (like Route53), use that instead of CNAME records.
   - If your provider doesn't support ALIAS records, use a CNAME record pointing to the regional domain name.
   - **Important:** Some DNS providers don't allow CNAME records at the root domain (`@`). If you need to use the root domain, check if your provider supports ALIAS/ANAME records or use a subdomain instead.

3. Wait for DNS propagation (usually 5-15 minutes, but can take up to 48 hours).

### 5. Get API Endpoint

After DNS is configured, get the API endpoint:

```bash
aws cloudformation describe-stacks \
  --stack-name mlb-showdown-backend \
  --query 'Stacks[0].Outputs[?OutputKey==`ApiEndpoint`].OutputValue' \
  --output text
```

The API will be available at `https://mlb-api.pando.codes`. This URL remains stable even when the API Gateway is updated, unlike the auto-generated endpoint which changes on each deployment.

**Note:** If you're using Route53, the DNS record is automatically created. If using external DNS, you must manually configure it as described above.

## Functions Directory

Lambda function code is located at `backend/serverless/functions/`. The `backend.yaml` template references this directory using a relative path.

## Stack Names

- Backend: `mlb-showdown-backend`
- Frontend: `mlb-showdown-frontend` (placeholder)

## Useful Commands

```bash
# Validate template
sam validate --template backend.yaml

# Build container image (ALWAYS run before deploying)
sam build --template backend.yaml --use-container

# Deploy backend stack
sam deploy --config-env backend --force-upload

# Verify deployment
./verify-deployment.sh

# View stack outputs
aws cloudformation describe-stacks --stack-name mlb-showdown-backend --query 'Stacks[0].Outputs'

# Test Lambda function locally
sam local invoke CardsFunction --event test-event.json

# Check Lambda function configuration
aws lambda get-function-configuration \
  --function-name <function-name> \
  --query '[PackageType,Code.ImageUri,ImageConfig]'
```

## Troubleshooting

### Lambda Entrypoint Errors (Runtime.InvalidEntrypoint)

If you see `Runtime.InvalidEntrypoint` or `ProcessSpawnFailed` errors:

1. **Verify ImageConfig is set**: Run the verification script:
   ```bash
   ./verify-deployment.sh
   ```

2. **Check ImageConfig in deployed function**:
   ```bash
   aws lambda get-function-configuration \
     --function-name <function-name> \
     --query 'ImageConfig'
   ```
   Should show: `{"Command": ["handlers.router.lambda_handler"]}`

3. **If ImageConfig is null**: The SAM template should have `ImageConfig.Command` specified. Verify `backend.yaml` has:
   ```yaml
   Properties:
     PackageType: Image
     ImageConfig:
       Command:
         - handlers.router.lambda_handler
   ```

4. **Force redeploy**: Sometimes container images need a fresh deployment:
   ```bash
   rm -rf .aws-sam
   sam build --template backend.yaml --use-container
   sam deploy --config-env backend --force-upload
   ```

### Missing Dependencies in Lambda Function

If you see errors like `No module named 'psycopg'` or `Runtime.ImportModuleError`:

1. **Build wasn't run before deploy**: Always run `sam build --use-container` before `sam deploy`.

2. **Stale build artifacts**: Clear the build directory and rebuild:
   ```bash
   rm -rf .aws-sam
   sam build --template backend.yaml --use-container
   sam deploy --config-env backend --force-upload
   ```

3. **Verify container image**: Check that the container image was built and pushed to ECR:
   ```bash
   aws ecr describe-images \
     --repository-name mlb-showdown-cards \
     --query 'imageDetails[0].[imageTags,imagePushedAt]'
   ```

### Custom Domain Not Working

If the custom domain returns errors but the API Gateway endpoint works:

1. **Check DNS propagation**: DNS changes can take 5-15 minutes (up to 48 hours). Verify the CNAME record in your DNS provider.

2. **Verify domain configuration**: Check that the API Gateway domain name was created:
   ```bash
   aws apigatewayv2 get-domain-names --query 'Items[?DomainName==`mlb-api.pando.codes`]'
   ```

3. **Check API mapping**: Verify the domain is mapped to the API:
   ```bash
   aws apigatewayv2 get-api-mappings --domain-name mlb-api.pando.codes
   ```

## Parameters

### Backend Stack Parameters

- `Region` - AWS region (default: us-east-1)
- `DbSecretArn` - ARN of Secrets Manager secret containing PostgreSQL credentials
- `CertificateArn` - ARN of ACM certificate for `*.pando.codes` (must be in us-east-1 for API Gateway)
- `DomainName` - Custom domain name (default: `mlb-api.pando.codes`)
- `HostedZoneId` - Route53 hosted zone ID for `pando.codes` (optional, leave empty if using external DNS provider)

**Note**: VPC-related parameters have been removed. Lambda no longer requires VPC configuration.

## Architecture Changes

### Simplified Architecture (January 2025)

The infrastructure was simplified to remove VPC networking, resulting in:
- **Cost savings**: ~$60-90/month (removed NAT Gateway, VPC Endpoints, Lambda ENI charges)
- **Performance**: Faster Lambda cold starts (no VPC ENI creation)
- **Simplicity**: Fewer components to manage

**Changes**:
- Lambda removed from VPC (no VPC configuration)
- RDS configured for public access (via RDS Console)
- Secrets Manager accessed via public API (no VPC Endpoint needed)
- NAT Gateway removed (no longer needed)
- Foundation stack deprecated (can be deleted)

See `docs/backlog/vpc-removal-analysis.md` for detailed migration guide.

## Migration Notes

This structure was refactored from `backend/infra/sam/`. As of January 2025, the VPC networking infrastructure has been removed to simplify the architecture and reduce costs.

