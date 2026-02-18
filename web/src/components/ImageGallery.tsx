"use client";

import { useState } from "react";
import type { ListingPhoto } from "@/lib/types";

interface ImageGalleryProps {
  photos: ListingPhoto[];
}

export function ImageGallery({ photos }: ImageGalleryProps) {
  const [selectedIndex, setSelectedIndex] = useState(0);
  const [lightbox, setLightbox] = useState(false);

  if (photos.length === 0) {
    return (
      <div className="aspect-[3/4] bg-gray-100 rounded-lg flex items-center justify-center text-gray-400">
        No photos
      </div>
    );
  }

  const current = photos[selectedIndex];

  return (
    <>
      <div>
        {/* Main image */}
        <div
          className="aspect-[3/4] bg-gray-100 rounded-lg overflow-hidden cursor-zoom-in"
          onClick={() => setLightbox(true)}
        >
          <img
            src={current.url}
            alt=""
            className="w-full h-full object-cover"
          />
        </div>

        {/* Thumbnails */}
        {photos.length > 1 && (
          <div className="flex gap-2 mt-2 overflow-x-auto pb-1">
            {photos.map((photo, i) => (
              <button
                key={photo.id}
                onClick={() => setSelectedIndex(i)}
                className={`w-14 h-14 flex-shrink-0 rounded overflow-hidden border-2 transition-colors ${
                  i === selectedIndex
                    ? "border-gray-900"
                    : "border-transparent hover:border-gray-300"
                }`}
              >
                <img
                  src={photo.url}
                  alt=""
                  className="w-full h-full object-cover"
                />
              </button>
            ))}
          </div>
        )}
      </div>

      {/* Lightbox */}
      {lightbox && (
        <div
          className="fixed inset-0 bg-black/90 z-50 flex items-center justify-center"
          onClick={() => setLightbox(false)}
        >
          <button
            className="absolute top-4 right-4 text-white text-2xl hover:text-gray-300"
            onClick={() => setLightbox(false)}
          >
            &times;
          </button>

          {photos.length > 1 && (
            <>
              <button
                className="absolute left-4 top-1/2 -translate-y-1/2 text-white text-3xl hover:text-gray-300 px-2"
                onClick={(e) => {
                  e.stopPropagation();
                  setSelectedIndex((i) => (i - 1 + photos.length) % photos.length);
                }}
              >
                &#8249;
              </button>
              <button
                className="absolute right-4 top-1/2 -translate-y-1/2 text-white text-3xl hover:text-gray-300 px-2"
                onClick={(e) => {
                  e.stopPropagation();
                  setSelectedIndex((i) => (i + 1) % photos.length);
                }}
              >
                &#8250;
              </button>
            </>
          )}

          <img
            src={current.url}
            alt=""
            className="max-h-[90vh] max-w-[90vw] object-contain"
            onClick={(e) => e.stopPropagation()}
          />

          <div className="absolute bottom-4 text-white text-sm">
            {selectedIndex + 1} / {photos.length}
          </div>
        </div>
      )}
    </>
  );
}
