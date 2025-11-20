'use client';

import { withAuth } from '@/lib/auth';
import TeamImport from '@/components/teams/TeamImport';

function TeamImportPage() {
  return (
    <div className="container mx-auto px-4 py-8">
      <div className="max-w-2xl mx-auto">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">Import Team</h1>
          <p className="text-gray-600 mt-2">
            Upload a team JSON file to import a shared team
          </p>
        </div>

        <TeamImport />
      </div>
    </div>
  );
}

export default withAuth(TeamImportPage);

