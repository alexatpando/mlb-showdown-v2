# GitHub Actions Workflows

This directory contains GitHub Actions workflows for CI/CD automation.

## Workflows

### deploy-lambda.yml

Automatically builds and deploys the Lambda backend to AWS when changes are pushed to the `main` branch.

**Triggers:**
- Push to `main` branch when files in `backend/serverless/` or `infrastructure/sam/` change
- Manual trigger via GitHub Actions UI (`workflow_dispatch`)

**What it does:**
1. Builds the Lambda container image on x86_64 (matching Lambda architecture)
2. Deploys to AWS using SAM CLI
3. Verifies the deployment was successful

**Required GitHub Secrets:**
- `AWS_ACCESS_KEY_ID` - AWS access key with permissions to deploy Lambda and ECR
- `AWS_SECRET_ACCESS_KEY` - AWS secret access key

**Setup Instructions:**
1. Go to your repository → Settings → Secrets and variables → Actions
2. Click "New repository secret"
3. Add `AWS_ACCESS_KEY_ID` with your AWS access key
4. Add `AWS_SECRET_ACCESS_KEY` with your AWS secret key

**IAM Permissions Required:**
The AWS credentials need permissions for:
- CloudFormation (create/update stacks)
- Lambda (create/update functions, get function configuration)
- ECR (push images)
- API Gateway (create/update APIs)
- Secrets Manager (read secrets - for Lambda environment variables)
- IAM (create/update roles - for Lambda execution role)

**Benefits:**
- ✅ No cross-platform build issues (builds on x86_64)
- ✅ Automated deployments
- ✅ Consistent build environment
- ✅ Deployment verification

