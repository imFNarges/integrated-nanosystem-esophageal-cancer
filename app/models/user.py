from sqlalchemy import Boolean, Column, DateTime, Enum as SAEnum, String, func
from sqlalchemy.orm import validates
from app.core.database import Base
from app.core.security.rbac import Role

class User(Base):
    __tablename__ = "users"
    user_id = Column(String(128), primary_key=True)
    username = Column(String(128), nullable=False, unique=True, index=True)
    email = Column(String(320), nullable=False, unique=True, index=True)
    hashed_password = Column(String(512), nullable=False)
    full_name = Column(String(256))
    role = Column(SAEnum(Role, native_enum=False, values_callable=lambda enum_cls: [item.value for item in enum_cls]), nullable=False, default=Role.DATA_SCIENTIST)
    is_active = Column(Boolean, nullable=False, default=True)
    mfa_enabled = Column(Boolean, nullable=False, default=False)
    last_login = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())

    @validates("role")
    def _normalize_role(self, key, value):
        return value.value if isinstance(value, Role) else str(value)
