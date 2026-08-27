from collections import defaultdict
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from app.auth.security import current_user

router=APIRouter(prefix='/api')
history=defaultdict(list); bookmarks=defaultdict(list)

class Bookmark(BaseModel):
    title:str; url:str; source:str=''; description:str=''

@router.get('/history')
async def get_history(user=Depends(current_user)): return {'items':history[user][-100:][::-1]}

@router.delete('/history')
async def clear_history(user=Depends(current_user)): history[user].clear(); return {'ok':True}

@router.get('/bookmarks')
async def get_bookmarks(user=Depends(current_user)): return {'items':bookmarks[user]}

@router.post('/bookmarks')
async def add_bookmark(item:Bookmark,user=Depends(current_user)):
    if not any(x['url']==item.url for x in bookmarks[user]): bookmarks[user].append(item.model_dump())
    return {'ok':True}

@router.delete('/bookmarks')
async def remove_bookmark(url:str,user=Depends(current_user)):
    bookmarks[user]=[x for x in bookmarks[user] if x['url']!=url]; return {'ok':True}
