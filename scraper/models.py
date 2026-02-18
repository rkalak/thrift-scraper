from pydantic import BaseModel
from typing import Optional


class AlgoliaHit(BaseModel):
    id: int
    title: Optional[str] = None
    price: Optional[int] = None
    measurement_count: Optional[int] = 0
    cover_photo_url: Optional[str] = None
    designer: Optional[str] = None
    size: Optional[str] = None


class Measurement(BaseModel):
    measurement_type: str
    value_inches: float
    source: str  # 'structured' | 'description_parsed'
    raw_text: Optional[str] = None


class Photo(BaseModel):
    url: str
    width: Optional[int] = None
    height: Optional[int] = None
    position: int = 0


class ListingDetail(BaseModel):
    external_id: str
    url: Optional[str] = None
    title: Optional[str] = None
    description: Optional[str] = None
    designer: Optional[str] = None
    category: Optional[str] = None
    department: Optional[str] = None
    size: Optional[str] = None
    price_cents: Optional[int] = None
    condition: Optional[str] = None
    color: Optional[str] = None
    seller_username: Optional[str] = None
    length_inches: Optional[float] = None
    chest_inches: Optional[float] = None
    shoulders_inches: Optional[float] = None
    sleeve_inches: Optional[float] = None
    length_source: Optional[str] = None
    cover_photo_url: Optional[str] = None
    is_sold: bool = False
    measurement_count: int = 0
    photos: list[Photo] = []
    measurements: list[Measurement] = []
