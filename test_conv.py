import asyncio
import sys
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.pool import StaticPool
from app.main import create_app
from app.core.database import get_db
from app.models.base import Base

async def test():
    TEST_DATABASE_URL = 'sqlite+aiosqlite:///:memory:'
    test_engine = create_async_engine(
        TEST_DATABASE_URL,
        echo=False,
        future=True,
        poolclass=StaticPool,
        connect_args={'check_same_thread': False},
    )
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    connection = await test_engine.connect()
    transaction = await connection.begin()
    session = AsyncSession(bind=connection, expire_on_commit=False)
    
    app = create_app()
    async def override_get_db():
        try:
            yield session
        finally:
            pass
    app.dependency_overrides[get_db] = override_get_db
    
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url='http://testserver') as ac:
        # Register
        r = await ac.post('/api/v1/auth/register', json={
            'email': 'test@test.com', 'password': 'clave123', 'full_name': 'Test', 'workspace_slug': 'ws-test'
        })
        print('Register:', r.status_code, r.json(), file=sys.stderr)
        
        # Login
        r = await ac.post('/api/v1/auth/login', data={'username': 'test@test.com', 'password': 'clave123'})
        print('Login:', r.status_code, r.json(), file=sys.stderr)
        token = r.json()['access_token']
        
        # Create network
        r = await ac.post('/api/v1/market/networks', json={
            'name': 'net', 'display_name': 'Net', 'network_type': 'cps'
        }, headers={'Authorization': f'Bearer {token}'})
        print('Network:', r.status_code, r.json(), file=sys.stderr)
        network_id = r.json()['id']
        
        # Create product
        r = await ac.post('/api/v1/market/products', json={
            'name': 'Producto X', 'network_id': network_id, 'category': 'Tecnología', 'price': 200.0, 'commission_rate': 10.0
        }, headers={'Authorization': f'Bearer {token}'})
        print('Product:', r.status_code, r.json(), file=sys.stderr)
        product_id = r.json()['id']
        
        # Create offer
        r = await ac.post('/api/v1/offers', json={
            'name': 'Oferta X', 'offer_type': 'direct', 'product_id': product_id, 'commission_rate': 10.0
        }, headers={'Authorization': f'Bearer {token}'})
        print('Offer:', r.status_code, r.json(), file=sys.stderr)
        offer_id = r.json()['id']
        
        # Create conversion
        r = await ac.post('/api/v1/offers/conversions', json={
            'offer_id': offer_id,
            'amount': 200.0,
            'commission_amount': 20.0,
            'reference_id': 'ref-001',
            'verification_source': 'red_afiliada',
            'status': 'pending',
        }, headers={'Authorization': f'Bearer {token}'})
        print('Conversion:', r.status_code, r.json(), file=sys.stderr)
        
        if r.status_code != 201:
            print('ERROR:', r.text, file=sys.stderr)
            return False
        
        conversion_id = r.json()['id']
        assert r.json()['status'] == 'pending'
        assert r.json()['commission_verified'] is False
        
        # Verify conversion
        r = await ac.post(
            f'/api/v1/offers/conversions/{conversion_id}/verify',
            headers={'Authorization': f'Bearer {token}'}
        )
        print('Verify:', r.status_code, r.json(), file=sys.stderr)
        assert r.status_code == 200
        assert r.json()['status'] == 'verified'
        assert r.json()['commission_verified'] is True
        
        # List conversions
        r = await ac.get('/api/v1/offers/conversions', headers={'Authorization': f'Bearer {token}'})
        print('List:', r.status_code, r.json(), file=sys.stderr)
        assert r.status_code == 200
        assert len(r.json()) == 1
        
        print('ALL TESTS PASSED', file=sys.stderr)
        return True

result = asyncio.run(test())
sys.exit(0 if result else 1)
