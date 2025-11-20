# SAM Stack - Baseball Cards Public API

This stack exposes a read-only, public HTTP API (API Gateway HTTP API) that queries a PostgreSQL database storing baseball card data.

## Prerequisites
- AWS SAM CLI installed
- AWS credentials configured with access to the Secrets Manager secret containing PostgreSQL credentials

## Parameters
- `Region` (default: `us-east-1`)
- `DbSecretArn` (default: `arn:aws:secretsmanager:us-east-1:471112678468:secret:card-scraper/postgres-g5RY7f`)

## Useful Commands
```bash
sam validate
sam build
sam deploy --guided \
  --parameter-overrides Region=us-east-1 \
  DbSecretArn=arn:aws:secretsmanager:us-east-1:471112678468:secret:card-scraper/postgres-g5RY7f
```

## Endpoints (planned)
- GET /products
- GET /product
- GET /sets
- GET /set
- GET /cards
- GET /card
- GET /players/{playerName}/cards

All endpoints are public (no auth), and CORS is enabled for GET requests.

