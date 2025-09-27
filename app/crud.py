from sqlmodel import Session, select
from . import models

# Products
def create_product(session: Session, product: models.Product):
    session.add(product)
    session.commit()
    session.refresh(product)
    return product

def list_products(session: Session):
    return session.exec(select(models.Product)).all()

# Sales
def create_sale(session: Session, sale: models.Sale):
    session.add(sale)
    session.commit()
    session.refresh(sale)
    return sale

def list_sales(session: Session):
    return session.exec(select(models.Sale)).all()
