from sqlalchemy import Column, Integer, String, Text, DECIMAL, Boolean
from sqlalchemy.orm import relationship
from .base import BaseModel

class UserLevel(BaseModel):
    __tablename__ = "user_levels"
    
    name = Column(String(50), unique=True, nullable=False)
    level = Column(Integer, unique=True, nullable=False)
    description = Column(Text, nullable=True)
    
    # 关联用户
    users = relationship("User", back_populates="level")