"""Pydantic schemas for product-related requests and responses."""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum


class ProductCategoryEnum(str, Enum):
    """Product category enumeration."""
    RESIDENTIAL = "residential"
    COMMERCIAL = "commercial"
    INDUSTRIAL = "industrial"


class ProductBase(BaseModel):
    """Base product schema."""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    category: ProductCategoryEnum
    price: float = Field(..., gt=0)
    filtration_efficiency: Optional[float] = Field(None, ge=0, le=100)
    noise_level: Optional[float] = Field(None, ge=0)
    coverage_area: Optional[float] = Field(None, gt=0)
    filter_lifespan: Optional[int] = Field(None, gt=0)
    power_consumption: Optional[float] = Field(None, ge=0)
    features: Optional[List[str]] = None
    specifications: Optional[Dict[str, Any]] = None


class ProductCreate(ProductBase):
    """Schema for creating a product."""
    pass


class ProductUpdate(BaseModel):
    """Schema for updating a product."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    category: Optional[ProductCategoryEnum] = None
    price: Optional[float] = Field(None, gt=0)
    filtration_efficiency: Optional[float] = Field(None, ge=0, le=100)
    noise_level: Optional[float] = Field(None, ge=0)
    coverage_area: Optional[float] = Field(None, gt=0)
    filter_lifespan: Optional[int] = Field(None, gt=0)
    power_consumption: Optional[float] = Field(None, ge=0)
    features: Optional[List[str]] = None
    specifications: Optional[Dict[str, Any]] = None
    is_active: Optional[bool] = None


class ProductResponse(ProductBase):
    """Schema for product response."""
    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class ProductListResponse(BaseModel):
    """Schema for product list response."""
    total: int
    items: List[ProductResponse]
    page: int
    page_size: int
