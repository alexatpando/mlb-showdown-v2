# PostgreSQL API Layer – Planning

## Objective
Replace the existing DynamoDB-backed data access with a PostgreSQL-backed API layer that preserves current functionality while enabling relational queries on the new `card_scraper` schema.

## Scope
- Reuse the current AWS SAM/Lambda deployment model and extend it to include PostgreSQL connectivity.
- Mirror all DynamoDB-powered endpoints with PostgreSQL equivalents, maintaining request/response parity.
- Centralize database access logic for reuse across Lambda handlers.
- Update automated tests, fixtures, and documentation impacted by the data-layer change.

## Key Requirements
- Use the PostgreSQL instance described by secret `arn:aws:secretsmanager:us-east-1:471112678468:secret:card-scraper/postgres-g5RY7f`.
- Support CRUD-style access for years, brands, products, sets, checklists, cards, and images tables.
- Ensure connection management is efficient for Lambda invocations (pool reuse, cold-start strategy).
- Maintain compatibility with existing authentication/authorization logic.

## Open Questions
- Do any existing endpoints rely on DynamoDB-specific structures (e.g., GSI-based queries) that require pagination redesign?
- Are there pending data migration scripts that need to run prior to cutover?

## Initial Tasks
1. Inventory existing DynamoDB repositories and handlers to determine query requirements.
2. Design SQL repositories mirroring the DynamoDB access patterns.
3. Update SAM templates to inject PostgreSQL credentials and dependencies.
4. Refresh automated tests to cover PostgreSQL-backed flows.
5. Document rollout and validation procedures.
