# DynamoDB Public API - Completion

## Delivered
- SAM stack (API Gateway HTTP API + Lambda) under `backend/infra/sam`
- Public GET endpoints mapped to DynamoDB one-table queries
- Read-only IAM permissions to table and GSIs
- Basic unit tests for key builders and request validation

## Deployment
- Region: `us-east-1`
- Base URL: `https://1nu08mpgm4.execute-api.us-east-1.amazonaws.com`

## Follow-ups
- Wire frontend to API
- Optional: add access logs, alarms, and restrict CORS origins
