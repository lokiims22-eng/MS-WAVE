from fastapi import APIRouter, HTTPException, Request, Response
from app.config import settings
from app.auth.security import authenticate, clear_session_cookie, current_user, limiter, sessions, set_session_cookie
from app.models.auth import LoginRequest

router = APIRouter(prefix='/api')

@router.post('/login')
async def login(payload: LoginRequest, response: Response, request: Request):
    key = f'{request.client.host if request.client else "unknown"}:{payload.username[:64]}'
    if not limiter.allowed(key):
        raise HTTPException(429, 'Too many login attempts. Please try again later.')
    if not authenticate(payload.username, payload.password):
        limiter.fail(key)
        raise HTTPException(401, 'Invalid User ID or Password.')
    limiter.reset(key)
    sid = sessions.create(settings.ms_wave_user)
    set_session_cookie(response, sid)
    return {'authenticated': True, 'user': settings.ms_wave_user}

@router.post('/logout')
async def logout(response: Response, request: Request):
    sessions.delete(request.cookies.get(settings.session_cookie_name))
    clear_session_cookie(response)
    return {'authenticated': False}

@router.get('/session')
async def session(request: Request):
    return {'authenticated': True, 'user': current_user(request)}
