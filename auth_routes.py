from fastapi import APIRouter, status, Depends
from database import get_db
from fastapi.exceptions import HTTPException
from schemas import SignUpModel, LoginModel
from sqlalchemy.orm import Session
from models import User
from werkzeug.security import generate_password_hash, check_password_hash
from security import create_access_token, create_refresh_token, verify_token



auth_router = APIRouter(
    prefix="/auth",
    tags=["auth"]
)



@auth_router.get("/")
async def read_auth_root():
    return {"massage": "Auth Root"}


@auth_router.post("/signup", status_code=status.HTTP_201_CREATED) 
async def signup(user: SignUpModel, db: Session = Depends(get_db)):
    
    username = db.query(User).filter(User.username == user.username).first()
    if username:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,
                            detail=f"User with username {user.username} already exists")
    
    email = db.query(User).filter(User.email == user.email).first()
    if email:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,
                            detail=f"User with email {user.email} already exists")
    
    new_user = User(
        username=user.username,
        email=user.email,
        password=generate_password_hash(user.password),
        is_staff=False,
        is_active=True
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    return new_user
    



# login route 
@auth_router.post("/login")
async def login(user: LoginModel, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.username == user.username).first()
    
    if not db_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Invalid username or password")
    
    if not check_password_hash(db_user.password, user.password):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Invalid username or password")
    
    access_token = create_access_token(data={"sub": db_user.username, "user_id": db_user.id, "is_staff": db_user.is_staff})
    refresh_token = create_refresh_token(data={"sub": db_user.username, "user_id": db_user.id, "is_staff": db_user.is_staff})
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }
    
    
# refresh token route
@auth_router.post("/refresh")
async def refresh_token(Authorize: str = Depends(verify_token)):
    try:
        if not Authorize:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                                detail="Invalid or expired token")
        
        username = Authorize.get("sub")
        new_access_token = create_access_token(data={"sub": username})
        
        return {
            "username": username,
            "access_token": new_access_token,
            "token_type": "bearer"
        }
        
    except:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="Invalid or expired token")