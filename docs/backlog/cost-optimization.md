# AWS Cost Optimization Analysis - MLB Showdown v2

**Date**: January 2025  
**Current Monthly Cost**: ~$100/month (10x increase from $10-15/month)  
**Status**: Analysis Complete - Optimization Recommendations Ready

## Executive Summary

The 10x cost increase (from $10-15/month to ~$100/month) is primarily driven by three always-on AWS services:
1. **NAT Gateway** (~$32-45/month) - Largest single cost driver
2. **Lambda VPC ENI Charges** (~$15-30/month) - VPC networking overhead
3. **VPC Endpoint for Secrets Manager** (~$14/month) - Interface endpoint across 2 AZs

Together, these three resources account for **~$60-90/month** (60-90% of total costs).

## Infrastructure Resource Inventory

### Foundation Stack (`infrastructure/sam/foundation.yaml`)

#### 1. NAT Gateway
- **Resource**: `NatGateway` (Lines 40-47)
- **Type**: AWS::EC2::NatGateway
- **Purpose**: Provides internet access for Lambda functions in private subnets
- **Configuration**:
  - Always running (24/7)
  - Associated with Elastic IP (free when attached)
  - Routes traffic for 2 subnets across 2 Availability Zones
- **Location**: `infrastructure/sam/foundation.yaml:40-47`

#### 2. Elastic IP
- **Resource**: `NatGatewayEIP` (Lines 32-38)
- **Type**: AWS::EC2::EIP
- **Cost**: Free (when attached to NAT Gateway)
- **Location**: `infrastructure/sam/foundation.yaml:32-38`

#### 3. VPC Endpoint for Secrets Manager
- **Resource**: `SecretsManagerVpcEndpoint` (Lines 116-135)
- **Type**: AWS::EC2::VPCEndpoint (Interface endpoint)
- **Purpose**: Allows Lambda to access Secrets Manager without internet traversal
- **Configuration**:
  - Interface endpoint type
  - Deployed in 2 subnets (2 AZs)
  - Private DNS enabled
- **Location**: `infrastructure/sam/foundation.yaml:116-135`

#### 4. Security Groups
- **Resources**: 
  - `LambdaSecurityGroup` (Lines 93-113)
  - `VpcEndpointSecurityGroup` (Lines 78-91)
- **Type**: AWS::EC2::SecurityGroup
- **Cost**: Free
- **Location**: `infrastructure/sam/foundation.yaml:78-113`

#### 5. Route Tables
- **Resource**: `LambdaRouteTable` (Lines 49-75)
- **Type**: AWS::EC2::RouteTable, AWS::EC2::Route, AWS::EC2::SubnetRouteTableAssociation
- **Cost**: Free
- **Location**: `infrastructure/sam/foundation.yaml:49-75`

### Backend Stack (`infrastructure/sam/backend.yaml`)

#### 1. Lambda Function (VPC-Connected)
- **Resource**: `CardsFunction` (Lines 70-207)
- **Type**: AWS::Serverless::Function
- **Configuration**:
  - Package Type: Image (container-based)
  - Memory: 256MB
  - Timeout: 30 seconds
  - Architecture: x86_64
  - VPC Configuration: Yes (2 subnets across 2 AZs)
  - Tracing: Active (X-Ray enabled globally)
- **Events**: 20+ HTTP API routes
- **Location**: `infrastructure/sam/backend.yaml:70-207`

#### 2. API Gateway HTTP API
- **Resource**: `PublicApi` (Lines 62-68)
- **Type**: AWS::Serverless::HttpApi
- **Configuration**:
  - CORS enabled
  - 20+ routes configured
  - Custom domain: `mlb-api.pando.codes`
- **Location**: `infrastructure/sam/backend.yaml:62-68`

#### 3. API Gateway Custom Domain
- **Resources**: 
  - `ApiDomainName` (Lines 222-228)
  - `ApiMapping` (Lines 231-237)
  - `ApiDnsRecord` (Lines 240-250, conditional)
- **Type**: AWS::ApiGatewayV2::DomainName, AWS::ApiGatewayV2::ApiMapping
- **Cost**: Free (ACM certificate is free)
- **Location**: `infrastructure/sam/backend.yaml:222-250`

#### 4. X-Ray Tracing
- **Configuration**: Enabled globally for all Lambda functions
- **Location**: `infrastructure/sam/backend.yaml:10`

#### 5. RDS Security Group Ingress Rule
- **Resource**: `RdsSecurityGroupIngressRule` (Lines 210-219)
- **Type**: AWS::EC2::SecurityGroupIngress
- **Cost**: Free
- **Location**: `infrastructure/sam/backend.yaml:210-219`

### Additional Resources (Not Defined in SAM Templates)

#### 1. RDS PostgreSQL
- **Reference**: Secret ARN `arn:aws:secretsmanager:us-east-1:471112678468:secret:card-scraper/postgres-g5RY7f`
- **Status**: Instance exists but configuration not in templates
- **Estimated Type**: Unknown (likely db.t3.micro to db.t3.small or Aurora Serverless)
- **Configuration**: Referenced in `infrastructure/sam/backend.yaml:19-22`

#### 2. ECR Container Registry
- **Repository**: `471112678468.dkr.ecr.us-east-1.amazonaws.com/mlb-showdown-cards`
- **Purpose**: Stores Lambda container images
- **Configuration**: Referenced in `infrastructure/sam/samconfig.yaml:40`

#### 3. CloudWatch Logs
- **Log Groups**: Automatically created for Lambda functions
- **Purpose**: Lambda execution logs
- **Retention**: Default (infinite, unless configured)

#### 4. Secrets Manager
- **Secret**: `card-scraper/postgres-g5RY7f`
- **Purpose**: Stores PostgreSQL credentials
- **Location**: Referenced in `infrastructure/sam/backend.yaml:19-22`

## Detailed Cost Breakdown

### Monthly Cost Estimates (US-East-1 Region)

| Resource | Service | Base Cost | Usage Cost | Total Est. | % of Total | Priority |
|----------|---------|-----------|------------|------------|------------|----------|
| **NAT Gateway** | EC2 | $32.40 | $0-13* | **$32-45** | **32-45%** | 🔴 HIGH |
| **Lambda VPC ENIs** | EC2/ENI | $0 | $15-30** | **$15-30** | **15-30%** | 🔴 HIGH |
| **VPC Endpoint (Secrets Manager)** | VPC | $7.20 | $7.20*** | **$14.40** | **14%** | 🔴 HIGH |
| **RDS PostgreSQL** | RDS | $15-35 | $0-15 | **$15-50** | **15-50%** | 🟡 MEDIUM |
| **X-Ray Tracing** | X-Ray | $0 | $1-5 | **$1-5** | **1-5%** | 🟢 LOW |
| **API Gateway** | API Gateway | $0 | $0.50-2 | **$1-2** | **1-2%** | 🟢 LOW |
| **CloudWatch Logs** | CloudWatch | $0 | $1-3 | **$1-3** | **1-3%** | 🟢 LOW |
| **ECR Storage** | ECR | $0 | $0.10-0.50 | **<$1** | **<1%** | 🟢 LOW |
| **Secrets Manager** | Secrets Manager | $0.40 | $0 | **$0.40** | **<1%** | 🟢 LOW |
| **TOTAL ESTIMATED** | | | | **~$80-150** | **100%** | |

\* NAT Gateway data transfer: $0.045/GB (estimated $0-13 based on traffic)  
\*\* Lambda ENI: $0.0075/hour per ENI × 2 ENIs × 730 hours = ~$11/month base, plus additional charges if warm  
\*\*\* VPC Endpoint: $0.01/hour per AZ × 2 AZs × 730 hours = $14.60/month

### Cost Driver Analysis

#### 🔴 Critical Cost Drivers (80%+ of total)

**1. NAT Gateway - $32-45/month (32-45%)**
- **Why expensive**: Always running 24/7, even with zero traffic
- **Base cost**: $0.045/hour × 730 hours = $32.85/month
- **Data transfer**: Additional $0.045/GB processed
- **Required because**: Lambda in private subnets needs internet access (for Secrets Manager, if not using VPC endpoint)
- **Location**: `infrastructure/sam/foundation.yaml:40-47`

**2. Lambda VPC ENI Charges - $15-30/month (15-30%)**
- **Why expensive**: Lambda in VPC creates Elastic Network Interfaces (ENIs) that incur hourly charges
- **Base cost**: $0.0075/hour per ENI × 2 subnets × 730 hours = ~$11/month
- **Additional**: AWS keeps some ENIs warm for performance, increasing costs
- **Impact**: Even idle Lambda functions incur ENI charges when in VPC
- **Location**: `infrastructure/sam/backend.yaml:82-87`

**3. VPC Endpoint for Secrets Manager - $14.40/month (14%)**
- **Why expensive**: Interface VPC endpoints charge hourly per Availability Zone
- **Cost**: $0.01/hour per AZ × 2 AZs × 730 hours = $14.60/month
- **Redundancy**: Currently paying for both NAT Gateway AND VPC Endpoint, but only need one
- **Location**: `infrastructure/sam/foundation.yaml:116-135`

**4. RDS PostgreSQL - $15-50/month (15-50%)** *(Unknown configuration)*
- **Why expensive**: Database instance runs 24/7 if not using Serverless
- **Estimated range**: 
  - db.t3.micro: ~$15/month
  - db.t3.small: ~$30/month
  - Aurora Serverless v1: Pay per use (varies)
  - Aurora Serverless v2: Minimum capacity charges
- **Action needed**: Verify actual instance type and running state

#### 🟡 Medium Cost Drivers

**5. X-Ray Tracing - $1-5/month (1-5%)**
- **Configuration**: Enabled globally (`Tracing: Active`)
- **Cost**: $5 per 1 million traces + storage
- **Impact**: Minimal for low-traffic applications
- **Location**: `infrastructure/sam/backend.yaml:10`

#### 🟢 Low Cost Drivers

- **API Gateway**: ~$1-2/month (pay per request, minimal for low traffic)
- **CloudWatch Logs**: ~$1-3/month (depends on log volume and retention)
- **ECR Storage**: <$1/month (container image storage)
- **Secrets Manager**: $0.40/month per secret

## Optimization Recommendations

### 🔴 High Impact Optimizations (Potential Savings: $50-70/month)

#### Recommendation 1: Remove NAT Gateway Dependency
**Estimated Savings: $32-45/month**

**Current Situation**: 
- NAT Gateway is required because Lambda in VPC needs internet access to reach Secrets Manager
- However, a VPC Endpoint for Secrets Manager already exists, making the NAT Gateway redundant for this purpose

**Action Items**:
1. Verify Lambda only needs internet for Secrets Manager (currently using VPC Endpoint)
2. If no other internet dependencies, remove NAT Gateway and associated route table entries
3. Update Lambda security groups to remove NAT Gateway dependency

**Implementation**:
- Remove `NatGateway` and `NatGatewayEIP` from `infrastructure/sam/foundation.yaml`
- Remove `LambdaRouteTableRoute` (routes to NAT Gateway) from `infrastructure/sam/foundation.yaml`
- Verify Lambda can access Secrets Manager via VPC Endpoint only

**Risk**: Low - VPC Endpoint already exists and is configured

**Files to Modify**:
- `infrastructure/sam/foundation.yaml` (Lines 31-63)

---

#### Recommendation 2: Evaluate Lambda VPC Necessity
**Estimated Savings: $15-30/month**

**Current Situation**:
- Lambda is in VPC primarily to access RDS PostgreSQL
- VPC connectivity adds ENI charges and cold start latency

**Action Items**:
1. Determine if RDS is accessible via public endpoint or VPC endpoint
2. If RDS has public endpoint or VPC endpoint, consider removing Lambda VPC configuration
3. If RDS must be private-only, consider VPC Endpoint for RDS instead of Lambda in VPC

**Options**:
- **Option A**: If RDS is publicly accessible, remove Lambda VPC entirely
- **Option B**: Use RDS VPC Endpoint (Gateway endpoint, free) instead of Lambda in VPC
- **Option C**: Keep current setup if RDS must remain private

**Implementation**:
- Review RDS network configuration
- If moving Lambda out of VPC:
  - Remove `VpcConfig` from `infrastructure/sam/backend.yaml` (Lines 82-87)
  - Remove VPC-related permissions from Lambda policies
  - Update RDS security group to allow Lambda security group or public access

**Risk**: Medium - Requires understanding RDS security requirements

**Files to Modify**:
- `infrastructure/sam/backend.yaml` (Lines 82-87, 100-110)

---

#### Recommendation 3: Remove Redundant VPC Endpoint
**Estimated Savings: $14/month** *(Only if NAT Gateway is removed)*

**Current Situation**:
- Both NAT Gateway AND VPC Endpoint for Secrets Manager exist
- If keeping VPC Endpoint, NAT Gateway is redundant for Secrets Manager access
- If keeping NAT Gateway, VPC Endpoint is redundant

**Decision Tree**:
- If removing NAT Gateway (Recommendation 1): **Keep VPC Endpoint**
- If keeping Lambda in VPC and need internet: **Keep NAT Gateway, remove VPC Endpoint**
- If removing Lambda VPC entirely: **Remove both** (use Secrets Manager public API)

**Implementation**:
- Based on decisions from Recommendations 1 & 2, remove redundant component
- Update Lambda security groups accordingly

**Risk**: Low - Straightforward removal once decision is made

**Files to Modify**:
- `infrastructure/sam/foundation.yaml` (Lines 116-135) - if removing VPC Endpoint
- `infrastructure/sam/foundation.yaml` (Lines 31-63) - if removing NAT Gateway

---

### 🟡 Medium Impact Optimizations (Potential Savings: $5-20/month)

#### Recommendation 4: Optimize RDS Instance
**Estimated Savings: $5-20/month** *(Depends on current configuration)*

**Action Items**:
1. Verify actual RDS instance type and size via AWS Console
2. Evaluate if instance size matches workload (likely over-provisioned)
3. Consider:
   - Downsize to db.t3.micro if possible (~$15/month)
   - Use Aurora Serverless v2 with minimum capacity
   - Stop RDS during non-business hours (if acceptable)
   - Use RDS Proxy for connection pooling efficiency

**Implementation**:
- Check AWS RDS Console for current instance type
- Evaluate usage patterns and database load
- Test with smaller instance type

**Risk**: Medium - Requires database performance testing

---

#### Recommendation 5: Disable X-Ray Tracing (Development/Staging)
**Estimated Savings: $1-5/month**

**Current Situation**: 
- X-Ray tracing enabled globally for all environments
- Adds cost per trace and storage costs

**Action Items**:
1. Disable X-Ray for non-production environments
2. Enable only in production if actively using traces for debugging
3. Use conditional tracing based on environment

**Implementation**:
- Update `infrastructure/sam/backend.yaml` to conditionally enable tracing:
  ```yaml
  Tracing: !If [IsProduction, Active, PassThrough]
  ```
- Or remove `Tracing: Active` from globals if not actively using X-Ray

**Risk**: Low - Can re-enable if needed

**Files to Modify**:
- `infrastructure/sam/backend.yaml` (Line 10)

---

### 🟢 Low Impact Optimizations (Potential Savings: $1-4/month)

#### Recommendation 6: Configure CloudWatch Logs Retention
**Estimated Savings: $1-3/month**

**Current Situation**: 
- Lambda log groups have infinite retention by default
- Logs accumulate and increase storage costs

**Action Items**:
1. Set log retention to 7-14 days for development/staging
2. Set log retention to 30 days for production
3. Configure log expiration policies

**Implementation**:
- Add CloudWatch LogGroup resources with retention:
  ```yaml
  CardsFunctionLogGroup:
    Type: AWS::Logs::LogGroup
    Properties:
      LogGroupName: !Sub '/aws/lambda/${CardsFunction}'
      RetentionInDays: 7  # or 14 for staging, 30 for production
  ```

**Risk**: Very Low

**Files to Modify**:
- `infrastructure/sam/backend.yaml` (add LogGroup resources)

---

#### Recommendation 7: Optimize Lambda Configuration
**Estimated Savings: <$1/month** *(But improves performance)*

**Current Situation**:
- Lambda: 256MB memory, 30s timeout
- May be over-provisioned for actual workload

**Action Items**:
1. Monitor actual Lambda memory usage
2. Reduce memory if underutilized (reduces compute costs)
3. Adjust timeout based on actual execution times

**Implementation**:
- Use CloudWatch metrics to analyze memory usage
- Optimize memory allocation for actual needs

**Risk**: Very Low

**Files to Modify**:
- `infrastructure/sam/backend.yaml` (Lines 8-9)

---

## Recommended Implementation Order

### 🎯 RECOMMENDED: Remove VPC Entirely (Estimated Savings: $60-90/month)
**See `docs/backlog/vpc-removal-analysis.md` for detailed implementation guide**

Given your low security requirements, the **entire VPC infrastructure can be removed**:
1. ✅ **Remove Lambda VPC Configuration** - $15-30/month
2. ✅ **Remove NAT Gateway** - $32-45/month  
3. ✅ **Remove VPC Endpoint** - $14/month
4. ✅ **Make RDS Publicly Accessible** - Enable public endpoint with security group restrictions

**Total Savings: ~$60-90/month**  
**New Monthly Cost: ~$15-20/month** (down from ~$100/month)  
**Additional Benefits**: Faster Lambda cold starts, simpler architecture

---

### Alternative: Incremental Optimization (If keeping VPC)

#### Phase 1: Quick Wins (Estimated Savings: $46-60/month)
1. ✅ **Disable X-Ray Tracing** (Recommendation 5) - $1-5/month
2. ✅ **Configure CloudWatch Logs Retention** (Recommendation 6) - $1-3/month
3. ✅ **Remove Redundant VPC Endpoint** (Recommendation 3) - $14/month
   - *Only if removing NAT Gateway*

#### Phase 2: High Impact Changes (Estimated Savings: $32-45/month)
4. ✅ **Remove NAT Gateway** (Recommendation 1) - $32-45/month
   - *Requires verification that VPC Endpoint is sufficient*
   - *Keep VPC Endpoint if Lambda stays in VPC*

#### Phase 3: Architecture Optimization (Estimated Savings: $15-30/month)
5. ✅ **Evaluate Lambda VPC Necessity** (Recommendation 2) - $15-30/month
   - *May require RDS network configuration changes*
   - *Test thoroughly before production deployment*

#### Phase 4: Database Optimization (Estimated Savings: $5-20/month)
6. ✅ **Optimize RDS Instance** (Recommendation 4) - $5-20/month
   - *Requires AWS Console review and testing*

**Total Potential Savings (Incremental): ~$64-119/month**  
**Estimated New Monthly Cost: ~$0-36/month** (down from ~$100/month)

---

## Implementation Checklist

### Pre-Implementation
- [ ] Review actual AWS costs in Cost Explorer to verify estimates
- [ ] Identify current RDS instance type and configuration
- [ ] Document current Lambda invocation patterns and memory usage
- [ ] Test VPC Endpoint connectivity to Secrets Manager
- [ ] Review RDS network configuration and accessibility

### Phase 1: Quick Wins
- [ ] Disable X-Ray tracing in non-production environments
- [ ] Configure CloudWatch Logs retention policies
- [ ] Verify VPC Endpoint for Secrets Manager is working
- [ ] Plan removal of NAT Gateway (if VPC Endpoint is sufficient)

### Phase 2: High Impact
- [ ] Remove NAT Gateway from foundation stack
- [ ] Update route tables to remove NAT Gateway routes
- [ ] Test Lambda connectivity to Secrets Manager via VPC Endpoint
- [ ] Monitor costs after NAT Gateway removal

### Phase 3: Architecture Optimization
- [ ] Evaluate if Lambda truly needs VPC configuration
- [ ] Test RDS connectivity options (public endpoint, VPC endpoint, etc.)
- [ ] If removing Lambda VPC, update RDS security groups
- [ ] Remove Lambda VPC configuration from SAM template
- [ ] Remove VPC-related Lambda permissions
- [ ] Test Lambda-to-RDS connectivity without VPC

### Phase 4: Database Optimization
- [ ] Review RDS instance metrics and usage
- [ ] Test smaller instance type (if applicable)
- [ ] Consider Aurora Serverless v2 if using Aurora
- [ ] Document database optimization decisions

### Post-Implementation
- [ ] Monitor AWS costs for 1-2 billing cycles
- [ ] Verify all services still function correctly
- [ ] Document actual cost savings achieved
- [ ] Update infrastructure documentation

---

## Risk Assessment

| Recommendation | Risk Level | Impact if Failed | Rollback Plan |
|----------------|------------|------------------|---------------|
| Remove NAT Gateway | 🟡 Medium | Lambda cannot access internet | Re-add NAT Gateway via CloudFormation |
| Remove Lambda VPC | 🟡 Medium | Lambda cannot access RDS | Re-enable VPC configuration |
| Remove VPC Endpoint | 🟢 Low | Lambda cannot access Secrets Manager | Re-add VPC Endpoint |
| Disable X-Ray | 🟢 Low | Lose tracing capabilities | Re-enable in template |
| Optimize RDS | 🟡 Medium | Database performance issues | Scale back up via RDS console |

---

## Monitoring & Validation

### Cost Monitoring
1. **Before Changes**: Document baseline costs from AWS Cost Explorer
2. **During Changes**: Monitor costs daily after each phase
3. **After Changes**: Compare final costs to baseline
4. **Ongoing**: Set up AWS Budgets alerts for cost overruns

### Functional Validation
1. Test all API endpoints after each infrastructure change
2. Verify Lambda-to-RDS connectivity
3. Verify Secrets Manager access
4. Check CloudWatch logs for errors
5. Monitor Lambda cold start times (may increase without VPC)

---

## Additional Notes

### Why These Costs Were Incurred

The architecture was designed with multiple redundant networking components:
1. **NAT Gateway** + **VPC Endpoint** both provide Secrets Manager access (redundant)
2. **Lambda in VPC** was likely chosen for RDS access, but may be unnecessary
3. **VPC Endpoint in 2 AZs** adds cost but may not provide significant benefit for single-region deployment

### Alternative Architectures to Consider

1. **Serverless Architecture (Recommended)**:
   - Lambda without VPC
   - RDS VPC Endpoint (Gateway endpoint - free) for database access
   - Secrets Manager via public API (free) or VPC Endpoint (single AZ)
   - **Estimated Cost**: ~$15-20/month

2. **Hybrid Architecture**:
   - Lambda without VPC
   - RDS with public endpoint (with security group restrictions)
   - Secrets Manager via public API
   - **Estimated Cost**: ~$15-20/month

3. **Current Architecture (Optimized)**:
   - Keep Lambda in VPC if RDS must be private
   - Remove NAT Gateway (use VPC Endpoint for Secrets Manager)
   - Use RDS VPC Endpoint instead of Lambda VPC (if possible)
   - **Estimated Cost**: ~$30-40/month

---

## References

- AWS NAT Gateway Pricing: https://aws.amazon.com/vpc/pricing/
- AWS Lambda VPC Pricing: https://aws.amazon.com/lambda/pricing/
- AWS VPC Endpoint Pricing: https://aws.amazon.com/privatelink/pricing/
- AWS RDS Pricing: https://aws.amazon.com/rds/pricing/
- AWS X-Ray Pricing: https://aws.amazon.com/xray/pricing/

---

## Related Documentation

- Infrastructure Templates: `infrastructure/sam/`
- Backend Architecture: `docs/guides/backend-architecture.md`
- PostgreSQL API Layer: `docs/features/postgresql-api-layer/`

