import type {Catalog,CohortFilters,Fact,Hospital,Snapshot} from './types';
const base=import.meta.env.BASE_URL;
export const asset=(path:string)=>base+path.replace(/^\//,'');
export const repository='https://github.com/emileymynhier1/caremetrics-healthcare-intelligence';
export const doc=(path:string)=>repository+'/blob/main/'+path;
async function readVerified<T>(name:string,sha:string,signal:AbortSignal):Promise<T>{
  const response=await fetch(asset('data/'+name),{signal});
  if(!response.ok)throw new Error(`Snapshot file could not be loaded (${response.status}).`);
  const bytes=await response.arrayBuffer();
  const digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),b=>b.toString(16).padStart(2,'0')).join('');
  if(digest!==sha)throw new Error('Snapshot integrity check failed. Reload after the deployment finishes.');
  return JSON.parse(new TextDecoder().decode(bytes)) as T;
}
export async function loadSnapshot(signal:AbortSignal):Promise<Snapshot>{
  const response=await fetch(asset('data/manifest.json'),{signal});
  if(!response.ok)throw new Error('The public snapshot is unavailable. Please try again.');
  const manifest=await response.json() as {schema_version:number;files:Record<string,{sha256:string}>};
  if(manifest.schema_version!==2)throw new Error('Unsupported snapshot version.');
  for(const name of ['catalog','performance','issues','interoperability','operations']){
    if(!/^[a-f0-9]{64}$/.test(manifest.files?.[name+'.json']?.sha256??''))throw new Error('Incomplete snapshot manifest.');
  }
  const [catalog,packed,issues,interop,operations]=await Promise.all([
    readVerified<Catalog>('catalog.json',manifest.files['catalog.json'].sha256,signal),
    readVerified<{columns:(keyof Fact)[];rows:(string|number|null)[][]}>('performance.json',manifest.files['performance.json'].sha256,signal),
    readVerified<Snapshot['issues']>('issues.json',manifest.files['issues.json'].sha256,signal),
    readVerified<Snapshot['interop']>('interoperability.json',manifest.files['interoperability.json'].sha256,signal),
    readVerified<Snapshot['operations']>('operations.json',manifest.files['operations.json'].sha256,signal),
  ]);
  const facts=packed.rows.map(values=>Object.fromEntries(packed.columns.map((key,i)=>[key,values[i]])) as Fact);
  return {catalog,facts,issues,interop,operations};
}
export function coverage(facts:Fact[]):Map<string,number>{
  const counts=new Map<string,{total:number;numeric:number}>();
  for(const fact of facts){const c=counts.get(fact.ccn)??{total:0,numeric:0};c.total++;if(fact.value!==null)c.numeric++;counts.set(fact.ccn,c);}
  return new Map([...counts].map(([id,c])=>[id,100*c.numeric/c.total]));
}
export function cohort(hospitals:Hospital[],facts:Fact[],filters:CohortFilters,selected:string,mid:string,pid:string){
  const completeness=coverage(facts);
  const eligible=hospitals.filter(h=>(!filters.hospital_type||h.hospital_type===filters.hospital_type)&&(!filters.ownership||(h.ownership===filters.ownership&&!h.profile_reviews.some(r=>r.field==='ownership')))&&(!filters.emergency_services||(h.emergency_services===filters.emergency_services&&!h.profile_reviews.some(r=>r.field==='emergency_services')))&&(!filters.county||h.county===filters.county)&&(!filters.exclude_selected||h.ccn!==selected)&&(completeness.get(h.ccn)??0)>=filters.minimum_coverage);
  const ids=new Set(eligible.map(h=>h.ccn));
  const records=facts.filter(f=>ids.has(f.ccn)&&f.measure_id===mid&&f.period_id===pid);
  const values=records.flatMap(f=>f.value==null?[]:[f.value]).sort((a,b)=>a-b);
  const n=values.length,mean=n?values.reduce((a,b)=>a+b,0)/n:null;
  return {hospitals:eligible,records,values,n,mean,median:n?(values[Math.floor((n-1)/2)]+values[Math.floor(n/2)])/2:null,missing:records.length-n,unreported:eligible.length-records.length};
}
export function externalUrl(value:string):string|undefined {
  try {
    const url=new URL(value);
    if(url.protocol==='https:'&&!url.username&&!url.password)return url.href;
  } catch { /* Untrusted or malformed links stay inert. */ }
  return undefined;
}
export function download(name:string,content:string,type='application/json'){
  const url=URL.createObjectURL(new Blob([content],{type}));const link=document.createElement('a');link.href=url;link.download=name;link.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
}
export function exportCsv(facts:Fact[],catalog:Catalog){
  const quote=(value:unknown)=>{let s=value==null?'':String(value);if(/^[\t\r\n]|^\s*[=+@＝＋＠－-]/.test(s)&&typeof value==='string')s="'"+s;return '"'+s.replace(/"/g,'""')+'"';};
  const keys:['ccn','measure_id','period_id','value','value_status','raw_value','snapshot_id','source_row']=['ccn','measure_id','period_id','value','value_status','raw_value','snapshot_id','source_row'];
  return '\uFEFF'+[keys.join(',')+',unit,source_url',...facts.map(f=>[...keys.map(k=>quote(f[k])),quote(catalog.measures.find(m=>m.measure_id===f.measure_id)?.unit),quote(catalog.sources.find(s=>s.snapshot_id===f.snapshot_id)?.url)].join(','))].join('\r\n');
}
