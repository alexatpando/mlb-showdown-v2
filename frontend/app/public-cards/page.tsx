'use client'

import { useState, useEffect, useCallback } from 'react'
import {
  fetchProducts,
  fetchSets,
  fetchCards,
  fetchCard,
  fetchPlayerCards,
  fetchAvailableYears,
  fetchAvailableBrands,
  fetchAvailableProducts,
  fetchAvailableSets,
  fetchAvailableChecklistIds,
  fetchAvailablePlayers,
  CARDS_API_BASE,
  ApiError,
} from '../../lib/cardsApi'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'

type ListResponse<T = any> = { items?: T[]; count?: number; nextToken?: string | null }

export default function PublicCardsPage() {
  const [year, setYear] = useState<number | undefined>(undefined)
  const [brand, setBrand] = useState<string>('')
  const [product, setProduct] = useState<string>('')
  const [setName, setSetName] = useState<string>('')
  const [checklistId, setChecklistId] = useState<string>('')
  const [playerName, setPlayerName] = useState<string>('')
  const [limit, setLimit] = useState<number>(50)

  // Filter options state
  const [availableYears, setAvailableYears] = useState<number[]>([])
  const [availableBrands, setAvailableBrands] = useState<string[]>([])
  const [availableProducts, setAvailableProducts] = useState<string[]>([])
  const [availableSets, setAvailableSets] = useState<string[]>([])
  const [availableChecklistIds, setAvailableChecklistIds] = useState<string[]>([])
  const [availablePlayers, setAvailablePlayers] = useState<string[]>([])

  // Loading states for filter options
  const [loadingYears, setLoadingYears] = useState(false)
  const [loadingBrands, setLoadingBrands] = useState(false)
  const [loadingProducts, setLoadingProducts] = useState(false)
  const [loadingSets, setLoadingSets] = useState(false)
  const [loadingChecklistIds, setLoadingChecklistIds] = useState(false)
  const [loadingPlayers, setLoadingPlayers] = useState(false)

  const [result, setResult] = useState<any>(null)
  const [nextToken, setNextToken] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [errorDetails, setErrorDetails] = useState<{
    url?: string
    status?: number
    statusText?: string
    responseBody?: any
  } | null>(null)

  // Load available years on mount
  useEffect(() => {
    const loadYears = async () => {
      setLoadingYears(true)
      try {
        console.log('Loading available years from:', CARDS_API_BASE)
        const years = await fetchAvailableYears()
        console.log('Loaded years:', years)
        setAvailableYears(years)
        // Set default year if not set
        if (!year && years.length > 0) {
          setYear(years[years.length - 1]) // Default to most recent year
        }
      } catch (e: any) {
        console.error('Failed to load years:', e)
        if (e instanceof ApiError) {
          console.error('API Error details:', {
            url: e.url,
            status: e.status,
            statusText: e.statusText,
            responseBody: e.responseBody,
          })
        }
      } finally {
        setLoadingYears(false)
      }
    }
    loadYears()
  }, [])

  // Load available brands when year changes
  useEffect(() => {
    const loadBrands = async () => {
      if (!year) {
        setAvailableBrands([])
        setBrand('')
        return
      }
      setLoadingBrands(true)
      try {
        console.log(`Loading available brands for year ${year}`)
        const brands = await fetchAvailableBrands(year)
        console.log('Loaded brands:', brands)
        setAvailableBrands(brands)
        // Keep current brand if it's still valid, otherwise clear it
        if (brand && !brands.includes(brand)) {
          setBrand('')
          setProduct('')
          setSetName('')
          setChecklistId('')
        }
      } catch (e: any) {
        console.error('Failed to load brands:', e)
        if (e instanceof ApiError) {
          console.error('API Error details:', {
            url: e.url,
            status: e.status,
            statusText: e.statusText,
            responseBody: e.responseBody,
          })
        }
      } finally {
        setLoadingBrands(false)
      }
    }
    loadBrands()
  }, [year])

  // Load available products when year or brand changes
  useEffect(() => {
    const loadProducts = async () => {
      if (!year || !brand) {
        setAvailableProducts([])
        setProduct('')
        return
      }
      setLoadingProducts(true)
      try {
        console.log(`Loading available products for year ${year}, brand ${brand}`)
        const products = await fetchAvailableProducts(year, brand)
        console.log('Loaded products:', products)
        setAvailableProducts(products)
        // Keep current product if it's still valid, otherwise clear it
        if (product && !products.includes(product)) {
          setProduct('')
          setSetName('')
          setChecklistId('')
        }
      } catch (e: any) {
        console.error('Failed to load products:', e)
        if (e instanceof ApiError) {
          console.error('API Error details:', {
            url: e.url,
            status: e.status,
            statusText: e.statusText,
            responseBody: e.responseBody,
          })
        }
      } finally {
        setLoadingProducts(false)
      }
    }
    loadProducts()
  }, [year, brand])

  // Load available sets when year, brand, or product changes
  useEffect(() => {
    const loadSets = async () => {
      if (!year || !brand || !product) {
        setAvailableSets([])
        setSetName('')
        return
      }
      setLoadingSets(true)
      try {
        console.log(`Loading available sets for year ${year}, brand ${brand}, product ${product}`)
        const sets = await fetchAvailableSets(year, brand, product)
        console.log('Loaded sets:', sets)
        setAvailableSets(sets)
        // Keep current set if it's still valid, otherwise clear it
        if (setName && !sets.includes(setName)) {
          setSetName('')
          setChecklistId('')
        }
      } catch (e: any) {
        console.error('Failed to load sets:', e)
        if (e instanceof ApiError) {
          console.error('API Error details:', {
            url: e.url,
            status: e.status,
            statusText: e.statusText,
            responseBody: e.responseBody,
          })
        }
      } finally {
        setLoadingSets(false)
      }
    }
    loadSets()
  }, [year, brand, product])

  // Load available checklist IDs when year, brand, product, or set changes
  useEffect(() => {
    const loadChecklistIds = async () => {
      if (!year || !brand || !product || !setName) {
        setAvailableChecklistIds([])
        setChecklistId('')
        return
      }
      setLoadingChecklistIds(true)
      try {
        console.log(`Loading available checklist IDs for year ${year}, brand ${brand}, product ${product}, set ${setName}`)
        const checklistIds = await fetchAvailableChecklistIds(year, brand, product, setName)
        console.log('Loaded checklist IDs:', checklistIds.length, 'items')
        setAvailableChecklistIds(checklistIds)
        // Keep current checklist ID if it's still valid, otherwise clear it
        if (checklistId && !checklistIds.includes(checklistId)) {
          setChecklistId('')
        }
      } catch (e: any) {
        console.error('Failed to load checklist IDs:', e)
        if (e instanceof ApiError) {
          console.error('API Error details:', {
            url: e.url,
            status: e.status,
            statusText: e.statusText,
            responseBody: e.responseBody,
          })
        }
      } finally {
        setLoadingChecklistIds(false)
      }
    }
    loadChecklistIds()
  }, [year, brand, product, setName])

  // Load available players on mount
  useEffect(() => {
    const loadPlayers = async () => {
      setLoadingPlayers(true)
      try {
        console.log('Loading available players')
        const players = await fetchAvailablePlayers()
        console.log('Loaded players:', players.length, 'items')
        setAvailablePlayers(players)
      } catch (e: any) {
        console.error('Failed to load players:', e)
        if (e instanceof ApiError) {
          console.error('API Error details:', {
            url: e.url,
            status: e.status,
            statusText: e.statusText,
            responseBody: e.responseBody,
          })
        }
      } finally {
        setLoadingPlayers(false)
      }
    }
    loadPlayers()
  }, [])

  async function run<T>(fn: () => Promise<T>) {
    setLoading(true)
    setError(null)
    setErrorDetails(null)
    try {
      const data: any = await fn()
      setResult(data)
      setNextToken(data?.nextToken ?? null)
      console.log('API call succeeded:', data)
    } catch (e: any) {
      console.error('API call failed:', e)
      
      // Extract detailed error information
      if (e instanceof ApiError) {
        setError(e.toString())
        setErrorDetails({
          url: e.url,
          status: e.status,
          statusText: e.statusText,
          responseBody: e.responseBody,
        })
      } else {
        const errorMessage = e?.message || 'Request failed'
        setError(errorMessage)
        setErrorDetails({
          url: undefined,
          status: undefined,
          statusText: undefined,
          responseBody: e,
        })
      }
      
      setResult(null)
      setNextToken(null)
    } finally {
      setLoading(false)
    }
  }

  const handleYearChange = useCallback((value: string) => {
    const newYear = value ? parseInt(value, 10) : undefined
    setYear(newYear)
  }, [])

  const handleBrandChange = useCallback((value: string) => {
    setBrand(value)
  }, [])

  const handleProductChange = useCallback((value: string) => {
    setProduct(value)
  }, [])

  const handleSetChange = useCallback((value: string) => {
    setSetName(value)
  }, [])

  const handleChecklistIdChange = useCallback((value: string) => {
    setChecklistId(value)
  }, [])

  const handlePlayerNameChange = useCallback((value: string) => {
    setPlayerName(value)
  }, [])

  return (
    <div className="p-6 space-y-6">
      <h1 className="text-2xl font-bold">Public Cards Browser</h1>
      <p className="text-sm text-gray-500">API Base: {CARDS_API_BASE}</p>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="space-y-2">
          <label className="block text-sm font-medium">Year</label>
          <Select value={year?.toString() || ''} onValueChange={handleYearChange} disabled={loadingYears}>
            <SelectTrigger className="w-full">
              <SelectValue placeholder={loadingYears ? "Loading..." : "Select year"} />
            </SelectTrigger>
            <SelectContent>
              {availableYears.map((y) => (
                <SelectItem key={y} value={y.toString()}>
                  {y}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>

        <div className="space-y-2">
          <label className="block text-sm font-medium">Brand</label>
          <Select value={brand} onValueChange={handleBrandChange} disabled={!year || loadingBrands}>
            <SelectTrigger className="w-full">
              <SelectValue placeholder={loadingBrands ? "Loading..." : !year ? "Select year first" : "Select brand"} />
            </SelectTrigger>
            <SelectContent>
              {availableBrands.map((b) => (
                <SelectItem key={b} value={b}>
                  {b}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>

        <div className="space-y-2">
          <label className="block text-sm font-medium">Product</label>
          <Select value={product} onValueChange={handleProductChange} disabled={!year || !brand || loadingProducts}>
            <SelectTrigger className="w-full">
              <SelectValue placeholder={loadingProducts ? "Loading..." : !year || !brand ? "Select year and brand first" : "Select product"} />
            </SelectTrigger>
            <SelectContent>
              {availableProducts.map((p) => (
                <SelectItem key={p} value={p}>
                  {p}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>

        <div className="space-y-2">
          <label className="block text-sm font-medium">Set</label>
          <Select value={setName} onValueChange={handleSetChange} disabled={!year || !brand || !product || loadingSets}>
            <SelectTrigger className="w-full">
              <SelectValue placeholder={loadingSets ? "Loading..." : !year || !brand || !product ? "Select year, brand, and product first" : "Select set"} />
            </SelectTrigger>
            <SelectContent>
              {availableSets.map((s) => (
                <SelectItem key={s} value={s}>
                  {s}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>

        <div className="space-y-2">
          <label className="block text-sm font-medium">Checklist ID</label>
          <Select value={checklistId} onValueChange={handleChecklistIdChange} disabled={!year || !brand || !product || !setName || loadingChecklistIds}>
            <SelectTrigger className="w-full">
              <SelectValue placeholder={loadingChecklistIds ? "Loading..." : !year || !brand || !product || !setName ? "Select year, brand, product, and set first" : "Select checklist ID"} />
            </SelectTrigger>
            <SelectContent>
              {availableChecklistIds.map((id) => (
                <SelectItem key={id} value={id}>
                  {id}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>

        <div className="space-y-2">
          <label className="block text-sm font-medium">Player Name</label>
          <Select value={playerName} onValueChange={handlePlayerNameChange} disabled={loadingPlayers}>
            <SelectTrigger className="w-full">
              <SelectValue placeholder={loadingPlayers ? "Loading..." : "Select player"} />
            </SelectTrigger>
            <SelectContent>
              {availablePlayers.map((p) => (
                <SelectItem key={p} value={p}>
                  {p}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>

        <div className="space-y-2">
          <label className="block text-sm font-medium">Limit</label>
          <input className="border rounded px-2 py-1 w-full" type="number" value={limit} onChange={(e) => setLimit(parseInt(e.target.value || '0', 10))} />
        </div>
      </div>

      <div className="flex flex-wrap gap-2">
        <button className="bg-blue-600 text-white px-3 py-1 rounded disabled:opacity-50" onClick={() => run(() => fetchProducts(year!, brand || undefined, limit))} disabled={loading || !year}>
          Load Products (year[/brand])
        </button>
        <button className="bg-blue-600 text-white px-3 py-1 rounded disabled:opacity-50" onClick={() => run(() => fetchSets(year!, brand, product, limit))} disabled={loading || !year || !brand || !product}>
          Load Sets
        </button>
        <button className="bg-blue-600 text-white px-3 py-1 rounded disabled:opacity-50" onClick={() => run(() => fetchCards(year!, brand, product, setName, limit))} disabled={loading || !year || !brand || !product || !setName}>
          Load Cards in Set
        </button>
        <button className="bg-blue-600 text-white px-3 py-1 rounded disabled:opacity-50" onClick={() => run(() => fetchCard(year!, brand, product, setName, checklistId))} disabled={loading || !year || !brand || !product || !setName || !checklistId}>
          Get Card
        </button>
        <button className="bg-blue-600 text-white px-3 py-1 rounded disabled:opacity-50" onClick={() => run(() => fetchPlayerCards(playerName, limit))} disabled={loading || !playerName}>
          Player Cards
        </button>
        <button
          className="bg-gray-700 text-white px-3 py-1 rounded disabled:opacity-50"
          onClick={() => run(() => {
            // reuse last action with nextToken
            // we will attempt cards-in-set pagination by default if available
            return fetchCards(year!, brand, product, setName, limit, nextToken || undefined)
          })}
          disabled={loading || !nextToken || !year || !brand || !product || !setName}
        >
          Next Page (uses nextToken)
        </button>
      </div>

      {loading && <div className="text-sm text-foreground">Loading...</div>}
      {error && (
        <div className="space-y-2">
          <div className="text-sm font-semibold text-red-600 dark:text-red-400">Error:</div>
          <div className="text-sm text-red-600 dark:text-red-400 whitespace-pre-wrap">{error}</div>
          {errorDetails && (
            <div className="mt-2 p-3 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded text-xs">
              <div className="font-semibold mb-2">Error Details:</div>
              {errorDetails.url && (
                <div className="mb-1">
                  <span className="font-medium">URL:</span> {errorDetails.url}
                </div>
              )}
              {errorDetails.status !== undefined && (
                <div className="mb-1">
                  <span className="font-medium">Status:</span> {errorDetails.status}
                  {errorDetails.statusText && ` ${errorDetails.statusText}`}
                </div>
              )}
              {errorDetails.responseBody && (
                <div className="mt-2">
                  <span className="font-medium">Response:</span>
                  <pre className="mt-1 p-2 bg-gray-100 dark:bg-gray-800 rounded overflow-auto">
                    {typeof errorDetails.responseBody === 'string'
                      ? errorDetails.responseBody
                      : JSON.stringify(errorDetails.responseBody, null, 2)}
                  </pre>
                </div>
              )}
            </div>
          )}
        </div>
      )}

      <pre className="bg-gray-100 dark:bg-muted p-3 rounded overflow-auto text-xs text-gray-900 dark:text-foreground border border-border">{result ? JSON.stringify(result, null, 2) : 'No data yet.'}</pre>
    </div>
  )
}
