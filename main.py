from fastapi import FastAPI, Depends
from auth_routes import auth_router
from order_routes import order_router




app = FastAPI()

@app.get("/")
async def read_root():
    return {"Hello": "World"}

app.include_router(auth_router)
app.include_router(order_router)