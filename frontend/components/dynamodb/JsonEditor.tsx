'use client';

import { useState, useEffect } from 'react';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import { Button } from '@/components/ui/button';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { AlertCircle, CheckCircle2 } from 'lucide-react';

interface JsonEditorProps {
  label?: string;
  value: any;
  onChange: (value: any) => void;
  className?: string;
}

export default function JsonEditor({ label, value, onChange, className }: JsonEditorProps) {
  const [textValue, setTextValue] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [isValid, setIsValid] = useState(true);

  useEffect(() => {
    try {
      const jsonString = JSON.stringify(value, null, 2);
      setTextValue(jsonString);
      setError(null);
      setIsValid(true);
    } catch (e) {
      setError('Failed to serialize value');
      setIsValid(false);
    }
  }, [value]);

  const handleChange = (newText: string) => {
    setTextValue(newText);
    try {
      const parsed = JSON.parse(newText);
      onChange(parsed);
      setError(null);
      setIsValid(true);
    } catch (e) {
      setError('Invalid JSON');
      setIsValid(false);
    }
  };

  const handleFormat = () => {
    try {
      const parsed = JSON.parse(textValue);
      const formatted = JSON.stringify(parsed, null, 2);
      setTextValue(formatted);
      onChange(parsed);
      setError(null);
      setIsValid(true);
    } catch (e) {
      setError('Cannot format invalid JSON');
    }
  };

  return (
    <div className={className}>
      {label && <Label htmlFor="json-editor">{label}</Label>}
      <div className="space-y-2">
        <div className="relative">
          <Textarea
            id="json-editor"
            value={textValue}
            onChange={(e) => handleChange(e.target.value)}
            className={`font-mono text-sm min-h-[200px] ${!isValid ? 'border-red-500' : ''}`}
            placeholder="Enter JSON..."
          />
          <div className="absolute top-2 right-2">
            {isValid ? (
              <CheckCircle2 className="h-4 w-4 text-green-500" />
            ) : (
              <AlertCircle className="h-4 w-4 text-red-500" />
            )}
          </div>
        </div>
        {error && (
          <Alert variant="destructive">
            <AlertCircle className="h-4 w-4" />
            <AlertDescription>{error}</AlertDescription>
          </Alert>
        )}
        <Button type="button" variant="outline" size="sm" onClick={handleFormat}>
          Format JSON
        </Button>
      </div>
    </div>
  );
}

