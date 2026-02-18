"use client";

import { ScrapeStatus } from "./ScrapeStatus";

export function Header() {
  return (
    <header className="bg-white border-b border-gray-200 sticky top-0 z-30">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4 flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold tracking-tight">
            Cropped Jacket Finder
          </h1>
          <p className="text-sm text-gray-500 mt-0.5">
            Grailed outerwear &middot; Length &le; 24&quot;
          </p>
        </div>
        <ScrapeStatus />
      </div>
    </header>
  );
}
