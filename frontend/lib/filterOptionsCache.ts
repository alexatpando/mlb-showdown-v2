/**
 * Cache utility for filter options.
 * Uses localStorage to cache filter options with expiration times.
 * Since filter options don't change frequently, we cache them to reduce API calls.
 */

const CACHE_PREFIX = 'mlb-showdown-filter-options:'
const CACHE_VERSION = '1'

// Cache expiration times (in milliseconds)
const CACHE_EXPIRY = {
  years: 24 * 60 * 60 * 1000, // 24 hours - years rarely change
  brands: 24 * 60 * 60 * 1000, // 24 hours - brands per year rarely change
  products: 24 * 60 * 60 * 1000, // 24 hours - products per year/brand rarely change
  sets: 24 * 60 * 60 * 1000, // 24 hours - sets per product rarely change
  checklistIds: 12 * 60 * 60 * 1000, // 12 hours - checklist IDs per set rarely change
  players: 7 * 24 * 60 * 60 * 1000, // 7 days - players rarely change
}

interface CacheEntry<T> {
  data: T
  timestamp: number
  version: string
}

function getCacheKey(type: string, ...params: (string | number | undefined)[]): string {
  const key = params.filter(p => p !== undefined && p !== null).join(':')
  return `${CACHE_PREFIX}${type}:${key ? `${key}:` : ''}v${CACHE_VERSION}`
}

function getCached<T>(cacheKey: string, expiryMs: number): T | null {
  try {
    const cached = localStorage.getItem(cacheKey)
    if (!cached) return null

    const entry: CacheEntry<T> = JSON.parse(cached)
    
    // Check version
    if (entry.version !== CACHE_VERSION) {
      localStorage.removeItem(cacheKey)
      return null
    }

    // Check expiration
    const age = Date.now() - entry.timestamp
    if (age > expiryMs) {
      localStorage.removeItem(cacheKey)
      return null
    }

    return entry.data
  } catch (e) {
    console.warn('Failed to read from cache:', e)
    return null
  }
}

function setCached<T>(cacheKey: string, data: T): void {
  try {
    const entry: CacheEntry<T> = {
      data,
      timestamp: Date.now(),
      version: CACHE_VERSION,
    }
    localStorage.setItem(cacheKey, JSON.stringify(entry))
  } catch (e) {
    console.warn('Failed to write to cache:', e)
    // If localStorage is full, try to clear old entries
    try {
      clearExpiredCache()
      localStorage.setItem(cacheKey, JSON.stringify({
        data,
        timestamp: Date.now(),
        version: CACHE_VERSION,
      }))
    } catch (e2) {
      console.warn('Failed to write to cache after cleanup:', e2)
    }
  }
}

function clearExpiredCache(): void {
  try {
    const keys = Object.keys(localStorage)
    const now = Date.now()
    
    for (const key of keys) {
      if (key.startsWith(CACHE_PREFIX)) {
        try {
          const cached = localStorage.getItem(key)
          if (cached) {
            const entry: CacheEntry<any> = JSON.parse(cached)
            // Use longest expiry time to be safe
            const maxAge = Math.max(...Object.values(CACHE_EXPIRY))
            if (entry.version !== CACHE_VERSION || (now - entry.timestamp) > maxAge) {
              localStorage.removeItem(key)
            }
          }
        } catch (e) {
          // Invalid entry, remove it
          localStorage.removeItem(key)
        }
      }
    }
  } catch (e) {
    console.warn('Failed to clear expired cache:', e)
  }
}

/**
 * Cache wrapper for filter options fetch functions.
 * Checks cache first, then fetches from API if cache miss or expired.
 */
export async function withCache<T>(
  type: keyof typeof CACHE_EXPIRY,
  cacheKeyParams: (string | number | undefined)[],
  fetchFn: () => Promise<T>
): Promise<T> {
  const cacheKey = getCacheKey(type, ...cacheKeyParams)
  const expiry = CACHE_EXPIRY[type]

  // Try cache first
  const cached = getCached<T>(cacheKey, expiry)
  if (cached !== null) {
    return cached
  }

  // Cache miss or expired, fetch from API
  const data = await fetchFn()
  
  // Cache the result
  setCached(cacheKey, data)
  
  return data
}

/**
 * Clear all filter options cache.
 */
export function clearFilterOptionsCache(): void {
  try {
    const keys = Object.keys(localStorage)
    for (const key of keys) {
      if (key.startsWith(CACHE_PREFIX)) {
        localStorage.removeItem(key)
      }
    }
  } catch (e) {
    console.warn('Failed to clear filter options cache:', e)
  }
}

/**
 * Preload common filter options into cache.
 * Useful for warming the cache on app load.
 */
export async function preloadFilterOptions(
  fetchYears: () => Promise<number[]>,
  fetchPlayers: () => Promise<string[]>
): Promise<void> {
  try {
    // Preload years and players (no dependencies)
    await Promise.all([
      withCache('years', [], fetchYears),
      withCache('players', [], fetchPlayers),
    ])
  } catch (e) {
    console.warn('Failed to preload filter options:', e)
  }
}










