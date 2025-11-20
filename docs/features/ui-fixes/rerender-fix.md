# Frontend Rerender Issue - Fixed

## Problem
The `/cards` page was constantly rerendering, causing performance issues and excessive API calls.

## Root Cause
The issue was caused by an **infinite render loop** due to improper dependency management in React hooks:

1. **SearchBar Component**: Had `onSearch` callback in its `useEffect` dependency array
2. **Parent Component**: The `handleSearch` and `handleFilterChange` functions were being recreated on every render
3. **Render Loop**:
   - SearchBar's effect runs → calls `onSearch(value)`
   - This updates parent state → parent rerenders
   - `handleSearch` is recreated (new reference) → SearchBar detects change
   - SearchBar's effect runs again → infinite loop

## Solution

### 1. Memoize Callback Functions in `page.tsx`
**File**: `/frontend/app/cards/page.tsx`

**Changes**:
- Added `useCallback` import
- Wrapped `handleFilterChange`, `handleSearch`, and `handlePageChange` with `useCallback`
- Used functional state updates (`prev => ({ ...prev, ...newFilters })`) to avoid dependencies

```typescript
const handleFilterChange = useCallback((newFilters: Partial<CardFilters>) => {
  setFilters(prev => ({ ...prev, ...newFilters }));
  setPage(1);
}, []);

const handleSearch = useCallback((search: string) => {
  setFilters(prev => ({ ...prev, search: search || undefined }));
  setPage(1);
}, []);

const handlePageChange = useCallback((newPage: number) => {
  setPage(newPage);
  window.scrollTo({ top: 0, behavior: 'smooth' });
}, []);
```

### 2. Fix SearchBar Dependencies
**File**: `/frontend/components/cards/SearchBar.tsx`

**Changes**:
- Removed `onSearch` from the `useEffect` dependency array (now safe since it's memoized)
- Added `isFirstRender` ref to skip initial effect execution
- Prevents unnecessary API call on component mount

```typescript
const isFirstRender = useRef(true);

useEffect(() => {
  if (isFirstRender.current) {
    isFirstRender.current = false;
    return;
  }

  const timer = setTimeout(() => {
    onSearch(value);
  }, debounceMs);

  return () => clearTimeout(timer);
}, [value, debounceMs]); // onSearch removed from deps
```

## Benefits

✅ **No more infinite render loops**
✅ **Reduced API calls** - Only calls API when user actually types or changes filters
✅ **Better performance** - Callbacks are stable across renders
✅ **Improved user experience** - Smooth, responsive interface

## Testing

### 1. Start the Development Server
```bash
cd /Users/noboa/Projects/mlb-showdown-v2/frontend
npm run dev
```

### 2. Open the Cards Page
Navigate to: `http://localhost:3000/cards`

### 3. Verify the Fix
**Before**: 
- Console would show continuous re-renders
- Network tab would show repeated API calls
- Page might feel sluggish

**After**:
- Page loads once
- API calls only when filters change
- Smooth typing in search bar with debounced search

### 4. Test Scenarios
- [ ] Type in the search bar → should debounce and search after 500ms
- [ ] Change filters → should reset to page 1 and fetch new results
- [ ] Navigate between pages → should fetch only when page changes
- [ ] Clear filters → should reset and fetch initial results

## Additional Optimizations (Future)

If performance issues persist, consider:

1. **Virtualization**: Use `react-virtual` or `react-window` for large card lists
2. **Pagination**: Already implemented ✅
3. **Caching**: Cache API responses with `useSWR` or `React Query`
4. **Image Lazy Loading**: Lazy load card images
5. **Memoize Components**: Use `React.memo` for `CardGrid` and card components

## Related Files

- `/frontend/app/cards/page.tsx` - Main cards page
- `/frontend/components/cards/SearchBar.tsx` - Search component
- `/frontend/components/cards/CardFilters.tsx` - Filters component
- `/frontend/lib/api.ts` - API client

## Performance Monitoring

To monitor renders in development:

```typescript
// Add to page.tsx for debugging
useEffect(() => {
  console.log('Cards page rendered', { filters, page, cards: cards.length });
});
```

Use React DevTools Profiler to measure render performance before/after.

