"""Product service for database operations."""
import logging
from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_

from models import Product, ProductCategory
from schemas import ProductCreate, ProductUpdate

logger = logging.getLogger(__name__)


class ProductService:
    """Service for product operations."""
    
    @staticmethod
    def create_product(db: Session, product_data: ProductCreate) -> Product:
        """Create a new product."""
        try:
            product = Product(
                name=product_data.name,
                description=product_data.description,
                category=product_data.category,
                price=product_data.price,
                filtration_efficiency=product_data.filtration_efficiency,
                noise_level=product_data.noise_level,
                coverage_area=product_data.coverage_area,
                filter_lifespan=product_data.filter_lifespan,
                power_consumption=product_data.power_consumption,
                features=product_data.features,
                specifications=product_data.specifications,
            )
            db.add(product)
            db.commit()
            db.refresh(product)
            logger.info(f"Product created: {product.id} - {product.name}")
            return product
        except Exception as e:
            logger.error(f"Error creating product: {e}")
            db.rollback()
            raise
    
    @staticmethod
    def get_product(db: Session, product_id: int) -> Optional[Product]:
        """Get a product by ID."""
        try:
            product = db.query(Product).filter(Product.id == product_id).first()
            if not product:
                logger.warning(f"Product not found: {product_id}")
            return product
        except Exception as e:
            logger.error(f"Error getting product: {e}")
            raise
    
    @staticmethod
    def get_products(
        db: Session,
        skip: int = 0,
        limit: int = 10,
        category: Optional[str] = None,
        is_active: bool = True,
    ) -> tuple[List[Product], int]:
        """Get products with pagination and filtering."""
        try:
            query = db.query(Product).filter(Product.is_active == is_active)
            
            if category:
                query = query.filter(Product.category == category)
            
            total = query.count()
            products = query.offset(skip).limit(limit).all()
            
            logger.info(f"Retrieved {len(products)} products (total: {total})")
            return products, total
        except Exception as e:
            logger.error(f"Error getting products: {e}")
            raise
    
    @staticmethod
    def search_products(
        db: Session,
        query: str,
        skip: int = 0,
        limit: int = 10,
    ) -> tuple[List[Product], int]:
        """Search products by name or description."""
        try:
            search_filter = or_(
                Product.name.ilike(f"%{query}%"),
                Product.description.ilike(f"%{query}%"),
            )
            
            db_query = db.query(Product).filter(
                and_(search_filter, Product.is_active == True)
            )
            
            total = db_query.count()
            products = db_query.offset(skip).limit(limit).all()
            
            logger.info(f"Found {len(products)} products matching '{query}'")
            return products, total
        except Exception as e:
            logger.error(f"Error searching products: {e}")
            raise
    
    @staticmethod
    def update_product(
        db: Session,
        product_id: int,
        product_data: ProductUpdate,
    ) -> Optional[Product]:
        """Update a product."""
        try:
            product = db.query(Product).filter(Product.id == product_id).first()
            if not product:
                logger.warning(f"Product not found for update: {product_id}")
                return None
            
            update_data = product_data.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(product, field, value)
            
            db.commit()
            db.refresh(product)
            logger.info(f"Product updated: {product_id}")
            return product
        except Exception as e:
            logger.error(f"Error updating product: {e}")
            db.rollback()
            raise
    
    @staticmethod
    def delete_product(db: Session, product_id: int) -> bool:
        """Soft delete a product."""
        try:
            product = db.query(Product).filter(Product.id == product_id).first()
            if not product:
                logger.warning(f"Product not found for deletion: {product_id}")
                return False
            
            product.is_active = False
            db.commit()
            logger.info(f"Product deleted (soft): {product_id}")
            return True
        except Exception as e:
            logger.error(f"Error deleting product: {e}")
            db.rollback()
            raise
    
    @staticmethod
    def get_products_by_category(
        db: Session,
        category: ProductCategory,
        skip: int = 0,
        limit: int = 10,
    ) -> tuple[List[Product], int]:
        """Get products by category."""
        try:
            query = db.query(Product).filter(
                and_(Product.category == category, Product.is_active == True)
            )
            
            total = query.count()
            products = query.offset(skip).limit(limit).all()
            
            logger.info(f"Retrieved {len(products)} products in category {category}")
            return products, total
        except Exception as e:
            logger.error(f"Error getting products by category: {e}")
            raise
    
    @staticmethod
    def get_products_by_budget(
        db: Session,
        max_price: float,
        skip: int = 0,
        limit: int = 10,
    ) -> tuple[List[Product], int]:
        """Get products within a budget."""
        try:
            query = db.query(Product).filter(
                and_(Product.price <= max_price, Product.is_active == True)
            ).order_by(Product.price.asc())
            
            total = query.count()
            products = query.offset(skip).limit(limit).all()
            
            logger.info(f"Retrieved {len(products)} products within budget ${max_price}")
            return products, total
        except Exception as e:
            logger.error(f"Error getting products by budget: {e}")
            raise
