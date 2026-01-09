from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.db.session import get_db
from app.core.auth import get_current_active_user, require_roles
from app.schemas.user import User, UserCreate, UserUpdate
from app.models.user import User as UserModel, TeamRole
from app.core.security import get_password_hash

router = APIRouter()


@router.get("/", response_model=List[User])
def read_users(
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(require_roles([TeamRole.PLATFORM_ADMIN, TeamRole.TEAM_ADMIN]))
):
    """Get all users (requires admin role)"""
    users = db.query(UserModel).offset(skip).limit(limit).all()
    return users


@router.post("/", response_model=User)
def create_user(
    user: UserCreate, 
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(require_roles([TeamRole.PLATFORM_ADMIN]))
):
    """Create a new user (platform admin only)"""
    # Check if user already exists
    db_user = db.query(UserModel).filter(UserModel.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create new user with proper password hashing
    db_user = UserModel(
        email=user.email,
        name=user.name,
        hashed_password=get_password_hash(user.password),
        status=user.status
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


@router.get("/{user_id}", response_model=User)
def read_user(
    user_id: str, 
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_active_user)
):
    """Get a specific user"""
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Users can only view their own profile unless they're admin
    if user_id != current_user.id:
        # Check if current user has admin privileges
        from app.core.auth import is_platform_admin
        if not is_platform_admin(current_user, db):
            raise HTTPException(status_code=403, detail="Not authorized to view this user")
    
    return user


@router.put("/{user_id}", response_model=User)
def update_user(
    user_id: str,
    user_update: UserUpdate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_active_user)
):
    """Update a user"""
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Users can only update their own profile unless they're admin
    if user_id != current_user.id:
        from app.core.auth import is_platform_admin
        if not is_platform_admin(current_user, db):
            raise HTTPException(status_code=403, detail="Not authorized to update this user")
    
    # Update user fields
    if user_update.email is not None:
        # Check if email is already taken
        existing_user = db.query(UserModel).filter(
            UserModel.email == user_update.email,
            UserModel.id != user_id
        ).first()
        if existing_user:
            raise HTTPException(status_code=400, detail="Email already registered")
        user.email = user_update.email
    
    if user_update.name is not None:
        user.name = user_update.name
    
    if user_update.status is not None:
        # Only platform admins can change user status
        from app.core.auth import is_platform_admin
        if not is_platform_admin(current_user, db):
            raise HTTPException(status_code=403, detail="Not authorized to change user status")
        user.status = user_update.status
    
    db.commit()
    db.refresh(user)
    return user