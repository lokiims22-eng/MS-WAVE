from fastapi import APIRouter, Depends, HTTPException, Query
from app.auth.security import current_user
from app.models.search import SearchResponse
from app.providers import PROVIDERS
from app.search.pipeline import run_search
from app.api.userdata import history

router=APIRouter(prefix='/api')

@router.get('/search', response_model=SearchResponse)
async def search(q: str=Query(min_length=1,max_length=500), category: str='all', user=Depends(current_user)):
    allowed={'all','web','images','videos','news','science','maps','weather','currency','crypto','country','space','book','music','archive','github'}
    if category not in allowed: raise HTTPException(400,'Unsupported category.')
    clean=q.strip()
    results,removed,statuses,collected=await run_search(clean,category,PROVIDERS)
    history[user].append({'query':clean,'category':category})
    return SearchResponse(query=clean,category=category,results=results,sourcesQueried=len(statuses),successfulProviders=sum(1 for x in statuses if x['success']),unavailableProviders=sum(1 for x in statuses if not x['success']),resultsCollected=collected,duplicatesRemoved=removed,providerStatus=statuses)

@router.get('/providers')
async def providers(user=Depends(current_user)):
    return [{'provider':p.name,'categories':sorted(p.categories),'configured':not ((p.name=='SearXNG' and not __import__('app.config',fromlist=['settings']).settings.searxng_url) or (p.name=='Brave' and not __import__('app.config',fromlist=['settings']).settings.brave_search_api_key) or (p.name=='YouTube' and not __import__('app.config',fromlist=['settings']).settings.youtube_api_key))} for p in PROVIDERS]
