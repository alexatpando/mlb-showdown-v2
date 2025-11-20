'use client';

import Link from 'next/link';
import { useAuth } from '@/lib/auth';
import { Button } from '@/components/ui/button';

export default function Navigation() {
  const { user, isAuthenticated, logout } = useAuth();

  return (
    <nav className="border-b bg-white dark:bg-card shadow-sm dark:border-border">
      <div className="container mx-auto px-4">
        <div className="flex items-center justify-between h-16">
          {/* Logo and main navigation */}
          <div className="flex items-center space-x-8">
            <Link 
              href="/" 
              className="text-xl font-bold text-gray-900 dark:text-foreground"
              suppressHydrationWarning
            >
              MLB Showdown
            </Link>
            
            <div className="hidden md:flex space-x-6">
              <Link
                href="/cards"
                className="text-gray-700 dark:text-foreground/80 hover:text-gray-900 dark:hover:text-foreground transition-colors"
                suppressHydrationWarning
              >
                Browse Cards
              </Link>
              
              {isAuthenticated && (
                <>
                  <Link
                    href="/teams"
                    className="text-gray-700 dark:text-foreground/80 hover:text-gray-900 dark:hover:text-foreground transition-colors"
                    suppressHydrationWarning
                  >
                    My Teams
                  </Link>
                  <Link
                    href="/games"
                    className="text-gray-700 dark:text-foreground/80 hover:text-gray-900 dark:hover:text-foreground transition-colors"
                    suppressHydrationWarning
                  >
                    Games
                  </Link>
                </>
              )}
            </div>
          </div>

          {/* User menu */}
          <div className="flex items-center space-x-4">
            {isAuthenticated ? (
              <>
                <span className="text-sm text-gray-600 dark:text-foreground/70">
                  Welcome, <span className="font-medium">{user?.username}</span>
                </span>
                <Button
                  variant="outline"
                  size="sm"
                  onClick={logout}
                >
                  Logout
                </Button>
              </>
            ) : (
              <div className="flex items-center space-x-2">
                <Link href="/auth/login" suppressHydrationWarning>
                  <Button variant="outline" size="sm">
                    Login
                  </Button>
                </Link>
                <Link href="/auth/register" suppressHydrationWarning>
                  <Button size="sm">
                    Sign Up
                  </Button>
                </Link>
              </div>
            )}
          </div>
        </div>
      </div>
    </nav>
  );
}

