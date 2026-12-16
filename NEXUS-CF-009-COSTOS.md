# NEXUS-CF-009-COSTOS

> Fase: auditoría y diseño. No se activa facturación, no se cambia de plan, no se consumen créditos.

## Objetivo

Verificar que cada servicio requerido quepa dentro del plan gratuito de Cloudflare. Si un requisito no cabe, detener esa parte y documentar alternativas.

## Servicios evaluados y límites del plan gratuito (referencia)

Los valores siguientes son los límites públicos del plan gratuito de Cloudflare **en el momento de esta auditoría**. Deben confirmarse en la página oficial de precios antes de desplegar, ya que pueden cambiar.

| Servicio | Límite gratuito aproximado | Uso estimado del proyecto | ¿Cabe en gratuito? |
|----------|---------------------------|---------------------------|-------------------|
| Cloudflare Pages | 500 builds/mes, ancho de banda ilimitado, sitios ilimitados | Frontend React estático | Sí (pendiente de confirmar) |
| Cloudflare Workers | 100,000 requests/día, 10 ms CPU por request | Backend FastAPI (Python Workers) | Sí, si el volumen es bajo |
| Cloudflare D1 | 5 bases de datos, 5 GB almacenamiento, 100,000 lecturas/día, 1,000 escrituras/día | Base de datos principal | Sí para piloto/baja carga |
| KV (si se usa) | 1,000,000 lecturas/día, 1,000 escrituras/día, 1 GB almacenamiento | Caché / estado temporal | Sí (solo si se justifica) |
| Workers AI | Límites de tokens por modelo (gratis con límites) | IA opcional | Sí, con límites |
| Cloudflare Secret Store | Gratis para secretos de Workers | SECRET_KEY, PEY_API_KEY, etc. | Sí |

## Decisiones de costos

1. **No se activa facturación** en ninguna circunstancia.
2. **No se cambia de plan** sin aprobación previa.
3. **KV no se crea automáticamente**. Solo se crea si se justifica un caso concreto (caché, estado temporal, datos efímeros) y cabe en los límites gratuitos.
4. **Si un servicio excede el plan gratuito**, se detiene esa parte y se documenta una alternativa (por ejemplo, reducir la frecuencia de escrituras a D1, usar caché del navegador, o postergar la funcionalidad).

## Riesgo de costos

- D1 tiene límites estrictos de lecturas/escrituras diarias en el plan gratuito. Si la aplicación crece, podría excederlos.
- Workers CPU time es limitado (10 ms por request en gratuito); operaciones pesadas en Python podrían fallar.

## Conclusión

El plan gratuito de Cloudflare es suficiente para un piloto o aplicación de bajo tráfico con los servicios identificados (Pages + Workers + D1 + KV opcional). Debe verificarse contra los precios oficiales antes de desplegar y no se activa facturación bajo ninguna circunstancia.
