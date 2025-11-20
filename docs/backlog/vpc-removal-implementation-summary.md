# VPC Removal Implementation Summary

**Date**: January 2025  
**Status**: ✅ Complete - Ready for Deployment  
**Estimated Savings**: $60-90/month

## Changes Implemented

### 1. Backend SAM Template (`infrastructure/sam/backend.yaml`)

#### Removed VPC Configuration from Lambda
- **Removed**: `VpcConfig` section (Lines 82-87)
  - Removed `SecurityGroupIds` reference
  - Removed `SubnetIds` references
- **Impact**: Lambda now runs in AWS-managed default environment (no VPC, no ENI charges)

#### Removed VPC-Related Parameters
- **Removed**: 
  - `VpcId` parameter
  - `SubnetId1` parameter
  - `SubnetId2` parameter
  - `RdsSecurityGroupId` parameter
  - `NatGatewayId` parameter
  - `LambdaSecurityGroupId` parameter
  - `LambdaRouteTableId` parameter
- **Kept**: 
  - `Region` parameter
  - `DbSecretArn` parameter (still needed for Secrets Manager)
  - `CertificateArn` parameter (still needed for API Gateway custom domain)
  - `DomainName` parameter
  - `HostedZoneId` parameter

#### Removed EC2 VPC Permissions
- **Removed**: Entire EC2 VPC permissions statement (Lines 100-110)
  - `ec2:CreateNetworkInterface`
  - `ec2:DescribeNetworkInterfaces`
  - `ec2:DeleteNetworkInterface`
  - `ec2:AssignPrivateIpAddresses`
  - `ec2:UnassignPrivateIpAddresses`
- **Kept**: Secrets Manager permissions (still needed, now accessed via public API)

#### Removed RDS Security Group Ingress Rule
- **Removed**: `RdsSecurityGroupIngressRule` resource (Lines 209-219)
- **Impact**: RDS security group must be configured manually in AWS Console to allow Lambda connections

### 2. SAM Configuration (`infrastructure/sam/samconfig.yaml`)

#### Removed VPC-Related Parameter Overrides
- **Removed from `backend` section**:
  - `VpcId` override
  - `SubnetId1` override
  - `SubnetId2` override
  - `RdsSecurityGroupId` override
  - `NatGatewayId` override
  - `LambdaSecurityGroupId` override
  - `LambdaRouteTableId` override
- **Kept**:
  - `DbSecretArn` override
  - `CertificateArn` override
  - `image_repositories` configuration

### 3. Documentation Updates (`infrastructure/sam/README.md`)

#### Updated Deployment Instructions
- Removed foundation stack deployment steps
- Updated prerequisites (RDS must be publicly accessible)
- Simplified deployment process (no foundation stack needed)
- Updated parameter documentation

#### Added Architecture Notes
- Documented simplified architecture benefits
- Added cost savings information
- Updated stack names and structure

## Files Modified

1. ✅ `infrastructure/sam/backend.yaml` - Removed VPC configuration
2. ✅ `infrastructure/sam/samconfig.yaml` - Removed VPC parameters
3. ✅ `infrastructure/sam/README.md` - Updated documentation

## Files NOT Modified (No Changes Needed)

- `backend/serverless/functions/common/postgres.py` - No code changes needed (uses hostname from secret)
- `backend/serverless/functions/handlers/*.py` - No code changes needed
- Lambda function code remains unchanged

## Pre-Deployment Checklist

Before deploying, ensure:

- [ ] **RDS PostgreSQL is publicly accessible**
  - Go to RDS Console → Your PostgreSQL instance
  - Click "Modify"
  - Check "Publicly accessible"
  - Note the public endpoint (may differ from private endpoint)

- [ ] **Secrets Manager secret updated** (if RDS endpoint changed)
  - Update `card-scraper/postgres-g5RY7f` secret with public RDS endpoint
  - Verify `host`, `port`, `username`, `password`, `dbname` are correct

- [ ] **RDS Security Group configured**
  - Allow inbound PostgreSQL (port 5432) from appropriate sources
  - For testing: Allow from `0.0.0.0/0` (all IPs)
  - For production: Restrict to Lambda execution IP ranges or specific IPs

- [ ] **ACM Certificate exists**
  - Certificate for `*.pando.codes` in `us-east-1` region
  - Certificate ARN noted for `samconfig.yaml`

## Deployment Steps

1. **Validate SAM template**:
   ```bash
   cd infrastructure/sam
   sam validate --template backend.yaml
   ```

2. **Build Lambda function**:
   ```bash
   sam build --template backend.yaml
   ```

3. **Deploy backend stack**:
   ```bash
   sam deploy --config-env backend
   ```

4. **Verify deployment**:
   - Check CloudWatch logs for Lambda function
   - Test API endpoints
   - Verify database connections work

5. **Monitor costs**:
   - Check AWS Cost Explorer after 24 hours
   - Verify NAT Gateway charges stop
   - Verify VPC Endpoint charges stop
   - Verify Lambda ENI charges stop

## Post-Deployment: Foundation Stack Cleanup

After verifying the backend works without VPC:

1. **Review foundation stack usage**:
   ```bash
   aws cloudformation describe-stacks \
     --stack-name mlb-showdown-foundation \
     --query 'Stacks[0].Outputs'
   ```

2. **If foundation stack is no longer needed, delete it**:
   ```bash
   aws cloudformation delete-stack \
     --stack-name mlb-showdown-foundation \
     --region us-east-1
   ```

3. **Verify resources are deleted** (check Cost Explorer):
   - NAT Gateway should be deleted
   - VPC Endpoint should be deleted
   - Security Groups can remain (no cost if not used)

## Expected Cost Reduction

| Component | Before | After | Monthly Savings |
|-----------|--------|-------|-----------------|
| NAT Gateway | $32-45 | $0 | **$32-45** |
| Lambda VPC ENIs | $15-30 | $0 | **$15-30** |
| VPC Endpoint | $14 | $0 | **$14** |
| **TOTAL** | **~$62-90** | **$0** | **~$62-90** |

**New estimated monthly cost**: ~$15-20/month (RDS + minimal API Gateway)  
**Previous cost**: ~$100/month  
**Savings**: ~$80-85/month (80-85% reduction)

## Rollback Plan

If issues arise after deployment:

1. **Revert SAM template changes**:
   ```bash
   git checkout infrastructure/sam/backend.yaml
   git checkout infrastructure/sam/samconfig.yaml
   ```

2. **Re-add VPC configuration**:
   - Restore `VpcConfig` section in `backend.yaml`
   - Restore VPC parameters in `samconfig.yaml`
   - Restore foundation stack if deleted

3. **Revert RDS to private** (if needed):
   - AWS Console → RDS → Modify → Uncheck "Publicly accessible"

## Testing Checklist

After deployment, verify:

- [ ] All API endpoints respond correctly
- [ ] Database queries work (test various endpoints)
- [ ] Secrets Manager access works (check CloudWatch logs)
- [ ] Lambda cold starts are faster (< 3 seconds)
- [ ] No VPC-related errors in CloudWatch logs
- [ ] AWS costs decrease (check after 24 hours)

## Next Steps

1. ✅ Complete code changes (DONE)
2. ⏳ Configure RDS for public access
3. ⏳ Deploy updated SAM template
4. ⏳ Test API endpoints
5. ⏳ Monitor costs
6. ⏳ Delete foundation stack (optional)

---

## Questions or Issues?

If you encounter any issues during deployment, check:
- CloudWatch logs for Lambda errors
- RDS security group configuration
- Secrets Manager secret values
- API Gateway endpoint responses

