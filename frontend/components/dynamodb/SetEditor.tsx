'use client';

import { useState, useEffect } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Skeleton } from '@/components/ui/skeleton';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { AlertCircle } from 'lucide-react';
import EntitySelector from './EntitySelector';
import RecordForm from './RecordForm';
import { api } from '@/lib/api';

export default function SetEditor() {
  const [year, setYear] = useState<number | undefined>();
  const [brand, setBrand] = useState<string | undefined>();
  const [product, setProduct] = useState<string | undefined>();
  const [set, setSet] = useState<string | undefined>();
  const [record, setRecord] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (year && brand && product && set) {
      loadRecord();
    } else {
      setRecord(null);
    }
  }, [year, brand, product, set]);

  const loadRecord = async () => {
    if (!year || !brand || !product || !set) return;

    try {
      setLoading(true);
      setError(null);

      const pk = `YEAR#${year}`;
      const sk = `PRODUCT#${brand}#${product}#SET#${set}`;

      const data = await api.getDynamoRecord(pk, sk);
      if (data?.item) {
        setRecord(data.item);
      } else {
        setRecord(null);
        setError('Set not found');
      }
    } catch (err: any) {
      setError(err?.message || 'Failed to load set');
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
      alert('Set updated successfully');

      if (oldPk !== newPk || oldSk !== newSk) {
        const skMatch = newSk.match(/^PRODUCT#(.+?)#(.+?)#SET#(.+)$/);
        if (skMatch) {
          const newBrand = skMatch[1];
          const newProduct = skMatch[2];
          const newSet = skMatch[3];
          const pkMatch = newPk.match(/^YEAR#(\d+)$/);
          if (pkMatch) {
            const newYear = parseInt(pkMatch[1]);
            setYear(newYear);
            setBrand(newBrand);
            setProduct(newProduct);
            setSet(newSet);
          }
        }
      }
    } catch (err: any) {
      const message = err?.message || 'Failed to save set';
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
          <CardTitle>Set Editor</CardTitle>
          <CardDescription>Select and edit a SET record</CardDescription>
        </CardHeader>
        <CardContent>
          <EntitySelector
            year={year}
            brand={brand}
            product={product}
            set={set}
            onYearChange={setYear}
            onBrandChange={setBrand}
            onProductChange={setProduct}
            onSetChange={setSet}
            maxLevel="set"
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

      {!loading && !error && !record && year && brand && product && set && (
        <Alert>
          <AlertCircle className="h-4 w-4" />
          <AlertDescription>Set not found. Create a new record to add it.</AlertDescription>
        </Alert>
      )}
    </div>
  );
}

