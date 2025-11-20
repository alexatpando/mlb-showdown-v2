# DynamoDB Edit Page - Planning

## Overview

Create a comprehensive admin interface for editing records from the DynamoDB "baseball-cards-data" table. The interface will have distinct UI experiences for PRODUCT, SET, and CARD entity types, with entity-specific forms for record selection and editing. All fields including PK/SK can be edited, with proper handling for key changes. The page is currently publicly accessible but can be easily changed to require authentication.

## Requirements

1. **Distinct UI Experiences**: Separate, tailored interfaces for PRODUCT, SET, and CARD editing
2. **Entity-Specific Forms**: Use dropdowns and filters for year/brand/product/set selection
3. **Key Editing**: Allow editing of PK/SK with proper handling (delete old + create new if keys change)
4. **Authentication**: Currently public (no authentication required). To require authentication, uncomment the `withAuth` HOC in `frontend/app/dynamodb-edit/page.tsx`
5. **Data Validation**: Validate EntityType and required fields
6. **Error Handling**: Clear error messages for validation failures and key conflicts

## Implementation

### Backend

1. **DynamoDB Update Functions** (`backend/infra/sam/functions/common/dynamo.py`)
   - `get_item_by_keys()` - Get a single record by PK/SK
   - `put_item()` - Create or update a record
   - `update_item()` - Update non-key fields
   - `delete_item()` - Delete a record

2. **Edit Handler** (`backend/infra/sam/functions/handlers/edit.py`)
   - `get_record()` - GET /record - Retrieve a single record by PK/SK
   - `create_record()` - POST /records - Create a new record
   - `update_record()` - PUT /records - Update a record (handles key mutations)

3. **Router Updates** (`backend/infra/sam/functions/handlers/router.py`)
   - Add routes for GET /record, PUT /records, POST /records
   - Update CORS headers to allow PUT/POST methods

4. **SAM Template** (`backend/infra/sam/template.yaml`)
   - Add DynamoDB permissions: PutItem, UpdateItem, DeleteItem
   - Add CORS methods: PUT, POST
   - Add API Gateway routes

### Frontend

1. **Main Edit Page** (`frontend/app/dynamodb-edit/page.tsx`)
   - Tabbed interface with PRODUCT, SET, and CARD tabs
   - Currently publicly accessible (can be changed to require authentication by uncommenting `withAuth` HOC)

2. **Entity-Specific Editors**
   - `ProductEditor.tsx` - Year → Brand → Product selection
   - `SetEditor.tsx` - Year → Brand → Product → Set selection
   - `CardEditor.tsx` - Year → Brand → Product → Set → Checklist ID → Player selection

3. **Shared Components**
   - `EntitySelector.tsx` - Reusable entity selection dropdowns
   - `RecordForm.tsx` - Generic form for editing DynamoDB records
   - `JsonEditor.tsx` - JSON field editor with syntax highlighting
   - `KeyEditor.tsx` - PK/SK editor with change detection

4. **API Client** (`frontend/lib/api.ts`)
   - `getDynamoRecord(pk, sk)` - Get a single record
   - `updateDynamoRecord(pk, sk, data, oldPk?, oldSk?)` - Update a record
   - `createDynamoRecord(data)` - Create a new record

## Key Features

- **Key Mutation Handling**: When PK/SK changes, the system deletes the old record and creates a new one
- **Entity Type Validation**: Ensures EntityType is PRODUCT, SET, or CARD
- **JSON Editor**: Syntax-highlighted JSON editor for the `data` field
- **Change Detection**: Visual indicators when PK/SK values change
- **Error Handling**: Clear error messages for validation failures

## Configuration

The frontend requires the `NEXT_PUBLIC_DYNAMODB_API_URL` environment variable to be set to the DynamoDB API endpoint URL.

### Getting the API Endpoint URL

The `NEXT_PUBLIC_DYNAMODB_API_URL` should be set to the API Gateway endpoint URL from your SAM deployment.

**Option 1: From SAM Deployment Outputs**
After deploying the SAM stack, you can get the endpoint URL from the CloudFormation outputs:
```bash
cd backend/infra/sam
sam deploy --guided
# Look for the "ApiEndpoint" output value
```

Or query the CloudFormation stack directly:
```bash
aws cloudformation describe-stacks \
  --stack-name baseball-cards-hub \
  --query 'Stacks[0].Outputs[?OutputKey==`ApiEndpoint`].OutputValue' \
  --output text
```

**Option 2: From AWS Console**
1. Go to AWS CloudFormation console
2. Find your stack (e.g., "baseball-cards-hub")
3. Click on the "Outputs" tab
4. Copy the value of "ApiEndpoint"

**Option 3: Use Existing Deployed Endpoint**
If you have an existing deployment, you can use:
```
https://1nu08mpgm4.execute-api.us-east-1.amazonaws.com
```

**Setting the Environment Variable**
Add to your `frontend/.env.local` file:
```
NEXT_PUBLIC_DYNAMODB_API_URL=https://YOUR-API-ID.execute-api.us-east-1.amazonaws.com
```

The endpoint URL format is: `https://{api-id}.execute-api.{region}.amazonaws.com`

## Testing

1. Test PRODUCT editing with year/brand/product selection
2. Test SET editing with full selection chain
3. Test CARD editing with full selection chain including player
4. Test key mutation (changing PK/SK)
5. Test validation errors
6. Test authentication requirement (if enabled)

