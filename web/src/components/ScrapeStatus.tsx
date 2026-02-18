"use client";

import { useState, useEffect, useCallback } from "react";

interface ScrapeStatusData {
  is_running: boolean;
  last_run: {
    started_at: string;
    completed_at: string | null;
    status: string;
    listings_found: number;
    listings_new: number;
  } | null;
}

export function ScrapeStatus() {
  const [status, setStatus] = useState<ScrapeStatusData | null>(null);
  const [triggering, setTriggering] = useState(false);

  const fetchStatus = useCallback(async () => {
    try {
      const res = await fetch("/api/scrape");
      if (res.ok) setStatus(await res.json());
    } catch {}
  }, []);

  useEffect(() => {
    fetchStatus();
    const interval = setInterval(fetchStatus, 10000);
    return () => clearInterval(interval);
  }, [fetchStatus]);

  const triggerScrape = async () => {
    setTriggering(true);
    try {
      await fetch("/api/scrape", { method: "POST" });
      await fetchStatus();
    } catch {}
    setTriggering(false);
  };

  const formatTime = (iso: string) => {
    const d = new Date(iso + "Z");
    return d.toLocaleString();
  };

  return (
    <div className="flex items-center gap-3 text-sm">
      {status?.last_run && (
        <div className="text-gray-500 text-right hidden sm:block">
          <div>
            Last scrape: {formatTime(status.last_run.started_at)}
          </div>
          <div>
            {status.last_run.listings_found} found &middot;{" "}
            {status.last_run.listings_new} new
          </div>
        </div>
      )}
      {status?.is_running && (
        <span className="inline-flex items-center gap-1.5 text-blue-600">
          <span className="w-2 h-2 rounded-full bg-blue-500 animate-pulse" />
          Scraping...
        </span>
      )}
      <button
        onClick={triggerScrape}
        disabled={triggering || status?.is_running}
        className="px-3 py-1.5 bg-gray-900 text-white text-sm rounded-md hover:bg-gray-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
      >
        Scrape Now
      </button>
    </div>
  );
}
