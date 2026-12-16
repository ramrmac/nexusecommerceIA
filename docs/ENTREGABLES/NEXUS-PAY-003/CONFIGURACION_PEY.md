# Configuración Pey (NEXUS-PAY-003)

## Variables de Entorno Obligatorias

Estas variables deben configurarse en el backend (.env o variables de entorno del servidor):

```
PEY_API_KEY= Tu_API_Key_de_Pey
PEY_WEBHOOK_SECRET= Tu_secreto_para_firmas_Standard_Webhooks
PEY_BASE_URL=https://api.pey.mx
PEY_SANDBOX=true  # o false para producción
```

## Variables de Entorno para URLs de Retorno (Públicas, no secretas)

```
PEY_SUCCESS_URL=https://tusitio.com/return/success
PEY_BACK_URL=https://tusitio.com/return/back
```

## No configurar nunca

- `VITE_PEY_API_KEY` o cualquier secreto prefijo `VITE_`
- `PEY_API_SECRET` (no requerido por la documentación oficial)
- `PEY_MERCHANT_ID` (no requerido por la documentación oficial)

## Configuración Mínima para Desarrollo

```bash
# En archivo .env del backend
PEY_API_KEY=test_key_for_development
PEY_WEBHOOK_SECRET=test_webhook_secret
PEY_BASE_URL=https://api.sandbox.pey.mx
PEY_SANDBOX=true
PEY_SUCCESS_URL=http://localhost:8000/payments/success
PEY_BACK_URL=http://localhost:8000/payments/back
```

## Notas Importantes

1. **El webhook secret es crítico**: Sin `PEY_WEBHOOK_SECRET`, la verificación de firmas webhook fallará y los eventos no serán procesados.

2. **Modo sandbox**: En desarrollo usar `PEY_SANDBOX=true` y `PEY_BASE_URL=https://api.sandbox.pey.mx`. En producción, cambiar a `false` y la URL oficial.

3. **Credenciales de prueba**: Para desarrollo y pruebas simuladas, se pueden usar claves de prueba, pero para integración real deben obtenerse en el portal de desarrolladores de Pey.

4. **Rotación de secretos**: El `PEY_WEBHOOK_SECRET` debe rotarse siguiendo las mejores prácticas de seguridad y nunca debe almacenarse en código fuente o frontend.