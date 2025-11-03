from sqlalchemy import Column, Integer, String
from .base import BaseModel

class Permission(BaseModel):
    __tablename__ = "permissions"
    
    id = Column(Integer, primary_key=True, index=True)
    resource = Column(String(100), nullable=False, index=True)
    action = Column(String(50), nullable=False)
    description = Column(String(255), nullable=True)
    
    def __repr__(self):
        return f"<Permission(resource='{self.resource}', action='{self.action}')>"