# MLB Showdown Frontend

Next.js frontend for the MLB Showdown card game application.

## Features

- **Card Browsing**: Search, filter, and browse MLB Showdown player cards
- **Card Details**: View detailed card information and statistics
- **Responsive Design**: Mobile-friendly interface built with Tailwind CSS
- **Modern UI**: Beautiful components powered by Shadcn UI

## Tech Stack

- **Next.js 15**: React framework with App Router
- **TypeScript**: Type-safe development
- **Tailwind CSS**: Utility-first styling
- **Shadcn UI**: High-quality React components
- **React Query**: Data fetching and caching (coming soon)

## Getting Started

### Prerequisites

- Node.js 18+ 
- npm or yarn

### Installation

1. Install dependencies:
   ```bash
   npm install
   ```

2. Configure environment variables:
   ```bash
   cp .env.local.example .env.local
   # Edit .env.local with your API URL
   ```

3. Run the development server:
   ```bash
   npm run dev
   ```

4. Open [http://localhost:3000](http://localhost:3000) in your browser.

## Project Structure

```
frontend/
├── app/                    # Next.js App Router pages
│   ├── cards/             # Card browsing and details
│   ├── layout.tsx         # Root layout
│   └── page.tsx           # Home page
├── components/            # React components
│   ├── ui/               # Shadcn UI components
│   ├── cards/            # Card-specific components
│   └── layout/           # Layout components
├── lib/                  # Utilities and helpers
│   ├── api.ts           # API client
│   └── utils.ts         # Utility functions
└── public/              # Static assets
```

## Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run start` - Start production server
- `npm run lint` - Run ESLint
- `npm run type-check` - Run TypeScript compiler check

## Development

### Adding New Components

Use Shadcn CLI to add components:

```bash
npx shadcn@latest add <component-name>
```

Available components: https://ui.shadcn.com/docs/components

### API Integration

The app communicates with the FastAPI backend via the API client in `lib/api.ts`.

Example usage:

```typescript
import { api } from '@/lib/api';

// Get cards with filters
const response = await api.getCards({
  player_type: 'HITTER',
  set_id: 1,
  page: 1,
});

// Get specific card
const card = await api.getCard(123);
```

### Environment Variables

- `NEXT_PUBLIC_API_URL`: Backend API URL for authenticated endpoints (default: http://localhost:8000/api)
- `NEXT_PUBLIC_CARDS_API_BASE`: Public cards API Gateway endpoint (default: https://mlb-api.pando.codes)

## Deployment

### Build for Production

```bash
npm run build
npm run start
```

### Deploying to Vercel

The easiest way to deploy is using the [Vercel Platform](https://vercel.com):

```bash
npm i -g vercel
vercel
```

Make sure to set the following environment variables in your Vercel project settings:
- `NEXT_PUBLIC_API_URL`: Backend API URL for authenticated endpoints
- `NEXT_PUBLIC_CARDS_API_BASE`: Public cards API Gateway endpoint (defaults to https://mlb-api.pando.codes)

## Contributing

1. Create a feature branch
2. Make your changes
3. Test thoroughly
4. Submit a pull request

## License

MIT License - see LICENSE file for details
