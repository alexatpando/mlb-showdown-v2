import Link from 'next/link';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';

export default function HomePage() {
  return (
    <div className="container mx-auto px-4 py-12">
      {/* Hero Section */}
      <div className="text-center mb-16">
        <h1 className="text-5xl font-bold mb-4">MLB Showdown</h1>
        <p className="text-xl text-muted-foreground mb-8">
          Browse cards, build teams, and play live games with digital MLB Showdown cards
        </p>
        <div className="flex gap-4 justify-center">
          <Link href="/cards" suppressHydrationWarning>
            <Button size="lg">Browse Cards</Button>
          </Link>
          <Link href="/teams" suppressHydrationWarning>
            <Button size="lg" variant="outline">Build Teams</Button>
          </Link>
          <Link href="/games" suppressHydrationWarning>
            <Button size="lg" variant="outline">Play Games</Button>
          </Link>
        </div>
      </div>

      {/* Features */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-16">
        <Card>
          <CardHeader>
            <CardTitle>Browse Cards</CardTitle>
            <CardDescription>
              Explore player cards from all MLB Showdown sets
            </CardDescription>
          </CardHeader>
          <CardContent>
            <p className="text-sm text-muted-foreground">
              Search and filter through hundreds of player cards. View detailed
              statistics, charts, and player information.
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Build Teams</CardTitle>
            <CardDescription>Create and manage your roster</CardDescription>
          </CardHeader>
          <CardContent>
            <p className="text-sm text-muted-foreground">
              Create your team within the 5000 point limit, set lineups, assign 
              positions, and manage your roster with drag-and-drop simplicity.
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Play Games</CardTitle>
            <CardDescription>Live gameplay with real-time updates</CardDescription>
          </CardHeader>
          <CardContent>
            <p className="text-sm text-muted-foreground">
              Create live games with real-time WebSocket gameplay, dice rolling,
              and automatic chart resolution. Play against friends locally or online.
            </p>
          </CardContent>
        </Card>
      </div>

      {/* About */}
      <div className="max-w-3xl mx-auto">
        <h2 className="text-3xl font-bold mb-4">About MLB Showdown</h2>
        <div className="prose prose-neutral dark:prose-invert">
          <p>
            MLB Showdown is a baseball card game that lets you manage and play games
            with your favorite MLB players. Each player card features authentic
            statistics converted into game mechanics.
          </p>
          <p>
            This digital version brings the classic card game to the web, making it
            easy to browse cards, build teams, and play against friends online or
            locally.
          </p>
        </div>
      </div>
    </div>
  );
}
