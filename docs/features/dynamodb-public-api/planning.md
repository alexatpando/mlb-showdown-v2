# DynamoDB Public API - Planning

## Goal
Expose the Baseball Cards DynamoDB one-table via a public, read-only HTTP API using AWS SAM, API Gateway (HTTP API), and Lambda (Python 3.11).

## Scope
- Implement endpoints for the 9 access patterns in `docs/guides/dynamodb-one-table-implementation.md`.
- Public GET-only with CORS.
- Read-only IAM on the provided table.

## Inputs
- Region: `us-east-1`
- Table ARN: `arn:aws:dynamodb:us-east-1:471112678468:table/baseball-cards-data`

## Deliverables
- `backend/infra/sam` stack (template, code, tests)
- Feature docs and API reference update

