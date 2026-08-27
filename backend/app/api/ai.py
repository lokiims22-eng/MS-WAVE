import httpx
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from app.auth.security import current_user
from app.config import settings

router=APIRouter(prefix='/api')
class AIRequest(BaseModel):
    prompt:str=Field(min_length=1,max_length=12000)
    sources:list[dict]=Field(default_factory=list,max_length=30)

@router.post('/ai')
async def ai(payload:AIRequest,user=Depends(current_user)):
    if not settings.openai_api_key: return {'enabled':False,'message':'No AI provider is configured. Search remains available.'}
    source_text='\n'.join(f"- {s.get('title','')} | {s.get('url','')} | {s.get('description','')}" for s in payload.sources)
    system='You are MS WAVE AI. Answer only from the retrieved source material when sources are provided. Clearly label uncertainty. Never invent citations or sources.'
    body={'model':settings.openai_model,'messages':[{'role':'system','content':system},{'role':'user','content':payload.prompt+'\n\nRetrieved sources:\n'+source_text}],'temperature':0.2}
    async with httpx.AsyncClient(timeout=30) as client:
        r=await client.post(settings.openai_base_url.rstrip('/')+'/chat/completions',headers={'Authorization':f'Bearer {settings.openai_api_key}'},json=body)
    if r.status_code>=400: raise HTTPException(502,'AI provider temporarily unavailable.')
    data=r.json(); return {'enabled':True,'answer':data['choices'][0]['message']['content']}
