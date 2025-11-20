'use client';

import { useEffect, useState } from 'react';
import { api, TeamValidation } from '@/lib/api';
import { Card } from '@/components/ui/card';
import { CheckCircle2, AlertCircle, AlertTriangle } from 'lucide-react';

interface ValidationPanelProps {
  teamId: number;
}

export default function ValidationPanel({ teamId }: ValidationPanelProps) {
  const [validation, setValidation] = useState<TeamValidation | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadValidation();
  }, [teamId]);

  const loadValidation = async () => {
    try {
      setLoading(true);
      const result = await api.validateTeam(teamId);
      setValidation(result);
    } catch (err) {
      console.error('Failed to validate team:', err);
    } finally {
      setLoading(false);
    }
  };

  if (loading || !validation) {
    return (
      <Card className="p-6">
        <p className="text-gray-600">Loading validation...</p>
      </Card>
    );
  }

  return (
    <Card className="p-6">
      <div className="flex items-center justify-between mb-4">
        <div>
          <p className="text-sm text-gray-600 mb-1">Team Status</p>
          <p className="text-2xl font-bold">
            {validation.is_valid ? (
              <span className="text-green-600 flex items-center gap-2">
                <CheckCircle2 className="w-6 h-6" />
                Valid
              </span>
            ) : (
              <span className="text-red-600 flex items-center gap-2">
                <AlertCircle className="w-6 h-6" />
                Invalid
              </span>
            )}
          </p>
        </div>
      </div>

      {validation.errors.length > 0 && (
        <div className="space-y-2 mb-4">
          {validation.errors.map((error, index) => (
            <div
              key={index}
              className="flex items-start gap-2 text-sm text-red-700 bg-red-50 p-2 rounded"
            >
              <AlertCircle className="w-4 h-4 mt-0.5 flex-shrink-0" />
              <span>{error}</span>
            </div>
          ))}
        </div>
      )}

      {validation.warnings.length > 0 && (
        <div className="space-y-2">
          {validation.warnings.map((warning, index) => (
            <div
              key={index}
              className="flex items-start gap-2 text-sm text-yellow-700 bg-yellow-50 p-2 rounded"
            >
              <AlertTriangle className="w-4 h-4 mt-0.5 flex-shrink-0" />
              <span>{warning}</span>
            </div>
          ))}
        </div>
      )}

      {validation.is_valid && validation.warnings.length === 0 && (
        <p className="text-sm text-green-700 bg-green-50 p-2 rounded">
          Team is ready to play!
        </p>
      )}
    </Card>
  );
}

