# PostgreSQL API Layer – Summary

Introduce a PostgreSQL-backed data layer to replace DynamoDB while keeping the AWS SAM/Lambda delivery model. The feature delivers SQL repositories aligned with the new `card_scraper` schema, updates Lambda handlers to query PostgreSQL, refreshes automated tests, and documents rollout guidance for the migration.

Key deliverables to date:
- `common/postgres.py` connection pooling that sources credentials from Secrets Manager.
- Repository functions in `common/repositories.py` that map Dynamo key patterns onto the relational schema.
- Refactored Lambda handlers and SAM template updates to ship psycopg dependencies and consume `DbSecretArn`.
- CI/testing guidance covering SAM handler pytest execution and rollout validation steps.
