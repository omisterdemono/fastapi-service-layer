from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete
from app.models.product import Product
from app.schemas.product import BulkPriceUpdateRequest, ProductCreate, ProductUpdate
from typing import List, Optional
from fastapi import HTTPException, status

class ProductService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_product(self, product_data: ProductCreate) -> Product:
        existing_product = await self._get_product_by_name(product_data.name)
        if existing_product:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Товар з назвою '{product_data.name}' вже існує"
            )

        new_product = Product(**product_data.model_dump())
        self.session.add(new_product)
        await self.session.commit()
        await self.session.refresh(new_product)
        return new_product

    async def get_product(self, product_id: int) -> Product:
        result = await self.session.execute(
            select(Product).where(Product.id == product_id)
        )
        product = result.scalar_one_or_none()
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Товар з ID {product_id} не знайдено"
            )
        return product

    async def get_all_products(
        self,
        min_price: Optional[float] = None,
        min_quantity: Optional[int] = None,
        name: Optional[str] = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[Product]:

        query = select(Product)

        if min_price is not None:
            query = query.where(Product.price >= min_price)

        if min_quantity is not None:
            query = query.where(Product.stock_quantity >= min_quantity)

        if name is not None:
            query = query.where(Product.name.ilike(f"%{name}%"))

        query = query.offset(skip).limit(limit)

        result = await self.session.execute(query)
        return list(result.scalars().all())


    async def update_product(self, product_id: int, product_data: ProductUpdate) -> Product:
        product = await self.get_product(product_id)

        update_data = product_data.model_dump(exclude_unset=True)

        if "name" in update_data:
            existing_product = await self._get_product_by_name(update_data["name"])
            if existing_product and existing_product.id != product_id:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Товар з назвою '{update_data['name']}' вже існує"
                )

        for field, value in update_data.items():
            setattr(product, field, value)

        await self.session.commit()
        await self.session.refresh(product)
        return product

    async def delete_product(self, product_id: int) -> None:
        product = await self.get_product(product_id)

        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Товар з ID {product_id} не знайдено"
            )
        
        await self.session.delete(product)
        await self.session.commit()

    async def reduce_stock(self, product_id: int, quantity: int) -> Product:
        if quantity <= 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Кількість має бути більше нуля"
            )

        product = await self.get_product(product_id)

        if product.stock_quantity < quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Недостатня кількість товару на складі. Доступно: {product.stock_quantity}"
            )

        product.stock_quantity -= quantity
        await self.session.commit()
        await self.session.refresh(product)
        return product

    async def _get_product_by_name(self, name: str) -> Optional[Product]:
        result = await self.session.execute(
            select(Product).where(Product.name == name)
        )
        return result.scalar_one_or_none()
    
    async def bulk_update_prices(self, data: BulkPriceUpdateRequest) -> List[Product]:
        if abs(data.price_change_percent) > 50:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Зміна ціни не може перевищувати ±50% за одну операцію"
            )

        result = await self.session.execute(
            select(Product).where(Product.id.in_(data.product_ids))
        )
        products = result.scalars().all()

        if len(products) != len(data.product_ids):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Деякі продукти не знайдено"
            )

        updated_products: List[Product] = []

        try:
            for product in products:
                new_price = product.price * (1 + data.price_change_percent / 100)

                if new_price < 1:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Нова ціна продукту '{product.name}' занадто низька ({new_price})"
                    )

                product.price = round(new_price, 2)
                updated_products.append(product)

            await self.session.commit()

            for p in updated_products:
                await self.session.refresh(p)

            return updated_products

        except Exception:
            await self.session.rollback()
            raise
