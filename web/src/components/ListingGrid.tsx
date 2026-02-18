"use client";

import type { Listing } from "@/lib/types";
import { ListingCard } from "./ListingCard";

interface ListingGridProps {
  listings: Listing[];
  total: number;
  page: number;
  totalPages: number;
  onPageChange: (page: number) => void;
  onListingClick: (listing: Listing) => void;
  loading: boolean;
}

export function ListingGrid({
  listings,
  total,
  page,
  totalPages,
  onPageChange,
  onListingClick,
  loading,
}: ListingGridProps) {
  if (loading) {
    return (
      <div className="flex items-center justify-center py-20">
        <div className="w-6 h-6 border-2 border-gray-300 border-t-gray-900 rounded-full animate-spin" />
      </div>
    );
  }

  if (listings.length === 0) {
    return (
      <div className="text-center py-20 text-gray-500">
        <p className="text-lg">No listings found</p>
        <p className="text-sm mt-1">Try adjusting your filters or run a scrape</p>
      </div>
    );
  }

  return (
    <div>
      <div className="px-4 sm:px-6 lg:px-8 py-2 text-sm text-gray-500">
        {total} listing{total !== 1 ? "s" : ""} found
      </div>

      <div className="px-4 sm:px-6 lg:px-8 grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 xl:grid-cols-6 gap-4">
        {listings.map((listing) => (
          <ListingCard
            key={listing.id}
            listing={listing}
            onClick={() => onListingClick(listing)}
          />
        ))}
      </div>

      {/* Pagination */}
      {totalPages > 1 && (
        <div className="flex items-center justify-center gap-2 py-8">
          <button
            onClick={() => onPageChange(page - 1)}
            disabled={page <= 1}
            className="px-3 py-1.5 border border-gray-300 rounded-md text-sm hover:bg-gray-50 disabled:opacity-40 disabled:cursor-not-allowed"
          >
            Previous
          </button>
          <span className="text-sm text-gray-600 px-3">
            Page {page} of {totalPages}
          </span>
          <button
            onClick={() => onPageChange(page + 1)}
            disabled={page >= totalPages}
            className="px-3 py-1.5 border border-gray-300 rounded-md text-sm hover:bg-gray-50 disabled:opacity-40 disabled:cursor-not-allowed"
          >
            Next
          </button>
        </div>
      )}
    </div>
  );
}
