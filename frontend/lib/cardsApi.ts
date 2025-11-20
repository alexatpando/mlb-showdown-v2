import { withCache } from './filterOptionsCache';

// Default to custom domain API Gateway endpoint if env var is not set
const DEFAULT_BASE = (process.env.NEXT_PUBLIC_CARDS_API_BASE || 'https://mlb-api.pando.codes').trim();
export const CARDS_API_BASE = DEFAULT_BASE.replace(/\/$/, '');

function buildURL(path: string, params: Record<string, string | number | undefined>) {
  const url = new URL(path, `${CARDS_API_BASE}/`);
  Object.entries(params).forEach(([k, v]) => {
    if (v !== undefined && v !== null && `${v}` !== '') url.searchParams.set(k, String(v));
  });
  return url.toString();
}

// Enhanced error class for API errors
export class ApiError extends Error {
  constructor(
    message: string,
    public url: string,
    public status?: number,
    public statusText?: string,
    public responseBody?: any
  ) {
    super(message);
    this.name = 'ApiError';
  }

  toString(): string {
    let errorMsg = `${this.message}`;
    if (this.status) {
      errorMsg += ` (HTTP ${this.status}${this.statusText ? ` ${this.statusText}` : ''})`;
    }
    errorMsg += `\nURL: ${this.url}`;
    if (this.responseBody) {
      try {
        const bodyStr = typeof this.responseBody === 'string' 
          ? this.responseBody 
          : JSON.stringify(this.responseBody, null, 2);
        errorMsg += `\nResponse: ${bodyStr}`;
      } catch {
        errorMsg += `\nResponse: [Unable to stringify]`;
      }
    }
    return errorMsg;
  }
}

// Helper function to handle fetch errors with detailed information
async function fetchWithErrorHandling(url: string, options: RequestInit = {}): Promise<Response> {
  try {
    const res = await fetch(url, { ...options, cache: 'no-store' });
    
    if (!res.ok) {
      let responseBody: any = null;
      try {
        const contentType = res.headers.get('content-type');
        if (contentType?.includes('application/json')) {
          responseBody = await res.json();
        } else {
          responseBody = await res.text();
        }
      } catch {
        // Failed to parse response body, ignore
      }
      
      throw new ApiError(
        `Request failed`,
        url,
        res.status,
        res.statusText,
        responseBody
      );
    }
    
    return res;
  } catch (error) {
    // Handle network errors (CORS, connection refused, etc.)
    if (error instanceof ApiError) {
      throw error;
    }
    
    // Network or other fetch errors
    const errorMessage = error instanceof Error ? error.message : 'Unknown error';
    throw new ApiError(
      `Network error: ${errorMessage}`,
      url,
      undefined,
      undefined,
      undefined
    );
  }
}

export async function fetchProducts(year: number, brand?: string, limit?: number, nextToken?: string) {
  const url = buildURL('/products', { year, brand, limit, nextToken });
  const res = await fetchWithErrorHandling(url, { method: 'GET' });
  return res.json();
}

export async function fetchProduct(year: number, brand: string, product: string) {
  const url = buildURL('/product', { year, brand, product });
  const res = await fetchWithErrorHandling(url, { method: 'GET' });
  return res.json();
}

export async function fetchSets(year: number, brand: string, product: string, limit?: number, nextToken?: string) {
  const url = buildURL('/sets', { year, brand, product, limit, nextToken });
  const res = await fetchWithErrorHandling(url, { method: 'GET' });
  return res.json();
}

export async function fetchSet(year: number, brand: string, product: string, setName: string) {
  const url = buildURL('/set', { year, brand, product, set: setName });
  const res = await fetchWithErrorHandling(url, { method: 'GET' });
  return res.json();
}

export async function fetchCards(year: number, brand: string, product: string, setName: string, limit?: number, nextToken?: string) {
  const url = buildURL('/cards', { year, brand, product, set: setName, limit, nextToken });
  const res = await fetchWithErrorHandling(url, { method: 'GET' });
  return res.json();
}

export async function fetchCard(year: number, brand: string, product: string, setName: string, checklistId: string) {
  const url = buildURL('/card', { year, brand, product, set: setName, checklistId });
  const res = await fetchWithErrorHandling(url, { method: 'GET' });
  return res.json();
}

export async function fetchPlayerCards(playerName: string, limit?: number, nextToken?: string) {
  const path = `/players/${encodeURIComponent(playerName)}/cards`;
  const url = buildURL(path, { limit, nextToken });
  const res = await fetchWithErrorHandling(url, { method: 'GET' });
  return res.json();
}

// Filter options API functions (with caching)
async function _fetchAvailableYears(): Promise<number[]> {
  const url = buildURL('/filter-options/years', {});
  const res = await fetchWithErrorHandling(url, { method: 'GET' });
  const data = await res.json();
  return data.items || [];
}

export async function fetchAvailableYears(): Promise<number[]> {
  return withCache('years', [], _fetchAvailableYears)
}

async function _fetchAvailableBrands(year: number): Promise<string[]> {
  const url = buildURL('/filter-options/brands', { year });
  const res = await fetchWithErrorHandling(url, { method: 'GET' });
  const data = await res.json();
  return data.items || [];
}

export async function fetchAvailableBrands(year: number): Promise<string[]> {
  return withCache('brands', [year], () => _fetchAvailableBrands(year))
}

async function _fetchAvailableProducts(year: number, brand: string): Promise<string[]> {
  const url = buildURL('/filter-options/products', { year, brand });
  const res = await fetchWithErrorHandling(url, { method: 'GET' });
  const data = await res.json();
  return data.items || [];
}

export async function fetchAvailableProducts(year: number, brand: string): Promise<string[]> {
  return withCache('products', [year, brand], () => _fetchAvailableProducts(year, brand))
}

async function _fetchAvailableSets(year: number, brand: string, product: string): Promise<string[]> {
  const url = buildURL('/filter-options/sets', { year, brand, product });
  const res = await fetchWithErrorHandling(url, { method: 'GET' });
  const data = await res.json();
  return data.items || [];
}

export async function fetchAvailableSets(year: number, brand: string, product: string): Promise<string[]> {
  return withCache('sets', [year, brand, product], () => _fetchAvailableSets(year, brand, product))
}

async function _fetchAvailableChecklistIds(year: number, brand: string, product: string, setName: string): Promise<string[]> {
  const url = buildURL('/filter-options/checklist-ids', { year, brand, product, set: setName });
  const res = await fetchWithErrorHandling(url, { method: 'GET' });
  const data = await res.json();
  return data.items || [];
}

export async function fetchAvailableChecklistIds(year: number, brand: string, product: string, setName: string): Promise<string[]> {
  return withCache('checklistIds', [year, brand, product, setName], () => _fetchAvailableChecklistIds(year, brand, product, setName))
}

async function _fetchAvailablePlayers(): Promise<string[]> {
  const url = buildURL('/filter-options/players', {});
  const res = await fetchWithErrorHandling(url, { method: 'GET' });
  const data = await res.json();
  return data.items || [];
}

export async function fetchAvailablePlayers(): Promise<string[]> {
  return withCache('players', [], _fetchAvailablePlayers)
}


