"use client";

import type { Listing } from "@/lib/types";

interface ListingCardProps {
  listing: Listing;
  onClick: () => void;
}

function LengthBadge({
  length,
  source,
}: {
  length: number | null;
  source: string | null;
}) {
  if (length === null) return null;

  const color =
    source === "structured"
      ? "bg-green-100 text-green-800"
      : source === "both"
      ? "bg-blue-100 text-blue-800"
      : "bg-amber-100 text-amber-800";

  const label =
    source === "structured"
      ? "measured"
      : source === "both"
      ? "verified"
      : "parsed";

  return (
    <span className={`inline-flex items-center gap-1 px-1.5 py-0.5 rounded text-xs font-medium ${color}`}>
      {length}&quot; <span className="opacity-70">{label}</span>
    </span>
  );
}

export function ListingCard({ listing, onClick }: ListingCardProps) {
  const price = listing.price_cents
    ? `$${(listing.price_cents / 100).toFixed(0)}`
    : "";

  return (
    <div
      onClick={onClick}
      className="group bg-white rounded-lg border border-gray-200 overflow-hidden cursor-pointer hover:shadow-md transition-shadow"
    >
      {/* Image */}
      <div className="aspect-[3/4] relative bg-gray-100 overflow-hidden">
        {listing.cover_photo_url ? (
          <img
            src={listing.cover_photo_url}
            alt={listing.title || ""}
            className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
            loading="lazy"
          />
        ) : (
          <div className="w-full h-full flex items-center justify-center text-gray-400 text-sm">
            No photo
          </div>
        )}
        {listing.is_sold ? (
          <div className="absolute top-2 left-2 bg-red-500 text-white text-xs px-2 py-0.5 rounded font-medium">
            SOLD
          </div>
        ) : null}
        {listing.length_inches !== null && (
          <div className="absolute top-2 right-2">
            <LengthBadge
              length={listing.length_inches}
              source={listing.length_source}
            />
          </div>
        )}
      </div>

      {/* Info */}
      <div className="p-3">
        <div className="text-xs text-gray-500 font-medium uppercase tracking-wide truncate">
          {listing.designer || "Unknown Designer"}
        </div>
        <div className="text-sm mt-0.5 truncate" title={listing.title || ""}>
          {listing.title || "Untitled"}
        </div>
        <div className="flex items-center justify-between mt-2">
          <span className="text-sm font-semibold">{price}</span>
          <span className="text-xs text-gray-400">
            {listing.size?.toUpperCase()}
          </span>
        </div>
      </div>
    </div>
  );
}
