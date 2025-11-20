'use client';

import { useState, useEffect } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Skeleton } from '@/components/ui/skeleton';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { AlertCircle } from 'lucide-react';
import EntitySelector from './EntitySelector';
import RecordForm from './RecordForm';
import { api } from '@/lib/api';

export default function ProductEditor() {
  const [year, setYear] = useState<number | undefined>();
  const [brand, setBrand] = useState<string | undefined>();
  const [product, setProduct] = useState<string | undefined>();
  const [record, setRecord] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (year && brand && product) {
      loadRecord();
    } else {
      setRecord(null);
    }
  }, [year, brand, product]);

  const loadRecord = async () => {
    if (!year || !brand || !product) return;

    try {
      setLoading(true);
      setError(null);

      const pk = `YEAR#${year}`;
      const sk = `PRODUCT#${brand}#${product}`;

      const data = await api.getDynamoRecord(pk, sk);
      if (data?.item) {
        setRecord(data.item);
      } else {
        setRecord(null);
        setError('Product not found');
      }
    } catch (err: any) {
      setError(err?.message || 'Failed to load product');
      setRecord(null);
    } finally {
      setLoading(false);
    }
  };

  const handleSave = async (updatedRecord: any) => {
    try {
      setSaving(true);
      setError(null);

      const oldPk = record?.PK;
      const oldSk = record?.SK;
      const newPk = updatedRecord.PK;
      const newSk = updatedRecord.SK;

      const data = await api.updateDynamoRecord(
        newPk,
        newSk,
        updatedRecord,
        oldPk,
        oldSk
      );

      setRecord(data?.item);
      alert('Product updated successfully');

      if (oldPk !== newPk || oldSk !== newSk) {
        const skMatch = newSk.match(/^PRODUCT#(.+?)#(.+)$/);
        if (skMatch) {
          const newBrand = skMatch[1];
          const newProduct = skMatch[2];
          const pkMatch = newPk.match(/^YEAR#(\d+)$/);
          if (pkMatch) {
            const newYear = parseInt(pkMatch[1]);
            setYear(newYear);
            setBrand(newBrand);
            setProduct(newProduct);
          }
        }
      }
    } catch (err: any) {
      const message = err?.message || 'Failed to save product';
      setError(message);
      alert(message);
      throw err;
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="space-y-6">
      <Card>
        <CardHeader>
          <CardTitle>Product Editor</CardTitle>
          <CardDescription>Select and edit a PRODUCT record</CardDescription>
        </CardHeader>
        <CardContent>
          <EntitySelector
            year={year}
            brand={brand}
            product={product}
            onYearChange={setYear}
            onBrandChange={setBrand}
            onProductChange={setProduct}
            maxLevel="product"
          />
        </CardContent>
      </Card>

      {loading && (
        <Card>
          <CardContent className="pt-6">
            <Skeleton className="h-32 w-full" />
          </CardContent>
        </Card>
      )}

      {error && !loading && (
        <Alert variant="destructive">
          <AlertCircle className="h-4 w-4" />
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}

      {!loading && !error && record && (
        <RecordForm
          record={record}
          onSave={handleSave}
          loading={saving}
        />
      )}

      {!loading && !error && !record && year && brand && product && (
        <Alert>
          <AlertCircle className="h-4 w-4" />
          <AlertDescription>Product not found. Create a new record to add it.</AlertDescription>
        </Alert>
      )}
    </div>
  );
}

