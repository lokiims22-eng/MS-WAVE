from fastapi import APIRouter
from app.config import settings
from app.auth.security import sessions
router=APIRouter(prefix='/api')
@router.get('/health')
async def health():
    return {'status':'ok','service':settings.app_name,'version':settings.app_version,'active_sessions':sessions.count()}
