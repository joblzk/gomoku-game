from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.database import Base, engine
from app.routers import auth_router, cart_router, orders_router, products_router

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Shop Demo", version="1.0.0")
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

app.include_router(auth_router)
app.include_router(products_router)
app.include_router(cart_router)
app.include_router(orders_router)


@app.get("/", response_class=HTMLResponse)
def index(request: Request) -> HTMLResponse:
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/products/{product_id}", response_class=HTMLResponse)
def product_detail_page(request: Request, product_id: int) -> HTMLResponse:
    return templates.TemplateResponse("product_detail.html", {"request": request, "product_id": product_id})


@app.get("/cart", response_class=HTMLResponse)
def cart_page(request: Request) -> HTMLResponse:
    return templates.TemplateResponse("cart.html", {"request": request})


@app.get("/login", response_class=HTMLResponse)
def login_page(request: Request) -> HTMLResponse:
    return templates.TemplateResponse("login.html", {"request": request})


@app.get("/register", response_class=HTMLResponse)
def register_page(request: Request) -> HTMLResponse:
    return templates.TemplateResponse("register.html", {"request": request})


@app.get("/orders", response_class=HTMLResponse)
def orders_page(request: Request) -> HTMLResponse:
    return templates.TemplateResponse("orders.html", {"request": request})
