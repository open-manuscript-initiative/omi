// OMI-SPEC-300@0.2.0. Schema-validated, byte-bounded synthetic review only.
import {createHash} from 'node:crypto';
const cmp=(a,b)=>a<b?-1:a>b?1:0;
const sort=a=>[...a].sort(cmp);
const pair=p=>JSON.stringify([p.action,p.scopeId]);
const dep=d=>JSON.stringify([d.id,d.version]);
const unique=a=>new Set(a).size===a.length;
const safe=s=>typeof s==='string'&&s.length<=256&&s.trim().length>0&&!/[\uD800-\uDFFF]/u.test(s);
const allowedActions=new Set(['manuscript-read','manuscript-write','export','network','storage-read','storage-write','event-subscribe','ui-register','credential-use']);
const allowedExtensions=new Set(['scholarly-object','metadata','annotation','citation','review','renderer','import','export','validator','integration','workflow','ui','event-subscriber']);
const allowedIsolation=new Set(['isolated-process','sandboxed-worker','host-managed']);
const isDigest=s=>typeof s==='string'&&/^[a-f0-9]{64}$/.test(s);
const validPermission=p=>allowedActions.has(p?.action)&&safe(p.scopeId)&&/^[A-Za-z0-9][A-Za-z0-9._:-]*$/.test(p.scopeId);
export function pluginManifestBinding(p){
 return createHash('sha256').update(JSON.stringify([p.id,p.version,p.packageDigest,sort(p.coreVersions),sort(p.apiVersions),sort(p.dependencies.map(dep)),sort(p.extensions),sort(p.permissions.map(pair)),p.isolation]),'utf8').digest('hex');
}
export function evaluatePluginActivation(s,host){
 const diagnostics=[],readinessFindings=[],add=(code,path)=>diagnostics.push({code,path}),finding=(code,path)=>readinessFindings.push({code,path});
 const finish=(outcome,complete,activationOrder=[])=>({outcome,complete,diagnostics,readiness:outcome==='invalid'?'not-ready':outcome==='indeterminate'?'indeterminate':readinessFindings.length?'not-ready':'ready-within-scope',readinessFindings,activationOrder});
 if(s.plugins.length>128||s.plugins.some(p=>[p.coreVersions,p.apiVersions,p.dependencies,p.extensions,p.permissions].some(a=>a.length>32))||Array.isArray(host?.plugins)&&host.plugins.length>128){add('RESOURCE_LIMIT','');return finish('indeterminate',false);}
 const stack=[s];while(stack.length){const v=stack.pop();if(typeof v==='string'){if(v.length>256){add('RESOURCE_LIMIT','');return finish('indeterminate',false);}if(!safe(v)){add('INVALID_STRING','');return finish('invalid',true);}}else if(v&&typeof v==='object')stack.push(...Object.values(v));}
 const plugins=new Map(s.plugins.map((p,i)=>[p.id,{p,i}]));
 if(plugins.size!==s.plugins.length)add('DUPLICATE_PLUGIN','/plugins');
 if(!plugins.has(s.requestedPluginId))add('REQUESTED_PLUGIN_MISSING','/requestedPluginId');
 for(const [i,p] of s.plugins.entries()){
   const path='/plugins/'+i;
   if(!unique(p.coreVersions)||!unique(p.apiVersions)||!unique(p.extensions)||!unique(p.permissions.map(pair))||!unique(p.dependencies.map(d=>d.id)))add('DUPLICATE_MANIFEST_ENTRY',path);
   for(const d of p.dependencies){
     if(!plugins.has(d.id))add('DEPENDENCY_MISSING',path+'/dependencies');
     else if(plugins.get(d.id).p.version!==d.version)add('DEPENDENCY_VERSION_MISMATCH',path+'/dependencies');
   }
 }
 if(diagnostics.length)return finish('invalid',true);
 const state=new Map(),ordered=[];
 function visit(id){
   if(state.get(id)===1){add('DEPENDENCY_CYCLE','/plugins');return;}
   if(state.get(id)===2)return;
   state.set(id,1);
   for(const d of sort(plugins.get(id).p.dependencies.map(d=>d.id)))visit(d);
   state.set(id,2);ordered.push(id);
 }
 for(const id of sort([...plugins.keys()]))visit(id);
 if(diagnostics.length)return finish('invalid',true);
 if(!host||!['id','coreVersion','apiVersion'].every(k=>safe(host[k])&&host[k]===s.host[k])||
 !Array.isArray(host.extensions)||host.extensions.length>32||!unique(host.extensions)||host.extensions.some(x=>!allowedExtensions.has(x))||
 !Array.isArray(host.isolationModes)||host.isolationModes.length>3||!unique(host.isolationModes)||host.isolationModes.some(x=>!allowedIsolation.has(x))||
 !Array.isArray(host.plugins)||!unique(host.plugins.map(p=>p?.id))||host.plugins.some(p=>!safe(p?.id)||!safe(p.version)||!isDigest(p.packageDigest)||!isDigest(p.manifestDigest)||typeof p.allowActivation!=='boolean'||!Array.isArray(p.grants)||p.grants.length>32||p.grants.some(g=>!validPermission(g))||!unique(p.grants.map(pair)))){
   add('TRUSTED_HOST_EVIDENCE_UNAVAILABLE','/host');return finish('indeterminate',false);
 }
 const closure=new Set();
 function include(id){if(closure.has(id))return;closure.add(id);for(const d of plugins.get(id).p.dependencies)include(d.id);}
 include(s.requestedPluginId);
 const evidence=new Map(host.plugins.map(p=>[p.id,p]));
 for(const id of ordered.filter(id=>closure.has(id))){
   const {p,i}=plugins.get(id),path='/plugins/'+i,e=evidence.get(id);
   if(!p.coreVersions.includes(host.coreVersion)||!p.apiVersions.includes(host.apiVersion))finding('HOST_VERSION_UNSUPPORTED',path);
   if(!['initialized','inactive','active'].includes(p.state))finding('LIFECYCLE_NOT_ELIGIBLE',path);
   if(p.extensions.some(x=>!host.extensions.includes(x)))finding('EXTENSION_UNSUPPORTED',path);
   if(!host.isolationModes.includes(p.isolation))finding('ISOLATION_UNSUPPORTED',path);
   if(!e||e.version!==p.version||e.packageDigest!==p.packageDigest||e.manifestDigest!==pluginManifestBinding(p)){finding('PACKAGE_MANIFEST_EVIDENCE_MISMATCH',path);continue;}
   if(!e.allowActivation)finding('ACTIVATION_NOT_APPROVED',path);
   const grants=new Set(e.grants.map(pair));
   for(const [j,g] of p.permissions.entries())if(!grants.has(pair(g)))finding('PERMISSION_NOT_GRANTED',path+'/permissions/'+j);
   if(p.state==='active'&&p.dependencies.some(d=>plugins.get(d.id).p.state!=='active'))finding('ACTIVE_DEPENDENCY_INACTIVE',path);
 }
 return finish('valid-within-scope',true,readinessFindings.length?[]:ordered.filter(id=>closure.has(id)&&plugins.get(id).p.state!=='active'));
}
