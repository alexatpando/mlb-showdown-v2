'use client';

import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import ProductEditor from '@/components/dynamodb/ProductEditor';
import SetEditor from '@/components/dynamodb/SetEditor';
import CardEditor from '@/components/dynamodb/CardEditor';
// import { withAuth } from '@/lib/auth'; // Uncomment to require authentication

function DynamoDBEditPage() {
  return (
    <div className="container mx-auto px-4 py-8 max-w-6xl">
      <Card className="mb-6">
        <CardHeader>
          <CardTitle>DynamoDB Record Editor</CardTitle>
          <CardDescription>
            Edit records from the baseball-cards-data table. Select an entity type and use the dropdowns to find and edit records.
          </CardDescription>
        </CardHeader>
      </Card>

      <Tabs defaultValue="product" className="space-y-4">
        <TabsList className="grid w-full grid-cols-3">
          <TabsTrigger value="product">Product</TabsTrigger>
          <TabsTrigger value="set">Set</TabsTrigger>
          <TabsTrigger value="card">Card</TabsTrigger>
        </TabsList>

        <TabsContent value="product">
          <ProductEditor />
        </TabsContent>

        <TabsContent value="set">
          <SetEditor />
        </TabsContent>

        <TabsContent value="card">
          <CardEditor />
        </TabsContent>
      </Tabs>
    </div>
  );
}

// Export without authentication (public access)
export default DynamoDBEditPage;

// To require authentication, change to:
// export default withAuth(DynamoDBEditPage);

