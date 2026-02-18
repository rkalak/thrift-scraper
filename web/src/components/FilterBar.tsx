"use client";

import { useState, useEffect } from "react";

interface FilterBarProps {
  onFilterChange: (filters: Filters) => void;
}

export interface Filters {
  size: string;
  maxLength: number;
  minPrice: string;
  maxPrice: string;
  keyword: string;
  sort: string;
  hasLength: boolean;
}

const DEFAULT_FILTERS: Filters = {
  size: "all",
  maxLength: 24,
  minPrice: "",
  maxPrice: "",
  keyword: "",
  sort: "newest",
  hasLength: false,
};

export function FilterBar({ onFilterChange }: FilterBarProps) {
  const [filters, setFilters] = useState<Filters>(DEFAULT_FILTERS);

  useEffect(() => {
    const timer = setTimeout(() => onFilterChange(filters), 300);
    return () => clearTimeout(timer);
  }, [filters, onFilterChange]);

  const updateFilter = <K extends keyof Filters>(key: K, value: Filters[K]) => {
    setFilters((prev) => ({ ...prev, [key]: value }));
  };

  return (
    <div className="bg-white border-b border-gray-200 px-4 sm:px-6 lg:px-8 py-3">
      <div className="max-w-7xl mx-auto flex flex-wrap items-center gap-3">
        {/* Size */}
        <div className="flex items-center gap-1.5">
          <label className="text-xs font-medium text-gray-500 uppercase tracking-wide">
            Size
          </label>
          <select
            value={filters.size}
            onChange={(e) => updateFilter("size", e.target.value)}
            className="border border-gray-300 rounded-md px-2 py-1 text-sm bg-white"
          >
            <option value="all">All</option>
            <option value="l">L</option>
            <option value="xl">XL</option>
          </select>
        </div>

        {/* Max Length */}
        <div className="flex items-center gap-1.5">
          <label className="text-xs font-medium text-gray-500 uppercase tracking-wide">
            Max Length
          </label>
          <input
            type="range"
            min={16}
            max={30}
            step={0.5}
            value={filters.maxLength}
            onChange={(e) => updateFilter("maxLength", parseFloat(e.target.value))}
            className="w-24 accent-gray-900"
          />
          <span className="text-sm font-mono w-10">{filters.maxLength}&quot;</span>
        </div>

        {/* Has Length */}
        <label className="flex items-center gap-1.5 cursor-pointer">
          <input
            type="checkbox"
            checked={filters.hasLength}
            onChange={(e) => updateFilter("hasLength", e.target.checked)}
            className="accent-gray-900"
          />
          <span className="text-xs font-medium text-gray-500 uppercase tracking-wide">
            Has Length
          </span>
        </label>

        {/* Price Range */}
        <div className="flex items-center gap-1.5">
          <label className="text-xs font-medium text-gray-500 uppercase tracking-wide">
            Price
          </label>
          <input
            type="number"
            placeholder="Min"
            value={filters.minPrice}
            onChange={(e) => updateFilter("minPrice", e.target.value)}
            className="border border-gray-300 rounded-md px-2 py-1 text-sm w-16"
          />
          <span className="text-gray-400">-</span>
          <input
            type="number"
            placeholder="Max"
            value={filters.maxPrice}
            onChange={(e) => updateFilter("maxPrice", e.target.value)}
            className="border border-gray-300 rounded-md px-2 py-1 text-sm w-16"
          />
        </div>

        {/* Keyword */}
        <div className="flex items-center gap-1.5 flex-1 min-w-[150px]">
          <label className="text-xs font-medium text-gray-500 uppercase tracking-wide">
            Search
          </label>
          <input
            type="text"
            placeholder='e.g. "cropped", designer...'
            value={filters.keyword}
            onChange={(e) => updateFilter("keyword", e.target.value)}
            className="border border-gray-300 rounded-md px-2 py-1 text-sm flex-1"
          />
        </div>

        {/* Sort */}
        <div className="flex items-center gap-1.5">
          <label className="text-xs font-medium text-gray-500 uppercase tracking-wide">
            Sort
          </label>
          <select
            value={filters.sort}
            onChange={(e) => updateFilter("sort", e.target.value)}
            className="border border-gray-300 rounded-md px-2 py-1 text-sm bg-white"
          >
            <option value="newest">Newest</option>
            <option value="price_asc">Price: Low to High</option>
            <option value="price_desc">Price: High to Low</option>
            <option value="length_asc">Length: Short to Long</option>
            <option value="length_desc">Length: Long to Short</option>
          </select>
        </div>
      </div>
    </div>
  );
}
