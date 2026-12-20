from enum import StrEnum

from pydantic import BaseModel

DEFAULT_PAGINATION_LIMIT = 20


class SortableField(StrEnum):
    ID = "id"
    SKU = "sku"
    LABEL = "label"
    STOCK = "stock"
    WEIGHT = "weight"


class ProductStatus(StrEnum):
    DRAFT = "draft"
    SCHEDULED = "scheduled"
    VISIBLE = "visible"
    HIDDEN = "hidden"
    UNAVAILABLE = "unavailable"


class ProductVisibility(StrEnum):
    HIDDEN = "hidden"
    VISIBLE = "visible"
    UNAVAILABLE = "unavailable"


class Product(BaseModel):
    id: str
    sku: str
    label: str
    stock: int | None
    status: ProductStatus


class ProductCreate(BaseModel):
    sku: str
    name: str
    tax: float
    price_tax_excluded: float
    quantity: int
    category_id: int | None = None
    other_categories_id: list[int] | None = None
    ean13: str | None = None


class ProductUpdate(BaseModel):
    sku: str | None = None
    name: str | None = None
    tax: float | None = None
    price_tax_excluded: float | None = None


class ProductCreated(BaseModel):
    id: int
    sku: str
    name: str
    tax: float
    price_tax_excluded: float
    quantity: int | None
    visible: bool


class ProductDetail(ProductCreated):
    status: ProductStatus


class ProductResponse(BaseModel):
    page: int
    limit: int
    pages: int
    total: int
    results: list[Product]
