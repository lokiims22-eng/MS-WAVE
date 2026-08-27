import type {Category,SearchResponse,Result} from '../types';
const json=async (url:string,init?:RequestInit)=>{const r=await fetch(url,{credentials:'include',...init});const data=await r.json().catch(()=>({}));if(!r.ok)throw new Error(data.detail||data.error||'Request failed');return data};
export const api={
 session:()=>json('/api/session'),
 login:(username:string,password:string)=>json('/api/login',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({username,password})}),
 logout:()=>json('/api/logout',{method:'POST'}),
 search:(q:string,category:Category)=>json(`/api/search?q=${encodeURIComponent(q)}&category=${category}`) as Promise<SearchResponse>,
 history:()=>json('/api/history') as Promise<{items:{query:string;category:string}[]}>,
 clearHistory:()=>json('/api/history',{method:'DELETE'}),
 bookmarks:()=>json('/api/bookmarks') as Promise<{items:Result[]}>,
 addBookmark:(item:Result)=>json('/api/bookmarks',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(item)}),
 removeBookmark:(url:string)=>json(`/api/bookmarks?url=${encodeURIComponent(url)}`,{method:'DELETE'}),
 ai:(prompt:string,sources:Result[])=>json('/api/ai',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({prompt,sources})}),
};
