# DynamoDB Public API - Status

## Current
- Deployed API (public GET): `https://1nu08mpgm4.execute-api.us-east-1.amazonaws.com`
- Endpoints implemented:
  - GET `/products` (year, optional brand, limit, nextToken)
  - GET `/product` (year, brand, product)
  - GET `/sets` (year, brand, product, limit, nextToken)
  - GET `/set` (year, brand, product, set)
  - GET `/cards` (year, brand, product, set, limit, nextToken)
  - GET `/card` (year, brand, product, set, checklistId)
  - GET `/players/{playerName}/cards` (limit, nextToken)

## Next Steps
- Wire frontend queries to these endpoints
- Optional: tighten CORS to specific origin(s)
- Optional: add HttpApi access logs and CW alarms
