import { NextRequest, NextResponse } from "next/server";
import { getListings } from "@/lib/queries";

export async function GET(request: NextRequest) {
  try {
    const { searchParams } = new URL(request.url);

    const params = {
      page: parseInt(searchParams.get("page") || "1"),
      per_page: parseInt(searchParams.get("per_page") || "24"),
      size: searchParams.get("size") || undefined,
      max_length: searchParams.get("max_length")
        ? parseFloat(searchParams.get("max_length")!)
        : undefined,
      min_price: searchParams.get("min_price")
        ? parseFloat(searchParams.get("min_price")!)
        : undefined,
      max_price: searchParams.get("max_price")
        ? parseFloat(searchParams.get("max_price")!)
        : undefined,
      keyword: searchParams.get("keyword") || undefined,
      sort: searchParams.get("sort") || undefined,
      has_length: searchParams.get("has_length") === "true",
    };

    const result = getListings(params);
    return NextResponse.json(result);
  } catch (error) {
    console.error("Error fetching listings:", error);
    return NextResponse.json(
      { error: "Failed to fetch listings" },
      { status: 500 }
    );
  }
}
