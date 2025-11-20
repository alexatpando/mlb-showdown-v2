'use client';

import { useState, useEffect } from 'react';
import { Label } from '@/components/ui/label';
import { Input } from '@/components/ui/input';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { AlertCircle } from 'lucide-react';

interface KeyEditorProps {
  pk: string;
  sk: string;
  onPkChange: (pk: string) => void;
  onSkChange: (sk: string) => void;
  showChangedWarning?: boolean;
}

export default function KeyEditor({
  pk,
  sk,
  onPkChange,
  onSkChange,
  showChangedWarning = false,
}: KeyEditorProps) {
  const [originalPk, setOriginalPk] = useState(pk);
  const [originalSk, setOriginalSk] = useState(sk);
  const [pkChanged, setPkChanged] = useState(false);
  const [skChanged, setSkChanged] = useState(false);

  useEffect(() => {
    setOriginalPk(pk);
    setOriginalSk(sk);
    setPkChanged(false);
    setSkChanged(false);
  }, [pk, sk]);

  const handlePkChange = (value: string) => {
    setPkChanged(value !== originalPk);
    onPkChange(value);
  };

  const handleSkChange = (value: string) => {
    setSkChanged(value !== originalSk);
    onSkChange(value);
  };

  const keysChanged = pkChanged || skChanged;

  return (
    <div className="space-y-4">
      <div className="space-y-2">
        <Label htmlFor="pk">PK (Partition Key)</Label>
        <Input
          id="pk"
          value={pk}
          onChange={(e) => handlePkChange(e.target.value)}
          className={pkChanged ? 'border-orange-500' : ''}
        />
        {pkChanged && (
          <p className="text-sm text-muted-foreground">
            Original: {originalPk}
          </p>
        )}
      </div>

      <div className="space-y-2">
        <Label htmlFor="sk">SK (Sort Key)</Label>
        <Input
          id="sk"
          value={sk}
          onChange={(e) => handleSkChange(e.target.value)}
          className={skChanged ? 'border-orange-500' : ''}
        />
        {skChanged && (
          <p className="text-sm text-muted-foreground">
            Original: {originalSk}
          </p>
        )}
      </div>

      {showChangedWarning && keysChanged && (
        <Alert variant="default" className="border-orange-500 bg-orange-50 dark:bg-orange-950">
          <AlertCircle className="h-4 w-4 text-orange-600" />
          <AlertDescription className="text-orange-800 dark:text-orange-200">
            Changing the PK or SK will delete the old record and create a new one. This action cannot be undone.
          </AlertDescription>
        </Alert>
      )}
    </div>
  );
}

