from fastapi import APIRouter, Depends, status
from fastapi.exceptions import HTTPException
from sqlalchemy.orm import Session
from models import Orders, User
from schemas import OrderModel
from security import verify_token
from database import get_db


order_router = APIRouter(
    prefix="/orders",
    tags=["orders"]
)


@order_router.get("/")
async def read_orders_root(current_user: dict = Depends(verify_token), db: Session = Depends(get_db)):
    user_id = current_user.get("user_id")
    
    if current_user.get("is_staff"):
        orders = db.query(Orders).all()
    else:
        orders = db.query(Orders).filter(Orders.user_id == user_id).all()
    
    return {
        "message": "Orders Root",
        "user_id": user_id,
        "orders": [
            {
                "id": order.id,
                "quantity": order.quantity,
                "order_status": str(order.order_status),
                "pizza_size": str(order.pizza_size),
                "user_id": order.user_id
            }
            for order in orders
        ]
    }


@order_router.post("/order", status_code=status.HTTP_201_CREATED)
async def create_order(order: OrderModel, current_user: dict = Depends(verify_token), db: Session = Depends(get_db)):
    user_id = current_user.get("user_id")
    
    # Create order with user_id from token
    new_order = Orders(
        quantity=order.quantity,    
        pizza_size=order.pizza_size,
        user_id=user_id
    )
        
    db.add(new_order)
    db.commit()
    db.refresh(new_order)
    
    return {
        "id": new_order.id,
        "quantity": new_order.quantity,
        "order_status": str(new_order.order_status),
        "pizza_size": str(new_order.pizza_size),
        "user_id": new_order.user_id
    }
    

@order_router.get("/order/{order_id}")
async def get_order(order_id: int, current_user: dict = Depends(verify_token), db: Session = Depends(get_db)):
    if current_user.get("is_staff"):
        order = db.query(Orders).filter(Orders.id == order_id).first()        
    else:
        order = db.query(Orders).filter(Orders.id == order_id, Orders.user_id == current_user.get("user_id")).first()
    
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Order not found")
    
    return {
        "id": order.id,
        "quantity": order.quantity,
        "order_status": str(order.order_status),
        "pizza_size": str(order.pizza_size),
        "user_id": order.user_id
    }


@order_router.put("/order/{order_id}")
async def update_order(order_id: int, order_update: OrderModel, current_user: dict = Depends(verify_token), db: Session = Depends(get_db)):
    if current_user.get("is_staff"):
        order = db.query(Orders).filter(Orders.id == order_id).first()
    else:
        order = db.query(Orders).filter(Orders.id == order_id, Orders.user_id == current_user.get("user_id")).first()
    
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Order not found")
    
    order.quantity = order_update.quantity
    order.pizza_size = order_update.pizza_size
    
    db.commit()
    db.refresh(order)
    
    return {
        "id": order.id,
        "quantity": order.quantity,
        "order_status": str(order.order_status),
        "pizza_size": str(order.pizza_size),
        "user_id": order.user_id
    }


@order_router.delete("/order/{order_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_order(order_id: int, current_user: dict = Depends(verify_token), db: Session = Depends(get_db)):
    if current_user.get("is_staff"):
        order = db.query(Orders).filter(Orders.id == order_id).first()
    else:
        order = db.query(Orders).filter(Orders.id == order_id, Orders.user_id == current_user.get("user_id")).first()
    
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Order not found")
    
    db.delete(order)
    db.commit()
    
    return None
