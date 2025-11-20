# PostgreSQL API Layer – Status

- **Phase:** Implementation
- **Focus:** Finalise PostgreSQL-backed Lambda handlers, document rollout, and prepare smoke testing prior to cutover.
- **Completed:**
  - Added shared PostgreSQL connection pool and repository layer with Secrets Manager integration.
  - Replaced all DynamoDB data access in public API handlers and removed the legacy module.
  - Introduced psycopg dependency packaging and updated SAM/CI configuration.
  - Documented SAM handler testing workflow and CI adjustments.
- **Risks:**
  - Secrets Manager permission or VPC connectivity gaps could block Lambda from reaching the database.
  - SQL pagination behaviour differs from the former DynamoDB `nextToken`; clients must be validated against new tokens.
  - Admin edit flows rely on PK/SK patterns that now translate to relational writes; additional QA is required.
- **Dependencies:**
  - AWS Secrets Manager secret `card-scraper/postgres-g5RY7f` with valid credentials.
  - Lambda execution role permissions for `secretsmanager:GetSecretValue` and network reachability to PostgreSQL.

## Immediate Next Steps
1. Seed the PostgreSQL schema with production-equivalent data and run public API smoke tests.
2. Validate admin edit workflows end-to-end (create/update/delete) against PostgreSQL.
3. Coordinate with frontend consumers to confirm response parity and update any caching assumptions.

## Rollout Plan
1. Deploy the updated SAM stack (`sam build && sam deploy`) ensuring the new `DbSecretArn` parameter is supplied.
2. Verify Lambda cold start logs for successful secret retrieval and connection pool initialisation.
3. Execute smoke tests across `/products`, `/sets`, `/cards`, `/card`, and `/filter-options/*` endpoints and compare results to DynamoDB snapshots.
4. Exercise admin edit endpoints (`/record`, `/records`) to confirm create/update/delete flows succeed with PostgreSQL.
5. Monitor CloudWatch metrics (errors, duration) for 24 hours post-deploy and prepare rollback plan if anomalies arise.
