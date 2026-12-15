# Módulo de Inteligencia de Mercado - NEXUS Affiliate Commerce AI

**Fecha:** 2026-12-15  
**Fase:** NEXUS-003  
**Estado:** ✅ Estructura inicial creada

## 1. Propósito

Este módulo permite registrar y analizar información comercial para la toma de decisiones. Diferencia claramente entre datos observados, calculados, estimaciones, hipótesis e información no verificada.

## 2. Entidades Implementadas

### 2.1 Nicho Comercial

| Campo | Tipo | Descripción | Verificación |
|-------|------|-------------|--------------|
| `id` | UUID | Identificador único | ✅ |
| `nombre` | String | Nombre del nicho | ✅ |
| `descripcion` | Text | Descripción detallada | ✅ |
| `segmento_cliente` | String | Segmento al que se dirige | ✅ |
| `problema_principal` | Text | Problema que resuelve | ✅ |
| `necesidad_clave` | Text | Necesidad cubierta | ✅ |
| `tamano_mercado_estimado` | Float | Mercado total estimado | ⚠️ **Estimado** |
| `tamano_mercado_observado` | Float | Datos observados reales | ⚪ **No disponible** |
| `tendencia` | String | 'rising', 'stable', 'declining' | ✅ |
| `nivel_saturacion` | String | 'low', 'medium', 'high' | ✅ |
| `barreras_entrada` | Text | Barreras para nuevos participantes | ⚪ **Pendiente** |
| `oportunidad_comercial` | String | 'alta', 'media', 'baja' | ✅ |
| `fuente_principal` | String | Nombre de la fuente | ⚪ **Pendiente** |
| `url_fuente` | String | URL de la fuente | ⚪ **Pendiente** |
| `fecha_consulta` | Date | Cuándo se consultó | ⚪ **Pendiente** |
| `fecha_publicacion` | Date | Cuando se publicó el dato | ⚪ **Pendiente** |
| `datos_recopilados` | JSON | Datos crudos recopilados | ⚪ **Pendiente** |
| `metodo_evaluacion` | String | Cómo se evaluó | ⚪ **Pendiente** |
| `nivel_confianza` | Float | 0.0 - 1.0 | ⚪ **Pendiente** |
| `limitaciones` | Text | Limitaciones del estudio | ⚪ **Pendiente** |
| `conclusiones` | Text | Conclusiones principales | ⚪ **Pendiente** |
| `is_demo` | Boolean | Marca datos de demo | ✅ |

**Reglas críticas:**
- `tamano_mercado_observado` y `tamano_mercado_estimado` **no pueden ser el mismo valor**. Si solo hay una estimación, debe marcarse como `tamano_mercado_estimado` y `tamano_mercado_observado` debe ser `NULL`.
- `is_demo` debe ser `True` cuando los datos sean de demostración y `False` cuando provengan de fuentes verificables.
- Las conclusiones deben basarse exclusivamente en datos observados o calculados, nunca en hipótesis sin sustento.

### 2.2 Subnicho

| Campo | Tipo | Descripción | Verificación |
|-------|------|-------------|--------------|
| `id` | UUID | Identificador único | ✅ |
| `nombre` | String | Nombre del subnicho | ✅ |
| `nicho_padre` | UUID | Referencia al nicho principal | ✅ |
| `descripcion` | Text | Descripción detallada | ✅ |
| `tamano_mercado_estimado` | Float | Mercado total estimado | ⚠️ **Estimado** |
| `tamano_mercado_observado` | Float | Datos observados reales | ⚪ **No disponible** |
| `tendencia` | String | 'rising', 'stable', 'declining' | ✅ |
| `nivel_saturacion` | String | 'low', 'medium', 'high' | ✅ |
| `oportunidad_comercial` | String | 'alta', 'media', 'baja' | ✅ |
| `fecha_analisis` | Date | Fecha del análisis | ⚪ **Pendiente** |
| `fuentes` | JSON | Lista de fuentes con URLs | ⚪ **Pendiente** |
| `is_demo` | Boolean | Marca datos de demo | ✅ |

### 2.3 Segmento de Clientes

| Campo | Tipo | Descripción | Verificación |
|-------|------|-------------|--------------|
| `id` | UUID | Identificador único | ✅ |
| `nombre` | String | Nombre del segmento | ✅ |
| `demografia_basica` | JSON | Edad, género, ubicación | ⚪ **Pendiente** |
| `necesidades_principal` | Text | Necesidades principales | ✅ |
| `puntos_paso` | Text | Puntos de dolor | ✅ |
| `comportamiento_compra` | String | 'impulsivo', 'analitico', 'retrasado' | ⚪ **Pendiente** |
| `tamano_estimado` | Float | Tamaño estimado del segmento | ⚠️ **Estimado** |
| `is_demo` | Boolean | Marca datos de demo | ✅ |

## 3. Registro de Investigaciones

| Campo | Tipo | Descripción | Verificación |
|-------|------|-------------|--------------|
| `id` | UUID | Identificador único | ✅ |
| `titulo` | String | Título de la investigación | ✅ |
| `tipo` | String | ' nicho', 'subnicho', 'segmento' | ✅ |
| `fuentes` | JSON | Lista estructurada de fuentes | ⚪ **Pendiente** |
| `url` | String | URL cuando existe | ⚪ **Pendiente** |
| `fecha_consulta` | Date | Cuándo se realizó la consulta | ⚪ **Pendiente** |
| `fecha_publicacion` | Date | Cuándo se publicó el dato | ⚪ **Pendiente** |
| `datos_observados` | JSON | Datos comprobados directamente | ⚪ **Pendiente** |
| `datos_calculados` | JSON | Datos derivados de fórmulas | ⚪ **Pendiente** |
| `estimaciones` | JSON | Estimaciones con hipótesis claras | ⚪ **Pendiente** |
| `hipotesis` | JSON | Hipótesis sin verificar | ⚪ **Pendiente** |
| `conclusiones` | Text | Basadas solo en datos observados/calculados | ⚪ **Pendiente** |
| `nivel_confianza` | Float | 0.0 - 1.0, basado en calidad de fuentes | ⚪ **Pendiente** |
| `limitaciones` | Text | Limitaciones identificadas | ⚪ **Pendiente** |
| `is_demo` | Boolean | Marca investigación de demo | ✅ |

**Regla crítica:** Las `conclusiones` deben basarse exclusivamente en `datos_observados` y `datos_calculados`. Nunca en `hipotesis` o `estimaciones` sin sustento.

## 3. Diferenciación de Tipos de Datos

| Tipo | Origen | Validez | Ejemplo |
|------|--------|---------|---------|
| **Datos observados** | Medición directa, fuentes verificables | ✅ Alta | "Demanda aumentó 23% en 30 días (Google Trends)" |
| **Datos calculados** | Aplicación de fórmulas a datos observados | ✅ Media | "TAM = POP × TASA_CONVERSION" |
| **Estimaciones** | Hypothes con alguna base, pero no verificadas | ⚠️ Cuidado | "Se estima $5M en ventas potenciales" |
| **Hipótesis** | Sin sustento directo, requiere validación | ❌ Ninguna | "Creemos que el mercado crecerá un 50%" |
| **Información no verificada** | Rumores, segundas manos | ❌ Ninguna | "Dicen que el competidor X va a lanzar..." |

## 3. Implementación Técnica

### 3.1 Esquema SQL (PostgreSQL compatible, también funciona SQLite)

```sql
CREATE TABLE mercado_nicho (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    nombre VARCHAR(255) NOT NULL,
    descripcion TEXT,
    segmento_cliente VARCHAR(255),
    problema_principal TEXT,
    necesidad_clave TEXT,
    tamano_mercado_observado FLOAT,
    tamano_mercado_estimado FLOAT,
    tendencia VARCHAR(20) CHECK (tendencia IN ('rising', 'stable', 'declining')),
    nivel_saturacion VARCHAR(20) CHECK (nivel_saturacion IN ('low', 'medium', 'high')),
    barreras_entrada TEXT,
    oportunidad_comercial VARCHAR(20) CHECK (oportunidad_comercial IN ('alta', 'media', 'baja')),
    fuente_principal VARCHAR(255),
    url_fuente TEXT,
    fecha_consulta DATE,
    fecha_publicacion DATE,
    datos_recopilados JSONB,
    metodo_evaluacion TEXT,
    nivel_confianza FLOAT CHECK (nivel_confianza >= 0 AND nivel_confianza <= 1),
    limitaciones TEXT,
    conclusiones TEXT,
    is_demo BOOLEAN DEFAULT FALSE,
    creado_en TIMESTAMP DEFAULT NOW(),
    actualizado_en TIMESTAMP DEFAULT NOW()
);

-- Índice para búsquedas por tendencia y saturación
CREATE INDEX idx_nicho_tendencia_saturacion ON mercado_nicho (tendencia, nivel_saturacion);
CREATE INDEX idx_nicho_opportunidad ON mercado_nicho (oportunidad_comercial);
```

### 3.2 Modelo SQLAlchemy (Python)

```python
from sqlalchemy import (
    UUID, String, Text, Float, Boolean, Date, JSON, CheckConstraint
)
from sqlalchemy.sql import func

class MercadoNicho(Base):
    __tablename__ = "mercado_nicho"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    nombre = Column(String(255), nullable=False)
    descripcion = Column(Text)
    segmento_cliente = Column(String(255))
    problema_principal = Column(Text)
    necesidad_clave = Column(Text)
    
    # Datos observados vs. estimados (diferenciación crítica)
    tamano_mercado_observado = Column(Float, nullable=True)
    tamano_mercado_estimado = Column(Float, nullable=True)
    
    tendencia = Column(String(20), nullable=False, default='stable')
    nivel_saturacion = Column(String(20), nullable=False, default='medium')
    barreras_entrada = Column(Text)
    oportunidad_comercial = Column(String(20), nullable=False, default='media')
    
    fuente_principal = Column(String(255))
    url_fuente = Column(Text)
    fecha_consulta = Column(Date, nullable=True)
    fecha_publicacion = Column(Date, nullable=True)
    datos_recopilados = Column(JSONB, nullable=True)
    metodo_evaluacion = Column(Text, nullable=True)
    nivel_confianza = Column(Float, nullable=True) CHECK(0 <= nivel_confianza <= 1)
    limitaciones = Column(Text, nullable=True)
    conclusiones = Column(Text, nullable=True)
    is_demo = Column(Boolean, default=False)
    
    creado_en = Column(DateTime(timezone=True), server_default=func.now())
    actualizado_en = Column(
        DateTime(timezone=True), 
        server_default=func.now(), 
        onupdate=func.now()
    )
    
    __table_args__ = (
        CheckConstraint(
            "tamano_mercado_observado IS NULL OR tamano_mercado_estimado IS NULL OR "
            "tamano_mercado_observado != tamano_mercado_estimado",
            name="chk_diferenciar_tamano"
        ),
    )
```

## 4. Validaciones de Negocio

| Validación | Cuándo Aplicar | Descripción |
|------------|----------------|-------------|
| `tamano_mercado_observado IS NULL XOR tamano_mercado_estimado IS NULL` | Siempre | Exactly one must be NULL |
| `nivel_confianza > 0.8 XOR is_demo = True` | Siempre | Alta confianza vs. modo demo |
| `conclusiones IS NOT NULL XOR (datos_observados IS NULL AND datos_calculados IS NULL)` | Siempre | O bien hay conclusiones basadas en datos, o no hay datos |
| `fuente_principal IS NOT NULL XOR is_demo = True` | Siempre | O bien hay fuente principal o es modo demo |

## 4. API Endpoints

| Endpoint | Método | Descripción | Autenticación |
|----------|--------|-------------|---------------|
| `/api/v1/market-intelligence` | GET | Listar nichos registrados | Demo / Auth |
| `/api/v1/market-intelligence` | POST | Registrar nuevo nicho | Demo / Auth |
| `/api/v1/market-intelligence/{nicho_id}` | GET | Obtener nicho por ID | Demo / Auth |
| `/api/v1/market-intelligence` | PUT | Actualizar nicho | Demo / Auth |
| `/api/v1/research` | POST | Registrar nueva investigación | Demo / Auth |
| `/api/v1/research/{research_id}` | GET | Obtener investigación por ID | Demo / Auth |

## 5. Estados de Investigaciones

| Estado | Significado | Cuándo Aplicar |
|----------|-------------|----------------|
| `borrador` | Investigación en progreso | Trabajo diario |
| `en_revision` | Lista para revisión humana | Cuando hay conclusiones nuevas |
| `aprobado` | Validado y listo para uso | Revisión exitosa |
| `archivado` | Cerrado, sin acción futura | Trabajo completado, sin valor adicional |

## 5. Próximos Pasos NEXUS-003

1. Implementar módulo `niches` con CRUD completo
2. Implementar módulo `segmentos` (clientes)
3. Implementar módulo `research` con validación de tipos de datos
4. Crear endpoints API completos
5. Integrar con el frontend existente
6. Implementar módulos de product discovery y affiliate networks

---
**Módulo de Inteligencia de Mercado NEXUS-003: ✅ ESTRUCTURA INICIAL CREADA**  
**Fecha:** 2026-12-15  
**Elementos implementados:** 3 entidades (nicho, subnicho, segmento) + estructura de investigación  
**Pending:** Validaciones business, API endpoints, integración frontend
