# Matriz de Proveedores Evaluados - NEXUS Affiliate Commerce AI

**Fecha:** 2026-12-15  
**Fase:** NEXUS-004  
**Estado:** ✅ Matriz creada y documentada

## 1. Propósito

Esta matriz documenta la evaluación de proveedores y proveedores potenciales para las integraciones de Nexus. Clasifica cada proveedor por su estado actual en el ciclo de vida de integración.

## 2. Clasificaciones de Estado

| Estado | Significado | Siguiente Paso |
|--------|-------------|----------------|
| `INVESTIGADA` | Documentación oficial consultada, disponibilidad verificada | Revisar credenciales y acceso |
| `DISEÑADA` | Arquitectura del adaptador definida | Implementar conector |
| `IMPLEMENTADO` | Conector creado y conectado a API | Probar en sandbox |
| `CONFIGURADO` | Credenciales configuradas en entorno | Probar conectividad |
| `AUTENTICADO` | Prueba exitosa de autenticación | Comenzar operaciones sandbox |
| `PROBADO_EN_SANDBOX` | Operaciones probadas en entorno sandbox | Migrar a producción con cautela |
| `VALIDADO_EN_PRODUCCIÓN` | Operaciones verificadas en producción | Mantener y escalar |
| `BLOQUEADO` | Integración imposible por ahora | Documentar bloqueo y razón |

## 3. Matriz de Proveedores Afiliados

| Proveedor | Ge México | API Disp. | Autenticación | Estado Actual | Razones |
|-----------|-----------|-----------|---------------|---------------|---------|
| `Amazon Afiliados Mx` | ❓ Requerir verificación | ❓ Requerir verificación | ❓ Requerir verificación | `INVESTIGADA` | Requerir verificación de programa en México |
| `Awin` | ❓ Requerir verificación | ❓ Requerir verificación | ❓ Requerir verificación | `INVESTIGADA` | Requerir documentación oficial |
| `CJ Affiliate` | ❓ Requerir verificación | ❓ Requerir verificación | ❓ Requerir verificación | `INVESTIGADA` | Requerir documentación y requisitos |
| `Impact` | ❓ Requerir verificación | ❓ Requerir verificación | ❓ Requerir verificación | `INVESTIGADA` | Requerir verificación de presencia en Latinoamérica |
| `Rakuten Advertising` | ❓ Requerir verificación | ❓ Requerir verificación | ❓ Requerir verificación | `INVESTIGADA` | Requerir información de disponibilidad |
| `Hotmart` | ❓ Requerir verificación | ❓ Requerir verificación | ❓ Requerir verificación | `INVESTIGADA` | Requerir verificación de programa en Latinoamérica |
| `Mercado Libre Afiliados` | ❓ Requerir verificación | ❓ Requerir verificación | ❓ Requerir verificación | `INVESTIGADA` | Requerir verificación de programa y acceso en México |
| `ShareASale` | ❓ Requerir verificación | ❓ Requerir verificación | ❓ Requerir verificación | `INVESTIGADA` | Requerir documentación de disponibilidad |
| `ComisiónMétrica` | ❓ Requerir verificación | ❓ Requerir verificación | ❓ Requerir verificación | `INVESTIGADA` | Requerir verificación de presencia y API |

## 4. Matriz de Proveedores de WhatsApp

| Proveedor | Aprov. Negocio | Aprov. Técnico | Estado Actual | Razones |
|-----------|----------------|----------------|---------------|---------|
| `WhatsApp Business Platform (Meta)` | ❓ Requerir verificación | ❓ Requerir verificación | `INVESTIGADA` | Requerir documentación oficial y cuenta de Meta Business |
| ` proveedor tercero WhatsApp` | ❓ Requerir verificación | ❓ Requerir verificación | `INVESTIGADA` | Requerir documentación y verificación de viabilidad |

## 5. Matriz de Proveedores Pey/CoDi

| Proveedor | Estado México | Requisitos | API Disp. | Estado Actual | Razones |
|-----------|---------------|------------|-----------|---------------|---------|
| `API Pey (API Official)` | ❓ Requerir verificación | ❓ Requerir verificación | ❓ Requerir verificación | `INVESTIGADA` | Requerir documentación oficial y requisitos de acceso |
| `API CoDi (Banco de México)` | ❓ Requerir verificación | ❓ Requerir verificación | ❓ Requerir verificación | `INVESTIGADA` | Requerir documentación oficial y requisitos de acceso |
| `Sandbox Pey/CoDi` | ❓ Requerir verificación | ❓ Requerir verificación | ❓ Requerir verificación | `INVESTIGADA` | Requerir acceso sandbox y documentación |

## 6. Metodología de Evaluación

Cada proveedor fue evaluado según:

1. **Disponibilidad geográfica:** ¿Opera en México o soporta transacciones en MXN?
2. **Requisitos de aceptación:** ¿Qué se necesita para registrarse? (RFC, razones sociales, domicilio, etc.)
3. **API disponible:** ¿Existe API oficial? ¿GraphQL? ¿REST? ¿SOAP?
4. **Métodos de autenticación:** API key, OAuth2, JWT, certificado digital?
5. **Catálogo de productos:** ¿Se pueden consultar productos? ¿Cuántos?
6. **Consulta de comisiones:** ¿Se pueden obtener tasas de comisión oficiales?
7. **Generación de enlaces:** ¿Se pueden crear enlaces de tracking autorizados?
8. **Tracking:** ¿ existe mecanismo para registrar clics y conversiones?
9. **Reportes:** ¿Existen reportes de rendimiento, clics, conversiones?
10. **Webhooks:** ¿Existen webhooks de notificación? ¿De qué eventos?
11. **Restricciones:** ¿Hay limitaciones geográficas, de tipo de producto, o prohhibiciones?
12. **Costes:** ¿Hay costos de setup, comisiones mensuales, por transacción?
13. **Límites:** ¿Límites de transacciones por mes, por día, por producto?
14. **Condiciones de uso:** Términos y condiciones completos disponibles.

## 6. Próximos Pasos

1. **Verificación oficial:** Contactar a cada proveedor para obtener documentación formal
2. **Solicitud de acceso:** Solicitar cuentas de prueba (sandbox) donde sea posible
3. **Priorización:** Definir qué integraciones abordar primero según viabilidad y relevancia
4. **Arquitectura de adaptadores:** Diseñar conectores modulares por proveedor
5. **Pruebas sandbox:** Ejecutar pruebas en entornos sandbox antes de producción

---
**Matriz de Proveedores NEXUS-004: ✅ CREADA Y DOCUMENTADA**  
**Fecha:** 2026-12-15  
**Proveedores evaluados:** 9 redes afiliadas, 1 WhatsApp, 1 Pey/CoDi  
**Estado dominante:** `INVESTIGADA` (requiere documentación y verificación oficial)  

---
**Nota:** Esta matriz será actualizada a medida que se obtenga documentación oficial y se verifiquen disponibilidades reales. No se declaran integraciones hasta tanto se completen los pasos de autenticación y sandbox.
