import asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.pool import StaticPool
from app.core.database import Base, get_db
from app.main import create_app

engine = create_async_engine('sqlite+aiosqlite:///:memory:', poolclass=StaticPool, connect_args={'check_same_thread': False})

async def main():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    app = create_app()
    async def ob():
        conn2 = await engine.connect()
        trans = await conn2.begin()
        session = AsyncSession(bind=conn2)
        try: yield session
        finally: await session.close(); await trans.rollback(); await conn2.close()
    app.dependency_overrides[get_db] = ob
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url='http://testserver') as ac:
        await ac.post('/api/v1/auth/register', json={'email':'t@p.com','password':'x','full_name':'T','workspace_slug':'ws-t'})
        r = await ac.post('/api/v1/auth/login', data={'username':'t@p.com','password':'x'})
        token = r.json()['access_token']; h = {'Authorization': f'Bearer {token}'}
        r = await ac.post('/api/v1/market/networks', json={'name':'n','display_name':'N','network_type':'cps'}, headers=h)
        net_id = r.json()['id']
        r = await ac.post('/api/v1/market/products', json={'name':'P','network_id':str(net_id),'category':'C','price':100.0,'commission_rate':10.0}, headers=h)
        prod_id = r.json()['id']
        r = await ac.post('/api/v1/offers', json={'name':'O','offer_type':'direct','product_id':str(prod_id),'commission_rate':10.0}, headers=h)
        print('OFFER', r.status_code)
        offer_id = r.json()['id']
        r = await ac.post(f'/api/v1/offers/{offer_id}/click', headers=h)
        print('CLICK', r.status_code)
        r = await ac.post('/api/v1/offers/conversions', json={'offer_id':str(offer_id),'amount':100.0,'commission_amount':10.0,'reference_id':'ref-1','status':'pending'}, headers=h)
        print('CONV_CREATE', r.status_code, r.text[:300])
        if r.status_code == 201:
            conv_id = r.json()['id']
            r = await ac.post(f'/api/v1/offers/conversions/{conv_id}/verify', json={'verified': True, 'evidence': {}}, headers=h)
            print('CONV_VERIFY', r.status_code, r.text[:300])
            r = await ac.get('/api/v1/offers/conversions', headers=h)
            print('CONV_LIST', r.status_code, r.text[:300])

asyncio.run(main())
