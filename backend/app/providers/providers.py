from app.config import settings
from app.models.search import ProviderResponse, SearchResult
from app.providers.base import Provider
from app.providers.http import get_json

class WikipediaProvider(Provider):
    name='Wikipedia'; categories={'all','web','science','book'}
    async def search(self,q,category='all'):
        data=await get_json('https://en.wikipedia.org/w/api.php', {'action':'query','list':'search','srsearch':q,'format':'json','srlimit':10})
        out=[SearchResult(title=x['title'],url='https://en.wikipedia.org/wiki/'+x['title'].replace(' ','_'),description=x.get('snippet','').replace('<span class="searchmatch">','').replace('</span>',''),source=self.name,type='web') for x in data.get('query',{}).get('search',[])]
        return ProviderResponse(provider=self.name,results=out)

class SearXNGProvider(Provider):
    name='SearXNG'; categories={'all','web','images','videos','news'}
    async def search(self,q,category='all'):
        if not settings.searxng_url: return ProviderResponse(provider=self.name,results=[],success=False,error='Not configured')
        url=settings.searxng_url.rstrip('/')+'/search'
        params={'q':q,'format':'json'}
        if category in {'images','videos','news'}: params['categories']='images' if category=='images' else category
        data=await get_json(url,params)
        typ={'images':'image','videos':'video','news':'news'}.get(category,'web')
        out=[SearchResult(title=x.get('title',''),url=x.get('url',''),description=x.get('content','') or '',source=self.name,type=typ,thumbnail=x.get('thumbnail')) for x in data.get('results',[]) if x.get('url')]
        return ProviderResponse(provider=self.name,results=out)

class BraveProvider(Provider):
    name='Brave'; categories={'all','web','news','images'}
    async def search(self,q,category='all'):
        if not settings.brave_search_api_key: return ProviderResponse(provider=self.name,results=[],success=False,error='Not configured')
        endpoint='https://api.search.brave.com/res/v1/web/search'
        if category=='news': endpoint='https://api.search.brave.com/res/v1/news/search'
        if category=='images': endpoint='https://api.search.brave.com/res/v1/images/search'
        data=await get_json(endpoint,{'q':q,'count':10},{'X-Subscription-Token':settings.brave_search_api_key,'Accept':'application/json'})
        if category=='news': arr=data.get('results',[]); typ='news'
        elif category=='images': arr=data.get('results',[]); typ='image'
        else: arr=data.get('web',{}).get('results',[]); typ='web'
        out=[SearchResult(title=x.get('title',''),url=x.get('url',''),description=x.get('description','') or x.get('snippet','') or '',source=self.name,type=typ,thumbnail=(x.get('thumbnail') or {}).get('src') if isinstance(x.get('thumbnail'),dict) else x.get('thumbnail'),publishedAt=x.get('age')) for x in arr if x.get('url')]
        return ProviderResponse(provider=self.name,results=out)

class YouTubeProvider(Provider):
    name='YouTube'; categories={'videos'}
    async def search(self,q,category='videos'):
        if not settings.youtube_api_key: return ProviderResponse(provider=self.name,results=[],success=False,error='Not configured')
        data=await get_json('https://www.googleapis.com/youtube/v3/search',{'part':'snippet','q':q,'type':'video','maxResults':10,'key':settings.youtube_api_key})
        out=[]
        for x in data.get('items',[]):
            vid=x.get('id',{}).get('videoId'); sn=x.get('snippet',{})
            if vid: out.append(SearchResult(title=sn.get('title',''),url=f'https://www.youtube.com/watch?v={vid}',description=sn.get('description',''),source=self.name,type='video',thumbnail=sn.get('thumbnails',{}).get('medium',{}).get('url'),publishedAt=sn.get('publishedAt'),author=sn.get('channelTitle'),metadata={'videoId':vid}))
        return ProviderResponse(provider=self.name,results=out)

class OpenAlexProvider(Provider):
    name='OpenAlex'; categories={'science'}
    async def search(self,q,category='science'):
        data=await get_json('https://api.openalex.org/works',{'search':q,'per-page':10})
        out=[]
        for x in data.get('results',[]):
            url=x.get('doi') or x.get('id'); authors=', '.join((a.get('author') or {}).get('display_name','') for a in x.get('authorships',[])[:6])
            out.append(SearchResult(title=x.get('title',''),url=url or '',description=(x.get('abstract_inverted_index') and 'Abstract available in OpenAlex.') or '',source=self.name,type='science',publishedAt=x.get('publication_date'),author=authors,metadata={'doi':x.get('doi'),'cited_by_count':x.get('cited_by_count',0)}))
        return ProviderResponse(provider=self.name,results=[x for x in out if x.url])

class ArxivProvider(Provider):
    name='arXiv'; categories={'science'}
    async def search(self,q,category='science'):
        import xml.etree.ElementTree as ET
        from app.providers.http import get_text
        text=await get_text('https://export.arxiv.org/api/query',{'search_query':f'all:{q}','start':0,'max_results':10})
        root=ET.fromstring(text); ns={'a':'http://www.w3.org/2005/Atom'}; out=[]
        for e in root.findall('a:entry',ns):
            out.append(SearchResult(title=' '.join((e.findtext('a:title',default='',namespaces=ns)).split()),url=e.findtext('a:id',default='',namespaces=ns),description=' '.join((e.findtext('a:summary',default='',namespaces=ns)).split())[:500],source=self.name,type='science',publishedAt=e.findtext('a:published',default='',namespaces=ns),author=', '.join(a.findtext('a:name',default='',namespaces=ns) for a in e.findall('a:author',ns))))
        return ProviderResponse(provider=self.name,results=out)

class OSMProvider(Provider):
    name='OpenStreetMap'; categories={'maps'}
    async def search(self,q,category='maps'):
        data=await get_json(settings.nominatim_url.rstrip('/')+'/search',{'q':q,'format':'jsonv2','limit':10},{'Accept-Language':'en'})
        out=[SearchResult(title=x.get('display_name','').split(',')[0],url=f'https://www.openstreetmap.org/?mlat={x.get("lat")}&mlon={x.get("lon")}',description=x.get('display_name',''),source=self.name,type='map',metadata={'lat':x.get('lat'),'lon':x.get('lon'),'type':x.get('type')}) for x in data]
        return ProviderResponse(provider=self.name,results=out)

class OpenMeteoProvider(Provider):
    name='Open-Meteo'; categories={'weather'}
    async def search(self,q,category='weather'):
        geo=await get_json('https://geocoding-api.open-meteo.com/v1/search',{'name':q.replace('weather in ','',1),'count':1,'language':'en','format':'json'})
        loc=(geo.get('results') or [None])[0]
        if not loc: return ProviderResponse(provider=self.name,results=[])
        weather=await get_json('https://api.open-meteo.com/v1/forecast',{'latitude':loc['latitude'],'longitude':loc['longitude'],'current':'temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code','daily':'temperature_2m_max,temperature_2m_min,weather_code','timezone':'auto'})
        cur=weather.get('current',{})
        desc=f"{loc.get('name')}: {cur.get('temperature_2m')}°C, humidity {cur.get('relative_humidity_2m')}%, wind {cur.get('wind_speed_10m')} km/h."
        return ProviderResponse(provider=self.name,results=[SearchResult(title=f"Weather in {loc.get('name')}",url='https://open-meteo.com/',description=desc,source=self.name,type='weather',metadata={'current':cur,'daily':weather.get('daily')})])

class FrankfurterProvider(Provider):
    name='Frankfurter'; categories={'currency'}
    async def search(self,q,category='currency'):
        import re
        m=re.search(r'([0-9]+(?:\.[0-9]+)?)\s*([A-Za-z]{3})\s*(?:to|in)\s*([A-Za-z]{3})',q)
        if not m: return ProviderResponse(provider=self.name,results=[])
        amount,base,target=float(m.group(1)),m.group(2).upper(),m.group(3).upper()
        data=await get_json('https://api.frankfurter.app/latest',{'amount':amount,'from':base,'to':target})
        val=data.get('rates',{}).get(target)
        return ProviderResponse(provider=self.name,results=[SearchResult(title=f'{amount:g} {base} to {target}',url='https://www.frankfurter.app/',description=f'{val} {target}' if val is not None else 'No conversion returned.',source=self.name,type='currency',metadata={'rate':val,'date':data.get('date')})])

class CoinGeckoProvider(Provider):
    name='CoinGecko'; categories={'crypto'}
    async def search(self,q,category='crypto'):
        coin=q.lower().replace(' price','').strip()
        mapping={'bitcoin':'bitcoin','btc':'bitcoin','ethereum':'ethereum','eth':'ethereum','solana':'solana','sol':'solana'}
        coin=mapping.get(coin,coin.replace(' ','-'))
        data=await get_json('https://api.coingecko.com/api/v3/simple/price',{'ids':coin,'vs_currencies':'usd','include_24hr_change':'true'})
        item=data.get(coin)
        if not item: return ProviderResponse(provider=self.name,results=[])
        return ProviderResponse(provider=self.name,results=[SearchResult(title=f'{coin.title()} price',url='https://www.coingecko.com/',description=f"${item.get('usd')} USD; 24h change {item.get('usd_24h_change')}%",source=self.name,type='crypto',metadata=item)])

class CountriesProvider(Provider):
    name='REST Countries'; categories={'country'}
    async def search(self,q,category='country'):
        data=await get_json(f'https://api.restcountries.com/countries/v5/names.common/{q.strip()}',headers={'Authorization':'Bearer rc_live_demo'})
        objects=data.get('data',{}).get('objects',[]) if isinstance(data,dict) else []
        out=[]
        for x in objects:
            name=x.get('name',{}).get('common',''); capital=', '.join(x.get('capital') or [])
            out.append(SearchResult(title=name,url='https://restcountries.com/',description=f"Capital: {capital}. Region: {x.get('region','')}. Population: {x.get('population','')}",source=self.name,type='country',thumbnail=(x.get('flags') or {}).get('png'),metadata={'currency':x.get('currencies'),'languages':x.get('languages')}))
        return ProviderResponse(provider=self.name,results=out)

class NASAProvider(Provider):
    name='NASA'; categories={'space','all'}
    async def search(self,q,category='space'):
        data=await get_json('https://images-api.nasa.gov/search',{'q':q,'media_type':'image','page_size':10})
        out=[]
        for x in data.get('collection',{}).get('items',[]):
            d=(x.get('data') or [{}])[0]; links=x.get('links') or []
            thumb=links[0].get('href') if links else None
            out.append(SearchResult(title=d.get('title',''),url=d.get('nasa_id') and f"https://images.nasa.gov/details/{d['nasa_id']}",description=d.get('description','')[:500],source=self.name,type='space',thumbnail=thumb,publishedAt=d.get('date_created')))
        return ProviderResponse(provider=self.name,results=[x for x in out if x.url])

class OpenLibraryProvider(Provider):
    name='Open Library'; categories={'book'}
    async def search(self,q,category='book'):
        data=await get_json('https://openlibrary.org/search.json',{'q':q,'limit':10})
        out=[]
        for x in data.get('docs',[]):
            key=x.get('key',''); out.append(SearchResult(title=x.get('title',''),url='https://openlibrary.org'+key,description=', '.join(x.get('author_name',[])[:5]),source=self.name,type='book',thumbnail=f'https://covers.openlibrary.org/b/id/{x.get("cover_i")}-M.jpg' if x.get('cover_i') else None,metadata={'first_publish_year':x.get('first_publish_year')}))
        return ProviderResponse(provider=self.name,results=out)

class MusicBrainzProvider(Provider):
    name='MusicBrainz'; categories={'music'}
    async def search(self,q,category='music'):
        data=await get_json('https://musicbrainz.org/ws/2/recording',{'query':q,'fmt':'json','limit':10},{'User-Agent':'MS-WAVE/3.0'})
        out=[]
        for x in data.get('recordings',[]):
            rid=x.get('id'); artists=', '.join(a.get('name','') for a in x.get('artist-credit',[]) if isinstance(a,dict))
            out.append(SearchResult(title=x.get('title',''),url=f'https://musicbrainz.org/recording/{rid}',description=artists,source=self.name,type='music'))
        return ProviderResponse(provider=self.name,results=out)

class InternetArchiveProvider(Provider):
    name='Internet Archive'; categories={'archive','all'}
    async def search(self,q,category='archive'):
        data=await get_json('https://archive.org/advancedsearch.php',{'q':q,'fl[]':['identifier','title','description','mediatype','date'],'rows':10,'page':1,'output':'json'})
        out=[]
        for x in data.get('response',{}).get('docs',[]):
            ident=x.get('identifier'); out.append(SearchResult(title=x.get('title',''),url=f'https://archive.org/details/{ident}',description=str(x.get('description',''))[:500],source=self.name,type='archive',publishedAt=x.get('date')))
        return ProviderResponse(provider=self.name,results=out)

class GitHubProvider(Provider):
    name='GitHub'; categories={'github'}
    async def search(self,q,category='github'):
        headers={'Accept':'application/vnd.github+json'}
        if settings.github_token: headers['Authorization']=f'Bearer {settings.github_token}'
        data=await get_json('https://api.github.com/search/repositories',{'q':q,'per_page':10},headers)
        out=[SearchResult(title=x.get('full_name',''),url=x.get('html_url',''),description=x.get('description') or '',source=self.name,type='github',metadata={'stars':x.get('stargazers_count',0),'language':x.get('language')}) for x in data.get('items',[])]
        return ProviderResponse(provider=self.name,results=out)

class GDELTProvider(Provider):
    name='GDELT'; categories={'news'}
    async def search(self,q,category='news'):
        data=await get_json('https://api.gdeltproject.org/api/v2/doc/doc',{'query':q,'mode':'artlist','format':'json','maxrecords':10,'sort':'HybridRel'})
        out=[SearchResult(title=x.get('title',''),url=x.get('url',''),description=x.get('seendate',''),source=self.name,type='news',publishedAt=x.get('seendate')) for x in data.get('articles',[]) if x.get('url')]
        return ProviderResponse(provider=self.name,results=out)

PROVIDERS=[WikipediaProvider(),SearXNGProvider(),BraveProvider(),YouTubeProvider(),OpenAlexProvider(),ArxivProvider(),OSMProvider(),OpenMeteoProvider(),FrankfurterProvider(),CoinGeckoProvider(),CountriesProvider(),NASAProvider(),OpenLibraryProvider(),MusicBrainzProvider(),InternetArchiveProvider(),GitHubProvider(),GDELTProvider()]
