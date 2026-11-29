// OMI-SPEC-240@0.2.0. Schema-validated, byte-bounded review only.
const key=r=>JSON.stringify([r.id,r.version]);
const unique=a=>new Set(a).size===a.length;
const cmp=(a,b)=>a<b?-1:a>b?1:0;
const sides=['top','bottom','left','right'];
export function evaluateRenderingProfile(s,capabilities){
 const diagnostics=[],readinessFindings=[],add=(code,path)=>diagnostics.push({code,path}),finding=(code,path)=>readinessFindings.push({code,path});
 const finish=(outcome,complete,effectiveRules=[],pageMargins=[])=>({outcome,complete,diagnostics,readiness:outcome==='invalid'?'not-ready':outcome==='indeterminate'?'indeterminate':readinessFindings.length?'not-ready':'ready-within-scope',readinessFindings,effectiveRules,pageMargins});
 if(s.styles.length>64||s.publicationProfile.styles.length>64||s.resources.length>256||[s.rendererBaseline,s.publicationProfile.baselineRules,s.overrides,...s.styles.flatMap(x=>[x.rules,...x.variants.map(v=>v.rules)])].some(a=>a.length>256)||s.styles.some(x=>x.variants.length>16)){add('RESOURCE_LIMIT','');return finish('indeterminate',false);}
 const stack=[s];while(stack.length){const v=stack.pop();if(typeof v==='string'){if(v.length>256){add('RESOURCE_LIMIT','');return finish('indeterminate',false);}if(/[\uD800-\uDFFF]/u.test(v)){add('INVALID_UNICODE','');return finish('invalid',true);}}else if(v&&typeof v==='object')stack.push(...Object.values(v));}
 const styles=new Map(s.styles.map(x=>[key(x),x])),resources=new Map(s.resources.map(x=>[x.id,x]));
 if(styles.size!==s.styles.length)add('DUPLICATE_STYLE','/styles');
 if(resources.size!==s.resources.length)add('DUPLICATE_RESOURCE','/resources');
 const available=s.publicationProfile.styles.map(key);
 if(!unique(available)||available.some(k=>!styles.has(k)))add('AVAILABLE_STYLE_INVALID','/publicationProfile/styles');
 if(!available.includes(key(s.publicationProfile.defaultStyle)))add('DEFAULT_STYLE_INVALID','/publicationProfile/defaultStyle');
 const chosen=key(s.selectedStyle??s.publicationProfile.defaultStyle);
 if(!available.includes(chosen))add('SELECTED_STYLE_INVALID','/selectedStyle');
 const checkLayer=(rules,path)=>{
   const seen=new Set();
   for(const [i,r] of rules.entries())for(const prop of Object.keys(r.properties)){
     const k=JSON.stringify([r.role,prop]);
     if(seen.has(k))add('DUPLICATE_LAYER_PROPERTY',path+'/'+i);seen.add(k);
     if(prop==='fontResourceId'&&r.properties[prop]!==null&&resources.get(r.properties[prop])?.kind!=='font')add('FONT_RESOURCE_INVALID',path+'/'+i);
   }
 };
 checkLayer(s.rendererBaseline,'/rendererBaseline');checkLayer(s.publicationProfile.baselineRules,'/publicationProfile/baselineRules');checkLayer(s.overrides,'/overrides');
 for(const [i,x] of s.styles.entries()){
   const p='/styles/'+i;
   checkLayer(x.rules,p+'/rules');
   if(!unique(x.variants.map(v=>v.target)))add('DUPLICATE_TARGET_VARIANT',p+'/variants');
   for(const [j,v] of x.variants.entries())checkLayer(v.rules,p+'/variants/'+j+'/rules');
   const seen=new Set([key(x)]);let n=x;
   while(n.basedOn){
     const parent=key(n.basedOn);
     if(!styles.has(parent)){add('PARENT_STYLE_MISSING',p);break;}
     if(seen.has(parent)){add('STYLE_CYCLE',p);break;}
     seen.add(parent);n=styles.get(parent);
   }
 }
 const paged=s.target.startsWith('pdf-'),features=new Set(),pageMargins=[];
 if(paged!==Boolean(s.page))add('PAGE_TARGET_MISMATCH','/page');
 if(s.page){
   const p=s.page,m=p.margins,h=m.mode==='facing'?m.inner+m.outer:m.left+m.right;
   if(h>=p.trimWidthUm||m.top+m.bottom>=p.trimHeightUm)add('CONTENT_AREA_NONPOSITIVE','/page/margins');
   features.add('page:geometry');features.add('note:'+p.noteOverflow);
   if(p.runningHeads)features.add('page:running-heads');
   if(p.pageNumbers)features.add('page:numbers');
   if(m.mode==='facing'){
     features.add('page:facing');
     for(const parity of [m.startParity,m.startParity==='odd'?'even':'odd']){
       const innerLeft=(parity==='odd')===(m.binding==='left');
       pageMargins.push({parity,left:innerLeft?m.inner:m.outer,right:innerLeft?m.outer:m.inner,top:m.top,bottom:m.bottom});
     }
   }else pageMargins.push({left:m.left,right:m.right,top:m.top,bottom:m.bottom});
   if(sides.some(k=>p.bleedUm[k]>0))features.add('page:bleed');
 }
 if(s.press){
   const p=s.press;
   if(s.target!=='pdf-print'||!s.page)add('PRESS_TARGET_INVALID','/press');
   if(resources.get(p.outputIntentResourceId)?.kind!=='icc')add('ICC_RESOURCE_INVALID','/press/outputIntentResourceId');
   if(!unique(p.spotInks)||!unique(p.marks))add('DUPLICATE_PRESS_SETTING','/press');
   if((p.marks.length>0)!==(p.marksExtentUm>0)||s.page&&p.marks.length&&sides.some(k=>s.page.mediaAllowanceUm[k]<p.marksExtentUm))add('MARKS_ALLOWANCE_INVALID','/press/marksExtentUm');
   features.add('press:cmyk');features.add('press:icc');
   if(p.spotInks.length)features.add('press:spot-'+p.spotPolicy);
   for(const m of p.marks)features.add('mark:'+m);
   if(p.raster)features.add('raster:'+p.raster.scope);
   if(p.screen)features.add('press:screening');
 }
 if(s.requestedConformance){
   if(!paged||s.requestedConformance.startsWith('PDF/X')&&(s.target!=='pdf-print'||!s.press))add('CONFORMANCE_TARGET_INVALID','/requestedConformance');
   features.add('conformance:'+s.requestedConformance);
 }
 if(diagnostics.length)return finish('invalid',true);
 const chain=[];let n=styles.get(chosen);
 while(n){chain.unshift(n);n=n.basedOn?styles.get(key(n.basedOn)):undefined;}
 const layers=[s.rendererBaseline,s.publicationProfile.baselineRules,...chain.map(x=>x.rules),...chain.map(x=>x.variants.find(v=>v.target===s.target)?.rules??[]),s.overrides];
 const effective=new Map();
 for(const rules of layers)for(const r of rules){
   if(!effective.has(r.role))effective.set(r.role,new Map());const m=effective.get(r.role);
   for(const [p,v] of Object.entries(r.properties)){if(v===null)m.delete(p);else m.set(p,v);}
 }
 const effectiveRules=[...effective].filter(([,m])=>m.size).sort(([a],[b])=>cmp(a,b)).map(([role,m])=>({role,properties:Object.fromEntries([...m].sort(([a],[b])=>cmp(a,b)))}));
 for(const r of effectiveRules)for(const p of Object.keys(r.properties))features.add('property:'+p);
 if(!capabilities||capabilities.renderer?.id!==s.renderer.id||capabilities.renderer?.version!==s.renderer.version||capabilities.target!==s.target||!Array.isArray(capabilities.features)||capabilities.features.length>256||capabilities.features.some(f=>typeof f!=='string'||f.length>256)||!unique(capabilities.features)){
   add('TRUSTED_CAPABILITIES_UNAVAILABLE','');return finish('indeterminate',false,effectiveRules,pageMargins);
 }
 const supported=new Set(capabilities.features);
 for(const f of [...features].sort(cmp))if(!supported.has(f))finding('UNSUPPORTED_EFFECTIVE_FEATURE','');
 // Stable feature IDs are controlled vocabulary, never source/user text.
 return {...finish('valid-within-scope',true,effectiveRules,pageMargins),requiredFeatures:[...features].sort(cmp),unsupportedFeatures:[...features].filter(f=>!supported.has(f)).sort(cmp)};
}
