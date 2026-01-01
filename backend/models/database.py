"""
SQLAlchemy database models for the Air Filtration LLM API.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, Float, DateTime, Boolean, ForeignKey, JSON, Enum as SQLEnum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
import enum

Base = declarative_base()


class ProductCategory(str, enum.Enum):
    """Product category enumeration."""
    RESIDENTIAL = "residential"
    COMMERCIAL = "commercial"
    INDUSTRIAL = "industrial"


class QueryType(str, enum.Enum):
    """Query type enumeration."""
    PRODUCT_RECOMMENDATION = "product_recommendation"
    AIR_QUALITY_ANALYSIS = "air_quality_analysis"
    MAINTENANCE_ADVICE = "maintenance_advice"
    GENERAL_INQUIRY = "general_inquiry"


class Product(Base):
    """Product model for air filtration products."""
    __tablename__ = "products"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text)
    category = Column(SQLEnum(ProductCategory), nullable=False)
    price = Column(Float, nullable=False)
    filtration_efficiency = Column(Float)  # Percentage (0-100)
    noise_level = Column(Float)  # dB
    coverage_area = Column(Float)  # Square feet
    filter_lifespan = Column(Integer)  # Days
    power_consumption = Column(Float)  # Watts
    features = Column(JSON)  # Array of features
    specifications = Column(JSON)  # Detailed specifications
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    recommendations = relationship("Recommendation", back_populates="product")
    
    def __repr__(self):
        return f"<Product(id={self.id}, name={self.name})>"


class CustomerQuery(Base):
    """Customer query model for tracking user inquiries."""
    __tablename__ = "customer_queries"
    
    id = Column(Integer, primary_key=True, index=True)
    query_text = Column(Text, nullable=False)
    query_type = Column(SQLEnum(QueryType), nullable=False)
    customer_id = Column(String(255), nullable=True, index=True)  # Anonymous or identified
    air_quality_concern = Column(String(255))  # e.g., "allergies", "pollution", "odor"
    room_size = Column(Float)  # Square feet
    budget = Column(Float)  # USD
    preferences = Column(JSON)  # User preferences
    response = Column(Text)  # LLM response
    response_time_ms = Column(Integer)  # Processing time
    cache_hit = Column(Boolean, default=False)
    llm_tokens_used = Column(Integer)  # Token count for analytics
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    recommendations = relationship("Recommendation", back_populates="query")
    
    def __repr__(self):
        return f"<CustomerQuery(id={self.id}, type={self.query_type})>"


class Recommendation(Base):
    """Recommendation model linking queries to products."""
    __tablename__ = "recommendations"
    
    id = Column(Integer, primary_key=True, index=True)
    query_id = Column(Integer, ForeignKey("customer_queries.id"), nullable=False, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False, index=True)
    relevance_score = Column(Float)  # 0-1 score
    reasoning = Column(Text)  # Why this product was recommended
    rank = Column(Integer)  # Ranking in recommendation list
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    query = relationship("CustomerQuery", back_populates="recommendations")
    product = relationship("Product", back_populates="recommendations")
    
    def __repr__(self):
        return f"<Recommendation(query_id={self.query_id}, product_id={self.product_id})>"


class CachedResponse(Base):
    """Cached LLM response model for query optimization."""
    __tablename__ = "cached_responses"
    
    id = Column(Integer, primary_key=True, index=True)
    query_hash = Column(String(64), unique=True, nullable=False, index=True)  # SHA256 hash
    query_text = Column(Text, nullable=False)
    response = Column(Text, nullable=False)
    hit_count = Column(Integer, default=0)  # Number of cache hits
    tokens_saved = Column(Integer, default=0)  # Cumulative tokens saved
    created_at = Column(DateTime, default=datetime.utcnow)
    last_accessed = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    expires_at = Column(DateTime)  # Cache expiration time
    
    def __repr__(self):
        return f"<CachedResponse(query_hash={self.query_hash})>"


class LLMUsageAnalytics(Base):
    """Analytics model for tracking LLM usage."""
    __tablename__ = "llm_usage_analytics"
    
    id = Column(Integer, primary_key=True, index=True)
    date = Column(DateTime, default=datetime.utcnow, index=True)
    total_queries = Column(Integer, default=0)
    total_tokens_used = Column(Integer, default=0)
    cache_hits = Column(Integer, default=0)
    cache_misses = Column(Integer, default=0)
    average_response_time_ms = Column(Float)
    error_count = Column(Integer, default=0)
    total_cost = Column(Float, default=0.0)  # Estimated cost
    
    def __repr__(self):
        return f"<LLMUsageAnalytics(date={self.date})>"


class QueryAnalytics(Base):
    """Analytics model for tracking query patterns."""
    __tablename__ = "query_analytics"
    
    id = Column(Integer, primary_key=True, index=True)
    date = Column(DateTime, default=datetime.utcnow, index=True)
    query_type = Column(SQLEnum(QueryType), nullable=False)
    count = Column(Integer, default=0)
    top_concerns = Column(JSON)  # Most common air quality concerns
    average_budget = Column(Float)
    average_room_size = Column(Float)
    
    def __repr__(self):
        return f"<QueryAnalytics(date={self.date}, type={self.query_type})>"
