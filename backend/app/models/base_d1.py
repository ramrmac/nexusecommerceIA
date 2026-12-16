"""Base model compatible con Cloudflare D1 (SQLite).

D1 usa BLOB para UUIDs (16 bytes) y TEXT para fechas/JSON.
Este módulo reemplaza base.py cuando se ejecuta en Workers.
"""

import uuid
from datetime import datetime, timezone
from typing import Optional, Union
from sqlalchemy import DateTime, LargeBinary, String, func, TypeDecorator
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Base declarativa para modelos D1."""
    pass


class UUIDType(TypeDecorator):
    """TypeDecorator para UUID almacenado como BLOB(16) en D1/SQLite.
    
    En Python: uuid.UUID
    En BD: bytes (16 bytes) o str hex
    """
    impl = LargeBinary
    cache_ok = True

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("length", 16)
        super().__init__(*args, **kwargs)

    def process_bind_param(self, value: Union[uuid.UUID, str, bytes, None], dialect) -> Optional[bytes]:
        """Convertir UUID/str/bytes → bytes(16) para almacenar."""
        if value is None:
            return None
        if isinstance(value, uuid.UUID):
            return value.bytes
        if isinstance(value, str):
            # Acepta hex con o sin guiones
            clean = value.replace("-", "")
            return bytes.fromhex(clean)
        if isinstance(value, bytes):
            if len(value) == 16:
                return value
            if len(value) == 32:
                return bytes.fromhex(value.decode())
        raise ValueError(f"Cannot convert {value!r} to UUID bytes")

    def process_result_value(self, value: Optional[bytes], dialect) -> Optional[uuid.UUID]:
        """Convertir bytes(16) → uuid.UUID para uso en Python."""
        if value is None:
            return None
        if isinstance(value, bytes):
            return uuid.UUID(bytes=value)
        if isinstance(value, str):
            return uuid.UUID(value)
        return value

    def python_type(self):
        return uuid.UUID


class TimestampMixin:
    """Mixin para timestamps created_at / updated_at como TEXT ISO 8601."""
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )


class UUIDMixin:
    """Mixin para PK UUID almacenada como BLOB(16)."""
    
    id: Mapped[uuid.UUID] = mapped_column(
        UUIDType(),
        primary_key=True,
        default=uuid.uuid4,
        nullable=False,
    )

    @property
    def id_hex(self) -> str:
        """UUID como string hex (32 chars) para APIs/responses JSON."""
        return self.id.hex if self.id else ""

    @property
    def id_str(self) -> str:
        """UUID como string estándar (con guiones) para APIs."""
        return str(self.id) if self.id else ""


class BaseModel(Base, UUIDMixin, TimestampMixin):
    """Modelo base con UUID (BLOB) y timestamps (TEXT ISO 8601)."""
    __abstract__ = True


class SoftDeleteMixin:
    """Mixin para soft delete."""
    
    deleted_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True, default=None
    )
    is_deleted: Mapped[bool] = mapped_column(default=False, nullable=False)

    def soft_delete(self) -> None:
        self.is_deleted = True
        self.deleted_at = datetime.now(timezone.utc)

    def restore(self) -> None:
        self.is_deleted = False
        self.deleted_at = None


# Helper para serialización JSON en modelos
def json_serializer(obj):
    """Serializador por defecto para campos JSON."""
    if isinstance(obj, uuid.UUID):
        return str(obj)
    if isinstance(obj, datetime):
        return obj.isoformat()
    raise TypeError(f"Type {type(obj)} not serializable")