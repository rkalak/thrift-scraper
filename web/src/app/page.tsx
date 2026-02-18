"use client";

import { useState, useCallback } from "react";
import type { Listing, ListingsResponse } from "@/lib/types";
import { Header } from "@/components/Header";
import { FilterBar, type Filters } from "@/components/FilterBar";
import { ListingGrid } from "@/components/ListingGrid";
import { ListingDetail } from "@/components/ListingDetail";

export default function Home() {
  const [listings, setListings] = useState<Listing[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(0);
  const [loading, setLoading] = useState(false);
  const [selectedListing, setSelectedListing] = useState<Listing | null>(null);
  const [currentFilters, setCurrentFilters] = useState<Filters | null>(null);

  const fetchListings = useCallback(
    async (filters: Filters, pageNum: number) => {
      setLoading(true);
      try {
        const params = new URLSearchParams();
        params.set("page", String(pageNum));
        params.set("per_page", "24");

        if (filters.size !== "all") params.set("size", filters.size);
        params.set("max_length", String(filters.maxLength));
        if (filters.hasLength) params.set("has_length", "true");
        if (filters.minPrice) params.set("min_price", filters.minPrice);
        if (filters.maxPrice) params.set("max_price", filters.maxPrice);
        if (filters.keyword) params.set("keyword", filters.keyword);
        if (filters.sort) params.set("sort", filters.sort);

        const res = await fetch(`/api/listings?${params}`);
        if (res.ok) {
          const data: ListingsResponse = await res.json();
          setListings(data.listings);
          setTotal(data.total);
          setTotalPages(data.total_pages);
        }
      } catch (err) {
        console.error("Failed to fetch listings:", err);
      }
      setLoading(false);
    },
    []
  );

  const handleFilterChange = useCallback(
    (filters: Filters) => {
      setCurrentFilters(filters);
      setPage(1);
      fetchListings(filters, 1);
    },
    [fetchListings]
  );

  const handlePageChange = useCallback(
    (newPage: number) => {
      setPage(newPage);
      if (currentFilters) {
        fetchListings(currentFilters, newPage);
      }
      window.scrollTo({ top: 0, behavior: "smooth" });
    },
    [currentFilters, fetchListings]
  );

  return (
    <main className="min-h-screen">
      <Header />
      <FilterBar onFilterChange={handleFilterChange} />
      <div className="max-w-7xl mx-auto py-4">
        <ListingGrid
          listings={listings}
          total={total}
          page={page}
          totalPages={totalPages}
          onPageChange={handlePageChange}
          onListingClick={setSelectedListing}
          loading={loading}
        />
      </div>
      {selectedListing && (
        <ListingDetail
          listingId={selectedListing.id}
          onClose={() => setSelectedListing(null)}
        />
      )}
    </main>
  );
}
