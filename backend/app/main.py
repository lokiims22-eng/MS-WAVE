import asyncio, logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.openapi.models import OpenAPI
from fastapi.openapi.utils import get_openapi
from app.config import settings
from app.auth.router import router as auth_router
from app.api.search import router as search_router
from app.api.health import router as health_router
from app.api.userdata import router as userdata_router
from app.api.ai import router as ai_router
from app.auth.security import sessions

logging.basicConfig(level=logging.INFO,format='%(asctime)s | %(levelname)s | %(name)s | %(message)s')
log=logging.getLogger('ms_wave')

@asynccontextmanager
async def lifespan(app):
    async def cleaner():
        while True:
            try:
                await asyncio.sleep(300); sessions.cleanup()
            except asyncio.CancelledError: return
    task=asyncio.create_task(cleaner()); yield; task.cancel()

app=FastAPI(title='MS WAVE',version=settings.app_version,description='Legitimate multi-source metasearch and research assistant',lifespan=lifespan)
origins=settings.allowed_origins or ['*']
app.add_middleware(CORSMiddleware,allow_origins=origins,allow_credentials=bool(settings.allowed_origins),allow_methods=['GET','POST','DELETE','OPTIONS'],allow_headers=['Content-Type'])


def ms_wave_openapi() -> dict:
    """Generate and validate MS WAVE's OpenAPI document with FastAPI's OpenAPI model."""
    if app.openapi_schema:
        return app.openapi_schema
    schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )
    validated: OpenAPI = OpenAPI.model_validate(schema)
    app.openapi_schema = validated.model_dump(mode='json', exclude_none=True)
    return app.openapi_schema

app.openapi = ms_wave_openapi

@app.middleware('http')
async def security_headers(request:Request,call_next):
    try: response=await call_next(request)
    except Exception:
        log.exception('Unhandled request error'); return JSONResponse(500,{'error':'Internal server error'})
    response.headers.update({'X-Content-Type-Options':'nosniff','X-Frame-Options':'DENY','Referrer-Policy':'strict-origin-when-cross-origin','Permissions-Policy':'camera=(), microphone=(), geolocation=()','Content-Security-Policy':"default-src 'self'; img-src 'self' https: data:; style-src 'self' 'unsafe-inline'; script-src 'self'; connect-src 'self' https:; frame-ancestors 'none'; base-uri 'self'; form-action 'self'"})
    return response

@app.get('/')
async def root(): return {'application':'MS WAVE','created_by':'Mrinmoy Saikia','status':'running'}
app.include_router(auth_router); app.include_router(search_router); app.include_router(health_router); app.include_router(userdata_router); app.include_router(ai_router)
