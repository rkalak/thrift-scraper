import { NextResponse } from "next/server";
import { execFile } from "child_process";
import path from "path";
import { getDb } from "@/lib/db";
import type { ScrapeRun } from "@/lib/types";

let scrapeProcess: ReturnType<typeof execFile> | null = null;

export async function POST() {
  if (scrapeProcess) {
    return NextResponse.json(
      { status: "already_running", message: "A scrape is already in progress" },
      { status: 409 }
    );
  }

  try {
    const scraperDir = path.resolve(__dirname, "..", "..", "..", "..", "..");

    scrapeProcess = execFile(
      "python3",
      ["-m", "scraper.main", "--once"],
      { cwd: path.resolve(scraperDir, "..") },
      (error, stdout, stderr) => {
        scrapeProcess = null;
        if (error) {
          console.error("Scrape failed:", stderr);
        } else {
          console.log("Scrape completed:", stdout);
        }
      }
    );

    return NextResponse.json({
      status: "started",
      message: "Scrape started in background",
    });
  } catch (error) {
    console.error("Error starting scrape:", error);
    return NextResponse.json(
      { error: "Failed to start scrape" },
      { status: 500 }
    );
  }
}

export async function GET() {
  try {
    const db = getDb();
    const lastRun = db
      .prepare("SELECT * FROM scrape_runs ORDER BY started_at DESC LIMIT 1")
      .get() as ScrapeRun | undefined;

    const isRunning = scrapeProcess !== null;

    return NextResponse.json({
      is_running: isRunning,
      last_run: lastRun || null,
    });
  } catch (error) {
    return NextResponse.json({
      is_running: scrapeProcess !== null,
      last_run: null,
    });
  }
}
