from fastapi import APIRouter, Form, Request, Depends
from sqlmodel import Session
from fastapi.templating import Jinja2Templates
from .database import get_session
from . import crud, models
import pandas as pd
from sklearn.linear_model import LinearRegression
import numpy as np

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

# Index
@router.get("/")
def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

# Add Product
@router.post("/product")
def add_product(name: str = Form(...), stock: int = Form(...), session: Session = Depends(get_session)):
    prod = models.Product(name=name, stock=stock)
    crud.create_product(session, prod)
    return {"status": "success"}

# Add Sale
@router.post("/sale")
def add_sale(product_id: int = Form(...), quantity: int = Form(...), session: Session = Depends(get_session)):
    sale = models.Sale(product_id=product_id, quantity=quantity)
    crud.create_sale(session, sale)
    return {"status": "success"}

# Dashboard with Stock Prediction
@router.get("/dashboard")
def dashboard(request: Request, session: Session = Depends(get_session)):
    sales = crud.list_sales(session)
    products = crud.list_products(session)
    
    # DataFrame
    df_sales = pd.DataFrame([s.__dict__ for s in sales])
    df_pred = []

    for prod in products:
        df_prod = df_sales[df_sales["product_id"] == prod.id]
        if df_prod.empty:
            predicted_qty = 0
        else:
            # Aggregate by date
            df_daily = df_prod.groupby(df_prod["sale_date"].dt.date)["quantity"].sum().reset_index()
            df_daily["day_index"] = np.arange(len(df_daily))
            X = df_daily[["day_index"]]
            y = df_daily["quantity"]
            # Linear Regression
            model = LinearRegression()
            model.fit(X, y)
            predicted_qty = int(model.predict([[len(df_daily)]]))  # next day prediction
            predicted_qty = max(predicted_qty, 0)
        df_pred.append({"product": prod.name, "current_stock": prod.stock, "predicted_next_day": predicted_qty})

    df_dashboard = pd.DataFrame(df_pred)

    # Plotly chart
    import plotly.express as px
    fig = px.bar(df_dashboard, x="product", y=["current_stock", "predicted_next_day"], barmode="group", title="Stock vs Predicted Sales")
    chart_html = fig.to_html(full_html=False)

    return templates.TemplateResponse("dashboard.html", {"request": request, "chart_html": chart_html})
