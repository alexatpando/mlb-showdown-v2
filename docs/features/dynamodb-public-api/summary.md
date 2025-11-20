# DynamoDB Public API - Summary

Public, read-only API exposing Baseball Cards DynamoDB one-table via API Gateway + Lambda (SAM).

- Base URL: `https://1nu08mpgm4.execute-api.us-east-1.amazonaws.com`
- Methods: GET only, CORS enabled
- Backed by one-table design documented in `docs/guides/dynamodb-one-table-implementation.md`

## Example Requests
- Products (by year):
  - `GET /products?year=2022`
- Products (by year+brand):
  - `GET /products?year=2022&brand=Topps`
- Single product:
  - `GET /product?year=2022&brand=Topps&product=Chrome`
- Sets for product:
  - `GET /sets?year=2022&brand=Topps&product=Chrome`
- Single set:
  - `GET /set?year=2022&brand=Topps&product=Chrome&set=Base`
- Cards in set (paginate with nextToken):
  - `GET /cards?year=2022&brand=Topps&product=Chrome&set=Base&limit=50`
- Card by checklist id:
  - `GET /card?year=2022&brand=Topps&product=Chrome&set=Base&checklistId=1`
- Player’s cards:
  - `GET /players/Joey%20Votto/cards?limit=50`
