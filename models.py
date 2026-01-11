from sqlalchemy import Column, Integer, String, Text, ForeignKey, Boolean
from database import Base
from sqlalchemy.orm import relationship
from sqlalchemy_utils import ChoiceType

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)
    password = Column(Text,nullable=True)
    is_staff = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    
    orders = relationship("Orders", back_populates="user")
    
    def __repr__(self):
        return f"<User{self.username}"
    
    

class Orders(Base):
    __tablename__ = "orders"
    
    ORDER_STATTUS = (
        ('PENDING', 'Pending'),
        ('IN-TRANSIT', 'In-Transit'),
        ('DELIVERED', 'Delivered'),
    )
    
    PIZZA_SIZES = (
        ('SMALL', 'Small'),
        ('MEDIUM', 'Medium'),
        ('LARGE', 'Large'),
    )

    id = Column(Integer, primary_key=True, index=True)
    quantity = Column(Integer, nullable=False)
    order_status = Column(ChoiceType(ORDER_STATTUS), default='PENDING')
    pizza_size = Column(ChoiceType(PIZZA_SIZES),default='SMALL')
    
    user_id = Column(Integer, ForeignKey("users.id"))
    user = relationship("User", back_populates="orders")
    
    
    def __repr__(self):
        return f"<Choice{self.id}>"
    
