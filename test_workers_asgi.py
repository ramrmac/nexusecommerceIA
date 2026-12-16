from workers import asgi
import workers
assert hasattr(asgi, 'entrypoint'), 'asgi.entrypoint no existe'
assert workers.__version__ >= '1.17.0', f'Version {workers.__version__} < 1.17.0'
assert workers.__version__ <= '1.17.10', f'Version {workers.__version__} > 1.17.10'
print(f'workers-py version: {workers.__version__}')