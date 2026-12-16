import sys
sys.path.insert(0, 'backend')
from backend.app.main import create_app
from workers_entry import Default

app = create_app()
routes = [r.path for r in app.routes]
assert '/health' in routes, 'Falta /health'
assert '/health/db' in routes, 'Falta /health/db'
api_routes = sum(1 for r in routes if r.startswith('/api/v1'))
assert api_routes > 0, 'No hay rutas /api/v1'
print(f'FastAPI: {app.title}')
print(f'Rutas totales: {len(routes)}')
print(f'Rutas /api/v1: {api_routes}')
print(f'ASGI Default type: {type(Default)}')