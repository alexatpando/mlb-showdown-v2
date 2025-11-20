'use client';

import { useEffect, useState, useCallback } from 'react';
import { Label } from '@/components/ui/label';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { AlertCircle } from 'lucide-react';
import {
  fetchAvailableYears,
  fetchAvailableBrands,
  fetchAvailableProducts,
  fetchAvailableSets,
  fetchAvailableChecklistIds,
  fetchAvailablePlayers,
  fetchCard,
} from '@/lib/cardsApi';

interface EntitySelectorProps {
  year?: number;
  brand?: string;
  product?: string;
  set?: string;
  checklistId?: string;
  player?: string;
  onYearChange?: (year: number | undefined) => void;
  onBrandChange?: (brand: string | undefined) => void;
  onProductChange?: (product: string | undefined) => void;
  onSetChange?: (set: string | undefined) => void;
  onChecklistIdChange?: (checklistId: string | undefined) => void;
  onPlayerChange?: (player: string | undefined) => void;
  maxLevel?: 'year' | 'brand' | 'product' | 'set' | 'checklist' | 'player';
}

export default function EntitySelector({
  year,
  brand,
  product,
  set,
  checklistId,
  player,
  onYearChange,
  onBrandChange,
  onProductChange,
  onSetChange,
  onChecklistIdChange,
  onPlayerChange,
  maxLevel = 'player',
}: EntitySelectorProps) {
  const [years, setYears] = useState<number[]>([]);
  const [brands, setBrands] = useState<string[]>([]);
  const [products, setProducts] = useState<string[]>([]);
  const [sets, setSets] = useState<string[]>([]);
  const [checklistIds, setChecklistIds] = useState<string[]>([]);
  const [players, setPlayers] = useState<string[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadYears = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const items = await fetchAvailableYears();
      setYears(items);
    } catch (err: any) {
      const message = err?.message || 'Failed to load years';
      console.error(message, err);
      setError(message);
      setYears([]);
    } finally {
      setLoading(false);
    }
  }, []);

  const loadBrands = useCallback(async (selectedYear: number) => {
    try {
      setLoading(true);
      setError(null);
      setBrands([]);
      const items = await fetchAvailableBrands(selectedYear);
      setBrands(items);
    } catch (err: any) {
      const message = err?.message || 'Failed to load brands';
      console.error(message, err);
      setError(message);
      setBrands([]);
    } finally {
      setLoading(false);
    }
  }, []);

  const loadProducts = useCallback(async (selectedYear: number, selectedBrand: string) => {
    try {
      setLoading(true);
      setError(null);
      setProducts([]);
      const items = await fetchAvailableProducts(selectedYear, selectedBrand);
      setProducts(items);
    } catch (err: any) {
      const message = err?.message || 'Failed to load products';
      console.error(message, err);
      setError(message);
      setProducts([]);
    } finally {
      setLoading(false);
    }
  }, []);

  const loadSets = useCallback(async (selectedYear: number, selectedBrand: string, selectedProduct: string) => {
    try {
      setLoading(true);
      setError(null);
      setSets([]);
      const items = await fetchAvailableSets(selectedYear, selectedBrand, selectedProduct);
      setSets(items);
    } catch (err: any) {
      const message = err?.message || 'Failed to load sets';
      console.error(message, err);
      setError(message);
      setSets([]);
    } finally {
      setLoading(false);
    }
  }, []);

  const loadChecklistIds = useCallback(
    async (selectedYear: number, selectedBrand: string, selectedProduct: string, selectedSet: string) => {
      try {
        setLoading(true);
        setError(null);
        setChecklistIds([]);
        const items = await fetchAvailableChecklistIds(selectedYear, selectedBrand, selectedProduct, selectedSet);
        setChecklistIds(items);
      } catch (err: any) {
        const message = err?.message || 'Failed to load checklist IDs';
        console.error(message, err);
        setError(message);
        setChecklistIds([]);
      } finally {
        setLoading(false);
      }
    },
    []
  );

  const loadPlayers = useCallback(
    async (
      selectedYear: number,
      selectedBrand: string,
      selectedProduct: string,
      selectedSet: string,
      selectedChecklistId: string
    ) => {
      try {
        setLoading(true);
        setError(null);
        setPlayers([]);

        if (!selectedYear || !selectedBrand || !selectedProduct || !selectedSet || !selectedChecklistId) {
          setPlayers([]);
          return;
        }

        const response = await fetchCard(
          selectedYear,
          selectedBrand,
          selectedProduct,
          selectedSet,
          selectedChecklistId
        );

        const items = response?.items || [];
        if (!Array.isArray(items)) {
          setPlayers([]);
          return;
        }

        const playerSet = new Set<string>();
        items.forEach((item: any) => {
          if (Array.isArray(item.player) && item.player.length > 0) {
            item.player.forEach((name: string) => {
              if (name) playerSet.add(name);
            });
          } else if (typeof item.SK === 'string') {
            const match = item.SK.match(/#PLAYER#(.+?)(?:#|$)/);
            if (match && match[1]) {
              playerSet.add(match[1]);
            }
          }
        });

        if (playerSet.size === 0) {
          // fall back to global list to populate dropdown when players not returned per card
          const allPlayers = await fetchAvailablePlayers();
          setPlayers(allPlayers);
        } else {
          setPlayers(Array.from(playerSet));
        }
      } catch (err: any) {
        const message = err?.message || 'Failed to load players';
        console.error(message, err);
        setError(message);
        setPlayers([]);
      } finally {
        setLoading(false);
      }
    },
    []
  );

  // Load years on mount
  useEffect(() => {
    loadYears();
  }, [loadYears]);

  // Load brands when year changes
  useEffect(() => {
    if (year) {
      loadBrands(year);
      // Clear dependent selections when year changes
      onBrandChange?.(undefined);
      onProductChange?.(undefined);
      onSetChange?.(undefined);
      onChecklistIdChange?.(undefined);
      onPlayerChange?.(undefined);
    } else {
      setBrands([]);
      setProducts([]);
      setSets([]);
      setChecklistIds([]);
      setPlayers([]);
    }
  }, [year, loadBrands, onBrandChange, onProductChange, onSetChange, onChecklistIdChange, onPlayerChange]);

  // Load products when brand changes
  useEffect(() => {
    if (year && brand) {
      loadProducts(year, brand);
      // Clear dependent selections when brand changes
      onProductChange?.(undefined);
      onSetChange?.(undefined);
      onChecklistIdChange?.(undefined);
      onPlayerChange?.(undefined);
    } else {
      setProducts([]);
      setSets([]);
      setChecklistIds([]);
      setPlayers([]);
    }
  }, [year, brand, loadProducts, onProductChange, onSetChange, onChecklistIdChange, onPlayerChange]);

  // Load sets when product changes
  useEffect(() => {
    if (year && brand && product) {
      loadSets(year, brand, product);
      // Clear dependent selections when product changes
      onSetChange?.(undefined);
      onChecklistIdChange?.(undefined);
      onPlayerChange?.(undefined);
    } else {
      setSets([]);
      setChecklistIds([]);
      setPlayers([]);
    }
  }, [year, brand, product, loadSets, onSetChange, onChecklistIdChange, onPlayerChange]);

  // Load checklist IDs when set changes
  useEffect(() => {
    if (year && brand && product && set) {
      loadChecklistIds(year, brand, product, set);
      // Clear dependent selections when set changes
      onChecklistIdChange?.(undefined);
      onPlayerChange?.(undefined);
    } else {
      setChecklistIds([]);
      setPlayers([]);
    }
  }, [year, brand, product, set, loadChecklistIds, onChecklistIdChange, onPlayerChange]);

  // Load players when checklist ID changes
  useEffect(() => {
    if (year && brand && product && set && checklistId) {
      loadPlayers(year, brand, product, set, checklistId);
      // Clear dependent selections when checklist ID changes
      onPlayerChange?.(undefined);
    } else {
      setPlayers([]);
    }
  }, [year, brand, product, set, checklistId, loadPlayers, onPlayerChange]);

  const levelOrder: Record<string, number> = {
    year: 1,
    brand: 2,
    product: 3,
    set: 4,
    checklist: 5,
    player: 6,
  };

  const currentLevel = levelOrder[maxLevel] || 6;

  return (
    <div className="space-y-4">
      {error && (
        <Alert variant="destructive">
          <AlertCircle className="h-4 w-4" />
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}
      {currentLevel >= 1 && (
        <div className="space-y-2">
          <Label htmlFor="year">Year</Label>
          <Select
            value={year?.toString() || ''}
            onValueChange={(value) => onYearChange?.(value ? parseInt(value) : undefined)}
          >
            <SelectTrigger id="year">
              <SelectValue placeholder="Select year" />
            </SelectTrigger>
            <SelectContent>
              {years.map((y) => (
                <SelectItem key={y} value={y.toString()}>
                  {y}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>
      )}

      {currentLevel >= 2 && year && (
        <div className="space-y-2">
          <Label htmlFor="brand">Brand</Label>
          <Select
            value={brand || ''}
            onValueChange={(value) => onBrandChange?.(value || undefined)}
          >
            <SelectTrigger id="brand">
              <SelectValue placeholder="Select brand" />
            </SelectTrigger>
            <SelectContent>
              {brands.map((b) => (
                <SelectItem key={b} value={b}>
                  {b}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>
      )}

      {currentLevel >= 3 && year && brand && (
        <div className="space-y-2">
          <Label htmlFor="product">Product</Label>
          <Select
            value={product || ''}
            onValueChange={(value) => onProductChange?.(value || undefined)}
          >
            <SelectTrigger id="product">
              <SelectValue placeholder="Select product" />
            </SelectTrigger>
            <SelectContent>
              {products.map((p) => (
                <SelectItem key={p} value={p}>
                  {p}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>
      )}

      {currentLevel >= 4 && year && brand && product && (
        <div className="space-y-2">
          <Label htmlFor="set">Set</Label>
          <Select
            value={set || ''}
            onValueChange={(value) => onSetChange?.(value || undefined)}
          >
            <SelectTrigger id="set">
              <SelectValue placeholder="Select set" />
            </SelectTrigger>
            <SelectContent>
              {sets.map((s) => (
                <SelectItem key={s} value={s}>
                  {s}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>
      )}

      {currentLevel >= 5 && year && brand && product && set && (
        <div className="space-y-2">
          <Label htmlFor="checklistId">Checklist ID</Label>
          <Select
            value={checklistId || ''}
            onValueChange={(value) => onChecklistIdChange?.(value || undefined)}
          >
            <SelectTrigger id="checklistId">
              <SelectValue placeholder="Select checklist ID" />
            </SelectTrigger>
            <SelectContent>
              {checklistIds.map((id) => (
                <SelectItem key={id} value={id}>
                  {id}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>
      )}

      {currentLevel >= 6 && year && brand && product && set && checklistId && (
        <div className="space-y-2">
          <Label htmlFor="player">Player</Label>
          <Select
            value={player || ''}
            onValueChange={(value) => onPlayerChange?.(value || undefined)}
          >
            <SelectTrigger id="player">
              <SelectValue placeholder="Select player" />
            </SelectTrigger>
            <SelectContent>
              {players.map((p) => (
                <SelectItem key={p} value={p}>
                  {p}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>
      )}
    </div>
  );
}

