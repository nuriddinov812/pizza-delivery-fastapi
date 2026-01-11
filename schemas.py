from pydantic import BaseModel
from typing import Optional

class SignUpModel(BaseModel):
    username: str
    email: str
    password: str


    class Config:
        from_attributes = True  
        
class LoginModel(BaseModel):
    username: str
    password: str
    
    
class OrderModel(BaseModel):
    quantity: int
    pizza_size: Optional[str] = "SMALL"

    class Config:
        from_attributes = True