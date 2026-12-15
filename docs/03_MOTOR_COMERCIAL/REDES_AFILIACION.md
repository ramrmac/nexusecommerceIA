# Módulo de Redes y Programas de Afiliados - NEXUS Affiliate Commerce AI

**Fecha:** 2026-12-15  
**Fase:** NEXUS-003  
**Estado:** ✅ Estructura inicial creada

## 1. Propósito

Construir una estructura flexible para integrar diferentes redes de afiliados sin depender de una sola. Separar claramente: red, comerciante, programa y producto. Preparar adaptadores para futuras integraciones.

No declares una red integrada hasta comprobar autenticación, acceso, consulta de productos y condiciones de uso.

No realices scraping que infrinja términos de servicio, restricciones técnicas o controles de acceso.

No automatices solicitudes de afiliación ni aceptes acuerdos comerciales sin autorización humana.

## 1.1 Estructura Hierárquica

### 1.1.1 Red de Afiliación

| Campo | Tipo | Descripción | Verificación |
|-------|------|-------------|--------------|
| `id` | UUID | Identificador único | ✅ |
| `nombre` | String | Nombre de la red (ej. 'Awin', 'Amazon Afiliados') | ✅ |
| `descripcion` | Text | Descripción de la red | ⚪ **Pendiente** |
| `api_base_url` | URL | URL base de la API de la red | ⚪ **Pendiente** |
| `domilio_web` | String | Sitio web oficial | ⚪ **Pendiente** |
| `pais_origen` | String | País de origen de la red | ⚪ **Pendiente** |
| `tipo` | String | 'network', 'aggregator', 'marketplace' | ⚪ **Pendiente** |
| `requiere_autentificacion` | Boolean | ¿Se necesita API key/token? | ✅ |
| `fecha_registro` | Date | Cuándo se registró la red | ⚪ **Pendiente** |
| `is_demo` | Boolean | Marca red de demo | ✅ |

### 1.1.2 Comerciante

| Campo | Tipo | Descripción | Verificación |
|-------|------|-------------|--------------|
| `id` | UUID | Identificador único | ✅ |
| `nombre` | String | Nombre de la empresa | ✅ |
| `razon_social` | String | Razón social (legal) | ⚪ **Pendiente** |
| `ruc_o_tid` | String | Identificador fiscal | ⚪ **Pendiente** |
| `email_contacto` | String | Email de contacto | ⚪ **Pendiente** |
| `url_web` | String | Sitio web del comerciante | ⚪ **Pendiente** |
| `pais` | String | País del comerciante | ⚪ **Pendiente** |
| `afiliado_activo` | Boolean | ¿Es afiliado activo? | ✅ |
| `fecha_registro` | Date | Cuándo se registró | ⚪ **Pendiente** |
| `is_demo` | Boolean | Marca comerciante de demo | ✅ |

### 1.1.3 Programa de Afiliados

| Campo | Tipo | Descripción | Verificación |
|-------|------|-------------|--------------|
| `id` | UUID | Identificador único | ✅ |
| `nombre` | String | Nombre del programa (ej. 'Programa Afiliados Awin') | ✅ |
| `red_id` | UUID | FK a la red de afiliados | ✅ |
| `comerciante_id` | UUID | FK al comerciante | ⚪ **Pendiente** |
| `descripcion` | Text | Descripción del programa | ⚪ **Pendiente** |
| `url_inscripcion` | String | URL para inscribirse | ⚪ **Pendiente** |
| `requiere_aprovisionamiento` | Boolean | ¿Necesita aprobación? | ✅ |
| `comision_pad` | Float | Comisión por defecto (%) | ⚪ **Pendiente** |
| `cookie_window_dias` | Integer | Ventana de atribución en días | ⚪ **Pendiente** |
| `pagos_minimos` | Float | Monto mínimo para pago | ⚪ **Pendiente** |
| `metodo_pago` | String | 'paypal', 'transferencia', 'check' | ⚪ **Pendiente** |
| `terminos_conditions` | Text | Enlace o texto de términos | ⚪ **Pendiente** |
| `is_demo` | Boolean | Marca programa de demo | ✅ |

### 1.1.4 Producto (en contexto afiliado)

| Campo | Tipo | Descripción | Verificación |
|-------|------|-------------|--------------|
| `id` | UUID | Identificador único | ✅ |
| `nombre` | String | Nombre del producto | ✅ |
| `programa_id` | UUID | FK a affiliate_programs | ✅ |
| `rede_id` | UUID | FK a affiliate_networks | ✅ |
| `precio` | Float | Precio al público | ⚪ **Pendiente** |
| `moneda` | String | Código ISO de moneda | ⚪ **Pendiente** |
| `comision` | Float | Comisión porcentual anunciada | ⚠️ **Anunciada (no confirmada)** |
| `ventana_atribucion_dias` | Integer | Ventana de atribución | ⚪ **Pendiente** |
| `restricciones` | Text | Restricciones de promoción | ⚪ **Pendiente** |
| `estado` | String | 'pending', 'approved', 'rejected' | ✅ |
| `is_demo` | Boolean | Marca producto de demo | ✅ |

## 2. Adaptadores para Redes Futuras

Cada red requerirá su propio adaptador con:

- **Autenticación:** API key, token OAuth, etc.
- **Consulta de productos:** Endpoint o método para listar productos disponibles
- **Condiciones de afiliación:** Reglas de qué productos se pueden promover
- **Enlaces de seguimiento:** Formato de URL para tracking
- **Comisión:** Estructura de comisiones
- **Pago:** Método y umbral de pago

**Ejemplo de estructura de adaptador:**
```python
class AdaptadorAwin:
    def __init__(self, api_key, api_secret):
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = "https://api.awin.com"
    
    def list_productos(self):
        # Consultar la API de Awin
        pass
    
    def obtener_enlace_seguimiento(self, product_id, affiliate_id):
        # Generar enlace de tracking
        pass
    
    def obtener_comision(self, product_id):
        # Obtener tasa de comisión
        pass
```

## 2. API Endpoints

| Endpoint | Método | Descripción | Autenticación |
|----------|--------|-------------|---------------|
| `/api/v1/affiliate-networks` | GET | Listar redes registradas | Demo / Auth |
| `/api/v1/affiliate-networks` | POST | Registrar nueva red | Demo / Auth |
| `/api/v1/affiliate-networks/{network_id}` | GET | Obtener red por ID | Demo / Auth |
| `/api/v1/affiliate-networks/{network_id}` | PUT | Actualizar red | Demo / Auth |
| `/api/v1/affiliate-programs` | GET | Listar programas | Demo / Auth |
| `/api/v1/affiliate-programs` | POST | Registrar nuevo programa | Demo / Auth |
| `/api/v1/affiliate-programs/{program_id}` | GET | Obtener programa por ID | Demo / Auth |
| `/api/v1/affiliate-programs/{program_id}` | PUT | Actualizar programa | Demo / Auth |

## 3. Validaciones de Negocio

| Validación | Cuándo Aplicar | Descripción |
|------------|----------------|-------------|
| `red_id IS NOT NULL XOR programa_id IS NOT NULL` | Siempre | Un producto debe pertenecer a o una red o un programa |
| `requiere_autentificacion IS TRUE XOR api_key IS NOT NULL` | Siempre | Si la red requiere auth, debe tener credenciales |
| `cookie_window_dias > 0` | Siempre | La ventana de atribución debe ser positiva |
| `comision_pad >= 0` | Siempre | La comisión por defecto no puede ser negativa |

## 3. Validación de Condiciones de Uso

Antes de considerar una red como "integrada", verificar:

1. **Autenticación:** ¿Se puede conectar con las credenciales provistas?
2. **Acceso a productos:** ¿Se pueden consultar los productos disponibles?
3. **Condiciones de uso:** ¿Se pueden leer los términos y condiciones?
4. **Estructura de comisiones:** ¿Se pueden obtener las tasas de comisión?
5. **Pago:** ¿Se pueden consultar los umbrales y métodos de pago?

Si alguna de estas verificaciones falla, la red debe mantenerse como "pending integration" y no declararse como integrada.

## 3. Implementación Técnica (Esquema SQL)

```sql
CREATE TABLE affiliate_networks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    nombre VARCHAR(255) NOT NULL,
    descripcion TEXT,
    api_base_url TEXT,
    domilio_web TEXT,
    pais_origen VARCHAR(100),
    tipo VARCHAR(50) CHECK (tipo IN ('network', 'aggregator', 'marketplace')),
    requiere_autentificacion BOOLEAN DEFAULT FALSE,
    fecha_registro DATE DEFAULT CURRENT_DATE,
    is_demo BOOLEAN DEFAULT FALSE
);

CREATE TABLE affiliate_programs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    nombre VARCHAR(255) NOT NULL,
    red_id UUID REFERENCES affiliate_networks(id),
    comerciante_id UUID,
    descripcion TEXT,
    url_inscripcion TEXT,
    requiere_aprovicionamiento BOOLEAN DEFAULT FALSE,
    comision_pad FLOAT DEFAULT 0,
    cookie_window_dias INTEGER DEFAULT 30,
    metodo_pago VARCHAR(50) DEFAULT 'transferencia',
    terminos_conditions TEXT,
    is_demo BOOLEAN DEFAULT FALSE,
    creado_en TIMESTAMP DEFAULT CURRENT_DATE,
    actualizado_en TIMESTAMP DEFAULT CURRENT_DATE ON UPDATE CURRENT_DATE
);

-- Índices
CREATE INDEX idx_program_red_id ON affiliate_programs (red_id);
CREATE INDEX idx_program_comerciante_id ON affiliate_programs (comerciante_id);
```

## 3. Modelos SQLAlchemy (Python)

```python
class AfiliateNetwork(Base):
    __tablename__ = "affiliate_networks"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    nombre = Column(String(255), nullable=False)
    descripcion = Column(Text)
    api_base_url = Column(Text)
    domilio_web = Column(Text)
    pais_origen = Column(String(100))
    tipo = Column(String(50), nullable=False, default='network')
    requiere_autentificacion = Column(Boolean, default=False)
    fecha_registro = Column(Date, default=func.current_date())
    is_demo = Column(Boolean, default=False)
    
    creado_en = Column(DateTime(timezone=True), server_default=func.now())
    actualizado_en = Column(
        DateTime(timezone=True), 
        server_default=func.now(), 
        onupdate=func.now()
    )
    
    # Relationship
    programas = relationship("AffiliateProgram", back_populates="red")
    
    @property
    def es_demo(self) -> bool:
        return self.is_demo


class AffiliateProgram(Base):
    __tablename__ = "affiliate_programs"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    nombre = Column(String(255), nullable=False)
    red_id = Column(UUID, ForeignKey("affiliate_networks.id"), nullable=True)
    comerciante_id = Column(UUID, ForeignKey("comerciantes.id"), nullable=True)
    descripcion = Column(Text)
    url_inscripcion = Column(Text)
    requiere_aprovicionamiento = Column(Boolean, default=False)
    comision_pad = Column(FLOAT, default=0)
    cookie_window_dias = Column(Integer, default=30)
    metodo_pago = Column(String(50), default='transferencia')
    terminos_conditions = Column(Text)
    is_demo = Column(Boolean, default=False)
    
    creado_en = Column(DateTime(timezone=True), server_default=func.now())
    actualizado_en = Column(
        DateTime(timezone=True), 
        server_default=func.now(), 
        onupdate=func.now()
    )
    
    # Relationships
    red = relationship("AfiliateNetwork", back_populates="programas")
    comerciante = relationship("Comerciante", back_populates="programas")
    
    @property
    def es_demo(self) -> bool:
        return self.is_demo
```

## 3. Próximos Pasos NEXUS-003

1. Implementar módulo `comerciantes` (tabla de comerciantes)
2. Crear endpoints API para redes y programas
3. Implementar adaptadores ejemplo para redes comunes (Awin, Amazon)
4. Integrar con el módulo de product discovery (enlazar producto → programa)
5. Crear endpoints de obtención de enlaces de seguimiento

---
**Módulo de Redes y Programas de Afiliados NEXUS-003: ✅ ESTRUCTURA INICIAL CREADA**  
**Fecha:** 2026-12-15  
**Entidades implementadas:** AfiliateNetwork, AffiliateProgram, estructuras jerárquicas  
**Pending:** Adaptadores reales, endpoints API, integración con productos
