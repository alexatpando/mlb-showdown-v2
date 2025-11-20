'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { api, TeamImport as TeamImportData } from '@/lib/api';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Upload } from 'lucide-react';

export default function TeamImport() {
  const router = useRouter();
  const [file, setFile] = useState<File | null>(null);
  const [importing, setImporting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
      setError(null);
    }
  };

  const handleImport = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) return;

    try {
      setImporting(true);
      setError(null);

      // Read file content
      const content = await file.text();
      const exportData = JSON.parse(content);

      // Prepare import data
      const importData: TeamImportData = {
        team_name: exportData.team.name + ' (Imported)',
        description: exportData.team.description,
        player_card_ids: exportData.roster.map((r: any) => r.player_card_id),
        lineup_data: exportData.roster.reduce((acc: any, r: any) => {
          acc[r.player_card_id] = {
            batting_order: r.batting_order,
            position: r.position,
            is_starter: r.is_starter,
          };
          return acc;
        }, {}),
      };

      // Import team
      const team = await api.importTeam(importData);
      router.push(`/teams/${team.id}`);
    } catch (err: any) {
      setError(err.message || 'Failed to import team. Please check the file format.');
    } finally {
      setImporting(false);
    }
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle>Import Team</CardTitle>
        <CardDescription>
          Upload a team JSON file to import a team
        </CardDescription>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleImport} className="space-y-4">
          {error && (
            <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded">
              {error}
            </div>
          )}

          <div className="space-y-2">
            <Label htmlFor="file">Team JSON File</Label>
            <Input
              id="file"
              type="file"
              accept=".json"
              onChange={handleFileChange}
              required
            />
          </div>

          <Button type="submit" disabled={!file || importing} className="w-full">
            <Upload className="w-4 h-4 mr-2" />
            {importing ? 'Importing...' : 'Import Team'}
          </Button>
        </form>
      </CardContent>
    </Card>
  );
}

