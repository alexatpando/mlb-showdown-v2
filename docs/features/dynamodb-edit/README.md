# DynamoDB Edit Page - Quick Start

## Configuration

### Environment Variable

The frontend requires the `NEXT_PUBLIC_DYNAMODB_API_URL` environment variable to be set to your DynamoDB API Gateway endpoint URL.

**Where to get the API endpoint URL:**

1. **From SAM Deployment Outputs** (recommended):
   ```bash
   cd backend/infra/sam
   sam deploy --guided
   # Look for the "ApiEndpoint" output value
   ```

2. **From CloudFormation Stack**:
   ```bash
   aws cloudformation describe-stacks \
     --stack-name baseball-cards-hub \
     --query 'Stacks[0].Outputs[?OutputKey==`ApiEndpoint`].OutputValue' \
     --output text
   ```

3. **From AWS Console**:
   - Go to CloudFormation → Find your stack → Outputs tab
   - Copy the "ApiEndpoint" value

4. **Use Existing Deployed Endpoint** (if already deployed):
   ```
   https://1nu08mpgm4.execute-api.us-east-1.amazonaws.com
   ```

**Set the environment variable:**

Create or edit `frontend/.env.local`:
```bash
NEXT_PUBLIC_DYNAMODB_API_URL=https://YOUR-API-ID.execute-api.us-east-1.amazonaws.com
```

**Example:**
```
NEXT_PUBLIC_DYNAMODB_API_URL=https://1nu08mpgm4.execute-api.us-east-1.amazonaws.com
```

## Usage

1. Navigate to `/dynamodb-edit` in your frontend application
2. Select the entity type tab (Product, Set, or Card)
   
   **Note:** The page is currently publicly accessible. To require authentication, see the "Authentication" section below.
4. Use the dropdowns to select the entity you want to edit
5. The record will load and you can edit all fields
6. Click "Save" to update the record

## Features

- **Product Editor**: Edit PRODUCT records (Year → Brand → Product)
- **Set Editor**: Edit SET records (Year → Brand → Product → Set)
- **Card Editor**: Edit CARD records (Year → Brand → Product → Set → Checklist ID → Player)

## Key Editing

When editing PK or SK values:
- The system will delete the old record and create a new one
- A warning will be displayed before saving
- The selection dropdowns will update to reflect the new keys

## Troubleshooting

**"Failed to load" errors:**
- Check that `NEXT_PUBLIC_DYNAMODB_API_URL` is set correctly
- Verify the SAM stack is deployed
- Check that the API Gateway endpoint is accessible

**CORS errors:**
- Ensure the SAM template has CORS configured for PUT/POST methods
- Check that your frontend origin is allowed (currently set to `*`)

**Authentication errors:**
- Make sure you're logged in (if authentication is enabled)
- The page requires authentication via `withAuth` HOC (if enabled)

## Authentication

The page is currently **publicly accessible**. To require authentication:

1. Open `frontend/app/dynamodb-edit/page.tsx`
2. Uncomment the import: `import { withAuth } from '@/lib/auth';`
3. Change the export to: `export default withAuth(DynamoDBEditPage);`
4. Comment out the current export line

This will require users to be logged in before accessing the edit page.

