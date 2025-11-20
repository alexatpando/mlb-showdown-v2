'use client';

import { useState, useEffect } from 'react';
import { Label } from '@/components/ui/label';
import { Input } from '@/components/ui/input';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import KeyEditor from './KeyEditor';
import JsonEditor from './JsonEditor';

interface RecordFormProps {
  record: any;
  onSave: (record: any) => Promise<void>;
  onCancel?: () => void;
  loading?: boolean;
}

export default function RecordForm({ record, onSave, onCancel, loading = false }: RecordFormProps) {
  const [formData, setFormData] = useState<any>({});
  const [errors, setErrors] = useState<Record<string, string>>({});

  useEffect(() => {
    if (record) {
      setFormData({ ...record });
    }
  }, [record]);

  const handleFieldChange = (field: string, value: any) => {
    setFormData((prev: any) => ({
      ...prev,
      [field]: value,
    }));
    // Clear error for this field
    if (errors[field]) {
      setErrors((prev) => {
        const newErrors = { ...prev };
        delete newErrors[field];
        return newErrors;
      });
    }
  };

  const validate = (): boolean => {
    const newErrors: Record<string, string> = {};

    if (!formData.PK) {
      newErrors.PK = 'PK is required';
    }
    if (!formData.SK) {
      newErrors.SK = 'SK is required';
    }
    if (!formData.EntityType) {
      newErrors.EntityType = 'EntityType is required';
    } else if (!['PRODUCT', 'SET', 'CARD'].includes(formData.EntityType)) {
      newErrors.EntityType = 'EntityType must be PRODUCT, SET, or CARD';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!validate()) {
      return;
    }

    try {
      await onSave(formData);
    } catch (error: any) {
      setErrors({ submit: error.message || 'Failed to save record' });
    }
  };

  const handlePkChange = (pk: string) => {
    handleFieldChange('PK', pk);
  };

  const handleSkChange = (sk: string) => {
    handleFieldChange('SK', sk);
  };

  // Fields that should be shown as simple inputs
  const simpleFields = ['PK', 'SK', 'EntityType', 'GSI1PK', 'GSI1SK', 'GSI2PK', 'GSI2SK', 'created_at', 'updated_at'];
  
  // Get all other fields (excluding data)
  const otherFields = Object.keys(formData).filter(
    (key) => !simpleFields.includes(key) && key !== 'data'
  );

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      <Card>
        <CardHeader>
          <CardTitle>Record Details</CardTitle>
          <CardDescription>Edit DynamoDB record fields</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <KeyEditor
            pk={formData.PK || ''}
            sk={formData.SK || ''}
            onPkChange={handlePkChange}
            onSkChange={handleSkChange}
            showChangedWarning={true}
          />
          {errors.PK && <p className="text-sm text-red-500">{errors.PK}</p>}
          {errors.SK && <p className="text-sm text-red-500">{errors.SK}</p>}

          <div className="space-y-2">
            <Label htmlFor="entityType">EntityType</Label>
            <select
              id="entityType"
              value={formData.EntityType || ''}
              onChange={(e) => handleFieldChange('EntityType', e.target.value)}
              className="w-full rounded-md border border-input bg-transparent px-3 py-2 text-sm"
            >
              <option value="">Select entity type</option>
              <option value="PRODUCT">PRODUCT</option>
              <option value="SET">SET</option>
              <option value="CARD">CARD</option>
            </select>
            {errors.EntityType && <p className="text-sm text-red-500">{errors.EntityType}</p>}
          </div>

          {simpleFields
            .filter((field) => field !== 'PK' && field !== 'SK' && field !== 'EntityType')
            .map((field) => (
              <div key={field} className="space-y-2">
                <Label htmlFor={field}>{field}</Label>
                <Input
                  id={field}
                  value={formData[field] || ''}
                  onChange={(e) => handleFieldChange(field, e.target.value)}
                />
                {errors[field] && <p className="text-sm text-red-500">{errors[field]}</p>}
              </div>
            ))}

          {otherFields.map((field) => (
            <div key={field} className="space-y-2">
              <Label htmlFor={field}>{field}</Label>
              <Input
                id={field}
                value={formData[field] || ''}
                onChange={(e) => handleFieldChange(field, e.target.value)}
              />
            </div>
          ))}

          <div className="space-y-2">
            <JsonEditor
              label="Data (JSON)"
              value={formData.data || {}}
              onChange={(value) => handleFieldChange('data', value)}
            />
          </div>

          {errors.submit && (
            <div className="text-sm text-red-500">{errors.submit}</div>
          )}
        </CardContent>
      </Card>

      <div className="flex justify-end space-x-2">
        {onCancel && (
          <Button type="button" variant="outline" onClick={onCancel} disabled={loading}>
            Cancel
          </Button>
        )}
        <Button type="submit" disabled={loading}>
          {loading ? 'Saving...' : 'Save'}
        </Button>
      </div>
    </form>
  );
}

