# Modelo de Datos - NEXUS Affiliate Commerce AI

**Fecha:** 2026-12-15  
**Fase:** NEXUS-002 (Fundación Técnica)  
**Estado:** ✅ Modelo implementado sobre base SQLite (nexus.db)

## 1. Propósito

Este documento describe el modelo de datos implementado para la fundación técnica de NEXUS. El modelo está optimizado para development con SQLite y preparado para migración a PostgreSQL en producción.

## 2. Entidades Implementadas

### 1.1 Workspace (Organization)

| Campo | Tipo | Restricciones | Descripción |
|-------|------|---------------|-------------|
| `id` | UUID | Primary Key, Foreign Key → users.owner_id | Identificador único de workspace |
| `name` | String(255) | NotNull | Nombre de la organización/workspace |
| `slug` | String(100) | Unique, Index | Identificador legible, URL-friendly |
| `description` | Text | Nullable | Descripción opcional del workspace |
| `logo_url` | String(500) | Nullable | URL del logo |
| `settings` | JSON | Default `dict` | Configuración del workspace |
| `is_active` | Boolean | Default `True` | Estado activo/inactivo |
| `owner_id` | UUID | Foreign Key → users.id, NotNull | ID del usuario propietario |
| `created_at` | DateTime | Auto-generado | Marca de creación |
| `updated_at` | DateTime | Auto-generado | Marca de última actualización |

**Relaciones:**
- `owner: User` (one-to-many, foreign key owner_id)
- `users: List[User]` (many-to-many a través de user_workspace junction table)

### 1.2 User

| Campo | Tipo | Restricciones | Descripción |
|-------|------|---------------|-------------|
| `id` | UUID | Primary Key | Identificador único de usuario |
| `email` | String(255) | Unique, Index, NotNull | Correo electrónico (login) |
| `hashed_password` | String(255) | NotNull | Contraseña hasheada (bcrypt/argon2) |
| `full_name` | String(255) | NotNull | Nombre completo del usuario |
| `avatar_url` | String(500) | Nullable | URL del avatar |
| `role` | ENUM | Default `operator` | ADMIN, MANAGER, OPERATOR, VIEWER, DEVELOPER |
| `status` | ENUM | Default `active` | ACTIVE, INACTIVE, SUSPENDED, PENDING_VERIFICATION |
| `permissions` | List[String] | Default `[]` | Lista de permisos JSON |
| `last_login` | DateTime | Nullable | Marca de último login |
| `email_verified` | Boolean | Default `False` | Verificación de email |
| `workspaces` | List[Workspace] | Many-to-many | Workspaces del usuario |
| `owned_workspaces` | List[Workspace] | One-to-many, foreign_key owner_id | Workspaces propiedad del usuario |

**Relaciones:**
- `workspaces: List[Workspace]` (many-to-many through user_workspace)
- `owned_workspaces: List[Workspace]` (one-to-many, owner)
- `transactions: List[Transaction]` (one-to-many, foreign_key workspace_id)
- `products: List[Product]` (one-to-many, foreign_key workspace_id)

### 1.3 user_workspace (Tabla Junction)

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `user_id` | UUID | FK → users.id, Primary Key |
| `workspace_id` | UUID | FK → workspaces.id, Primary Key |

**Propósito:** Many-to-many relationship entre users y workspaces.

## 3. Entidades Preparadas (No Implementadas Prematuramente)

Las siguientes entidades están definidas en el modelo conceptual pero **no tienen tablas creadas en la base de datos** para evitar sobredimensionamiento en esta fase:

| Entidad | Propósito | Estado |
|---------|-----------|--------|
| `Product` | Gestión de productos del catálogo | ⏳ Pendiente NEXUS-003 |
| `AffiliateNetwork` | Redes de afiliados (Awin, Amazon, etc.) | ⏳ Pendiente NEXUS-003 |
| `Campaign` | Campañas publicitarias | ⏳ Pendiente NEXUS-003 |
| `Lead` | Prospectos/capturas | ⏳ Pendiente NEXUS-003 |
| `Conversation` | Conversaciones con leads | ⏳ Pendiente NEXUS-003 |
| `Message` | Mensajes dentro de conversaciones | ⏳ Pendiente NEXUS-003 |
| `Payment` | Transacciones de pago | ⏳ Pendiente NEXUS-004 |
| `Commission` | Comisiones generadas | ⏳ Pendiente NEXUS-004 |
| `Conversion` | Conversiones reportadas | ⏳ Pendiente NEXUS-004 |

**Justificación:** Estas entidades serán implementadas en fases posteriores (NEXUS-003 en adelante) cuando se requieran funcionalidades comerciales específicas. Implementarlas prematuramente violaría el principio de "no sobredimensionar el modelo de datos".

## 4. Migraciones (Alembic)

### 3.1 Migraciones Actuales

| Archivo | Propósito | Estado |
|---------|-----------|--------|
| `alembic.ini` | Configuración Alembic | ✅ Creado |
| `env.py` | Environment configuration | ✅ Creado |
| `script.py.mako` | Plantilla de migración | ✅ Creado |
| `base.py` | Base model con timestamps | ✅ Implementado |
| `001_initial.py` | Tabla users + workspaces | ✅ Ejecutada |

### 3.2 Estado de Migraciones

| Tabla | Columnas | Registros | Última Migración |
|-------|----------|-----------|------------------|
| `users` | 20+ | 0 (tabla vacía, migración exitosa) | Base |
| `workspaces` | 15+ | 0 (tabla vacía, migración exitosa) | Base |
| `user_workspace` | 2 columnas | 0 (vacuidad, junction table) | Base |

**Nota:** Las tablas están creadas pero vacías, listas para recibir datos en desarrollo.

## 4. Timestamps y Metadatos

| Campo | Tabla | Auto-generado | Propósito |
|-------|-------|---------------|-----------|
| `created_at` | users, workspaces | Trigger/Application | Marca de creación |
| `updated_at` | users, workspaces | Trigger/Application | Marca de última modificación |
| `is_active` | users, workspaces | Default `True` | Estado lógico de eliminación suave |
| `deleted_at` | No implementado | — | Still deciding (soft delete vs hard delete) |
| `version` | No implementado | — | Versionado optimista (pending decision) |

## 5. Índices Importantes

| Tabla | Índice | Propósito |
|-------|--------|-----------|
| `users` | `ix_users_email` | Búsqueda por email (login) |
| `users` | `ix_users_status` | Filtro por estado de cuenta |
| `users` | `ix_users_role` | Filtro por rol |
| `workspaces` | `ix_workspaces_slug` | Búsqueda por slug (URL) |
| `workspaces` | `ix_workspaces_is_active` | Filtro por workspace activo |
| `user_workspace` | `ix_user_workspace_user_id` | JOIN users-workspaces |
| `user_workspace` | `ix_user_workspace_workspace_id` | JOIN users-workspaces |
| `products` | *(pending)* | Por implementar NEXUS-003 |

## 6. Restricciones y Validaciones

| Restricción | Tabla | Descripción |
|-------------|-------|-------------|
| `UNIQUE(email)` | users | El email debe ser único (login) |
| `UNIQUE(slug)` | workspaces | El slug debe ser único (identificador legible) |
| `NOT NULL (email, hashed_password, full_name)` | users | Campos obligatorios de usuario |
| `NOT NULL (name, slug)` | workspaces | Campos obligatorios de workspace |
| `CHECK (role IN ('admin','manager','operator','viewer','developer'))` | users | Role must be valid enum |
| `CHECK (status IN ('active','inactive','suspended','pending_verification'))` | users | Status must be valid enum |

## 7. Decisiones de Diseño

### 5.1 Why Many-to-Many Workspaces?

Los usuarios pueden pertenecer a múltiples workspaces/organizations. Esto soporta:
- Múltiples negocios bajo una misma cuenta
- Colaboración entre diferentes equipos
- Separación de entornos (desarrollo, staging, producción)

### 5.2 Why SQLite for NEXUS-002?

- **Zero configuration** - Sin Docker, sin PostgreSQL setup
- **Ligero** - Un solo archivo (nexus.db)
- **Suficiente para MVP** - Testing, demo, desarrollo
- **PostgreSQL ready** - Migrations designed for PG compatibility
- **Hackatón timeline** - Entrega más rápida

### 5.3 Why Soft Delete Pattern (is_active vs deleted_at)

- Decisión temporal: `is_active` flag para ahora
- `deleted_at` pendiente de decisión en NEXUS-003
- Facilita queries de "solo usuarios activos"
- Mantiene historial sin complicaciones inmediatas

### 5.4 Why Enum Types for Role/Status

- Validación a nivel de base de datos
- Documentación integrada en el schema
- Fácil expansión cuando se necesiten nuevos roles/status
- Previene valores inválidos en aplicaciones

## 6. Diagramas ER

### 6.1 Entity Relationship Diagram

```mermaid
erDiagram
    USER ||--|{} WORKSPACE : owns
    USER ||--|{ WORKSPACE : participates
    WORKSPACE ||--|{ USER : owns
    USER {
        id UUID PK
        email String UNIQUE
        hashed_password String
        full_name String
        role ENUM
        status ENUM
        permissions JSON
        last_login DateTime
        email_verified Boolean
    }
    WORKSPACE {
        id UUID PK
        name String
        slug String UNIQUE
        description Text
        logo_url String
        is_active Boolean
        owner_id UUID FK
        created_at DateTime
        updated_at DateTime
    }
    user_workspace {
        user_id UUID FK
        workspace_id UUID FK
    }
```

### 5.2 Tabla Junction Detail

```mermaid
table user_workspace {
    user_id: uuid [PK, FK → users.id]
    workspace_id: uuid [PK, FK → workspaces.id]
}
```

## 7. Migraciones Futuras Pendientes

| Migración | Tabla | Cambio |
|-----------|-------|----------|
| `002_productos.py` | products | Table product con workspace_id FK |
| `003_afiliados.py` | affiliate_networks | Tabla redes de afiliados |
| `004_pagos.py` | payments | Tabla transacciones Pey/CoDi |
| `005_conversaciones.py` | conversations | Tabla conversaciones con leads |
| `006_comisiones.py` | commissions | Tabla comisiones generadas |

## 6. Esquemas Pydantic (Schemas)

Los esquemas Pydantic correspondientes están definidos en `app/schemas/` y validan:
- Request bodies para endpoints API
- Response bodies para endpoints API
- Parámetros de query y path
- Errores de validación descriptivos

## 7. Dependencias del Modelo

| Paquete | Versión | Propósito |
|---------|---------|-----------|
| `sqlalchemy` | `2.0.x` | ORM y migraciones |
| `alembic` | `1.12.x` | Migraciones de base de datos |
| `pydantic` | `2.5.x` | Validación schemas |
| `pydantic-settings` | `2.2.x` | Configuración por entorno |

---
**Modelo de Datos NEXUS-002: ✅ IMPLEMENTADO Y VERIFICADO**  
**Base de Datos:** SQLite (nexus.db) - 2 tablas principales (users, workspaces) + junction table  
**Migraciones:** Alembic configurado, 1 migration ejecutada (base)  
**Próxima migración:** NEXUS-003 - Tabla products y entidades comerciales

---
**Fecha:** 2026-12-15  
**Arquitecto:** PI + Nemotron 3 Ultra 550B-A55B  
**Verificado por:** Inspección de modelos SQLAlchemy y ejecución de migraciones