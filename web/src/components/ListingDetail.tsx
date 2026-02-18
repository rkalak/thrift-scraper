"use client";

import { useState, useEffect } from "react";
import type { ListingDetail as ListingDetailType } from "@/lib/types";
import { ImageGallery } from "./ImageGallery";

interface ListingDetailProps {
  listingId: number;
  onClose: () => void;
}

function MeasurementRow({
  label,
  value,
  source,
}: {
  label: string;
  value: number | null;
  source?: string;
}) {
  if (value === null) return null;
  return (
    <tr className="border-b border-gray-100 last:border-0">
      <td className="py-1.5 pr-4 text-gray-500 capitalize">{label}</td>
      <td className="py-1.5 pr-3 font-mono">{value}&quot;</td>
      {source && (
        <td className="py-1.5 text-xs text-gray-400">{source}</td>
      )}
    </tr>
  );
}

export function ListingDetail({ listingId, onClose }: ListingDetailProps) {
  const [listing, setListing] = useState<ListingDetailType | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function fetchListing() {
      try {
        const res = await fetch(`/api/listings/${listingId}`);
        if (res.ok) {
          setListing(await res.json());
        }
      } catch {}
      setLoading(false);
    }
    fetchListing();
  }, [listingId]);

  // Close on Escape
  useEffect(() => {
    const handler = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", handler);
    return () => window.removeEventListener("keydown", handler);
  }, [onClose]);

  const price = listing?.price_cents
    ? `$${(listing.price_cents / 100).toFixed(0)}`
    : "";

  return (
    <div
      className="fixed inset-0 bg-black/50 z-40 flex items-start justify-center overflow-y-auto py-8"
      onClick={onClose}
    >
      <div
        className="bg-white rounded-xl shadow-xl max-w-3xl w-full mx-4 overflow-hidden"
        onClick={(e) => e.stopPropagation()}
      >
        {loading ? (
          <div className="flex items-center justify-center py-20">
            <div className="w-6 h-6 border-2 border-gray-300 border-t-gray-900 rounded-full animate-spin" />
          </div>
        ) : listing ? (
          <div className="grid md:grid-cols-2 gap-0">
            {/* Left: Photos */}
            <div className="p-4">
              <ImageGallery photos={listing.photos} />
            </div>

            {/* Right: Details */}
            <div className="p-4 md:border-l border-gray-200 overflow-y-auto max-h-[80vh]">
              <div className="flex items-start justify-between">
                <div>
                  <div className="text-xs text-gray-500 font-medium uppercase tracking-wide">
                    {listing.designer || "Unknown Designer"}
                  </div>
                  <h2 className="text-lg font-semibold mt-0.5">
                    {listing.title}
                  </h2>
                </div>
                <button
                  onClick={onClose}
                  className="text-gray-400 hover:text-gray-600 text-xl leading-none p-1"
                >
                  &times;
                </button>
              </div>

              <div className="flex items-center gap-3 mt-3">
                <span className="text-xl font-bold">{price}</span>
                <span className="text-sm text-gray-500 bg-gray-100 px-2 py-0.5 rounded">
                  {listing.size?.toUpperCase()}
                </span>
                {listing.condition && (
                  <span className="text-sm text-gray-500 bg-gray-100 px-2 py-0.5 rounded">
                    {listing.condition}
                  </span>
                )}
                {listing.is_sold ? (
                  <span className="text-sm text-red-600 bg-red-50 px-2 py-0.5 rounded font-medium">
                    SOLD
                  </span>
                ) : null}
              </div>

              {/* Measurements */}
              {(listing.length_inches !== null ||
                listing.chest_inches !== null ||
                listing.shoulders_inches !== null ||
                listing.sleeve_inches !== null) && (
                <div className="mt-4">
                  <h3 className="text-sm font-semibold text-gray-700 mb-2">
                    Measurements
                  </h3>
                  <table className="text-sm w-full">
                    <tbody>
                      <MeasurementRow
                        label="Length"
                        value={listing.length_inches}
                        source={listing.length_source || undefined}
                      />
                      <MeasurementRow
                        label="Chest"
                        value={listing.chest_inches}
                      />
                      <MeasurementRow
                        label="Shoulders"
                        value={listing.shoulders_inches}
                      />
                      <MeasurementRow
                        label="Sleeve"
                        value={listing.sleeve_inches}
                      />
                    </tbody>
                  </table>
                </div>
              )}

              {/* Description */}
              {listing.description && (
                <div className="mt-4">
                  <h3 className="text-sm font-semibold text-gray-700 mb-1">
                    Description
                  </h3>
                  <p className="text-sm text-gray-600 whitespace-pre-wrap leading-relaxed max-h-48 overflow-y-auto">
                    {listing.description}
                  </p>
                </div>
              )}

              {/* Details */}
              <div className="mt-4 text-sm text-gray-500 space-y-1">
                {listing.color && <div>Color: {listing.color}</div>}
                {listing.seller_username && (
                  <div>Seller: {listing.seller_username}</div>
                )}
              </div>

              {/* Actions */}
              <div className="mt-6 flex gap-2">
                {listing.url && (
                  <a
                    href={listing.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="flex-1 text-center px-4 py-2 bg-gray-900 text-white rounded-md text-sm font-medium hover:bg-gray-700 transition-colors"
                  >
                    View on Grailed
                  </a>
                )}
              </div>
            </div>
          </div>
        ) : (
          <div className="text-center py-20 text-gray-500">
            Listing not found
          </div>
        )}
      </div>
    </div>
  );
}
