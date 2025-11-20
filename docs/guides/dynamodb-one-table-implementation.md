# DynamoDB One-Table Design Implementation

## Overview

The `DynamodbClient` has been refactored to implement a one-table design with proper key structure, GSIs, and denormalized data storage to support all 9 access patterns efficiently.

## Key Structure Design

### Entity Types

1. **Product Records**
   - PK: `YEAR#{year}`
   - SK: `PRODUCT#{brand}#{product}`
   - GSI1PK: `BRAND#{brand}`
   - GSI1SK: `YEAR#{year}#PRODUCT#{product}`
   - EntityType: `PRODUCT`
   - Store: Full nested Product data (with all Sets and Cards)

2. **Set Records**
   - PK: `YEAR#{year}`
   - SK: `PRODUCT#{brand}#{product}#SET#{set_name}`
   - GSI1PK: `BRAND#{brand}`
   - GSI1SK: `YEAR#{year}#PRODUCT#{brand}#{product}#SET#{set_name}`
   - EntityType: `SET`
   - Store: Full nested Set data (with all Cards)

3. **Card Records (one per player)**
   - PK: `YEAR#{year}`
   - SK: `PRODUCT#{brand}#{product}#SET#{set_name}#CARD#{checklist_id}#PLAYER#{player_name}`
   - GSI1PK: `BRAND#{brand}`
   - GSI1SK: `YEAR#{year}#PRODUCT#{brand}#{product}#SET#{set_name}#CARD#{checklist_id}#PLAYER#{player_name}`
   - GSI2PK: `PLAYER#{player_name}`
   - GSI2SK: `YEAR#{year}#PRODUCT#{brand}#{product}#SET#{set_name}#CARD#{checklist_id}`
   - EntityType: `CARD`
   - Store: Full Card data with specific player context

## Access Pattern Mapping

1. **Get all products for a year**: Query PK=`YEAR#{year}` where SK begins_with `PRODUCT#`
2. **Get all products for a brand**: Query GSI1 where GSI1PK=`BRAND#{brand}` and GSI1SK begins_with `YEAR#`
3. **Get products for year+brand**: Query PK=`YEAR#{year}` where SK begins_with `PRODUCT#{brand}#`
4. **Get single product**: Query PK=`YEAR#{year}` and SK=`PRODUCT#{brand}#{product}`
5. **Get all sets for a product**: Query PK=`YEAR#{year}` where SK begins_with `PRODUCT#{brand}#{product}#SET#`
6. **Get single set**: Query PK=`YEAR#{year}` and SK=`PRODUCT#{brand}#{product}#SET#{set_name}`
7. **Get all cards for a set**: Query PK=`YEAR#{year}` where SK begins_with `PRODUCT#{brand}#{product}#SET#{set_name}#CARD#`
8. **Get single card**: Query PK=`YEAR#{year}` where SK begins_with `PRODUCT#{brand}#{product}#SET#{set_name}#CARD#{checklist_id}#`
9. **Get all cards for a player**: Query GSI2 where GSI2PK=`PLAYER#{player_name}`

## Usage Examples

### Saving Data

```python
from app.clients.DynamodbClient import DynamodbClient
from app.models.schema import Product, Set, Card

client = DynamodbClient()

# Save a Product (with full nested data)
product = Product(
    tcdb_id="286423",
    year=2022,
    brand="Topps",
    product="Chrome",
    display_name="2022 Topps Chrome",
    sets=[...]  # Full nested sets and cards
)
client.put_product(product)

# Save a Set
set_obj = Set(
    composite_id="2022#Topps#Chrome#Base",
    name="Base",
    cards=[...]  # Full nested cards
)
client.put_set(set_obj, year=2022, brand="Topps", product="Chrome")

# Save individual cards (creates one record per player)
card = Card(
    checklist_id="1",
    card_name="Joey Votto",
    player=["Joey Votto"],
    team=["Cincinnati Reds"],
    is_rookie=False
)
client.put_card(card, year=2022, brand="Topps", product="Chrome", set_name="Base")

# Batch save multiple cards efficiently
cards = [card1, card2, card3, ...]
client.batch_put_cards(cards, year=2022, brand="Topps", product="Chrome", set_name="Base")
```

### Querying Data

```python
import boto3
from boto3.dynamodb.conditions import Key, Attr

# Initialize DynamoDB client
dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('your-table-name')

# 1. Get all products for 2022
response = table.query(
    KeyConditionExpression=Key('PK').eq('YEAR#2022') & Key('SK').begins_with('PRODUCT#')
)

# 2. Get all Topps products (using GSI1)
response = table.query(
    IndexName='GSI1',
    KeyConditionExpression=Key('GSI1PK').eq('BRAND#Topps')
)

# 3. Get all Topps products for 2022
response = table.query(
    IndexName='GSI1',
    KeyConditionExpression=Key('GSI1PK').eq('BRAND#Topps') & Key('GSI1SK').begins_with('YEAR#2022')
)

# 4. Get specific product
response = table.query(
    KeyConditionExpression=Key('PK').eq('YEAR#2022') & Key('SK').eq('PRODUCT#Topps#Chrome')
)

# 5. Get all sets for a product
response = table.query(
    KeyConditionExpression=Key('PK').eq('YEAR#2022') & Key('SK').begins_with('PRODUCT#Topps#Chrome#SET#')
)

# 6. Get specific set
response = table.query(
    KeyConditionExpression=Key('PK').eq('YEAR#2022') & Key('SK').eq('PRODUCT#Topps#Chrome#SET#Base')
)

# 7. Get all cards for a set
response = table.query(
    KeyConditionExpression=Key('PK').eq('YEAR#2022') & Key('SK').begins_with('PRODUCT#Topps#Chrome#SET#Base#CARD#')
)

# 8. Get specific card (all player records for this card)
response = table.query(
    KeyConditionExpression=Key('PK').eq('YEAR#2022') & Key('SK').begins_with('PRODUCT#Topps#Chrome#SET#Base#CARD#1#')
)

# 9. Get all cards for a player (using GSI2)
response = table.query(
    IndexName='GSI2',
    KeyConditionExpression=Key('GSI2PK').eq('PLAYER#Joey Votto')
)
```

## Important Features

### Multi-Player Card Handling
- For cards with multiple players, one DynamoDB record is created per player
- Each record has the same card data but different GSI2PK for player-based queries
- Cards without players get a record with player_name="UNKNOWN"

### Denormalized Data Storage
- Full nested objects are stored in the `data` field for fast single-query reads
- No need to reconstruct hierarchies via multiple queries
- Trade-off: larger storage footprint for faster read performance

### Batch Operations
- `batch_put_cards()` efficiently handles bulk card inserts
- Automatically chunks requests into DynamoDB's 25-item limit
- Significantly faster than individual `put_item()` calls

### Common Attributes
- All records include `EntityType`, `created_at`, and `updated_at`
- Useful for filtering, debugging, and audit trails

## DynamoDB Table Configuration

Your DynamoDB table should have:

### Primary Index
- Partition Key: `PK` (String)
- Sort Key: `SK` (String)

### GSI1 (Brand-based queries)
- Partition Key: `GSI1PK` (String)
- Sort Key: `GSI1SK` (String)

### GSI2 (Player-based queries)
- Partition Key: `GSI2PK` (String)
- Sort Key: `GSI2SK` (String)

## Performance Considerations

1. **Hot Partitions**: Year-based partitioning may create hot partitions for popular years
2. **GSI Costs**: Each GSI adds storage and write costs
3. **Item Size**: Denormalized data increases item size; monitor DynamoDB's 400KB limit
4. **Query Patterns**: Design supports efficient single-table queries without scans

## Migration Notes

- Old methods (`save_set_record`, `save_checklist_record`, `save_image_record`) have been removed
- New methods use Pydantic models instead of raw dictionaries
- Constructor bug fixed (config parameter handling)
- All methods now return structured data for better error handling and debugging
