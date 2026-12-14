(t) => {
  const groups='tr,[role=row],li,[role=listitem],article';
  if(!document.querySelector('body') || !Array.from(document.body.querySelectorAll('*')).some(el=>
      el.getClientRects().length && el.parentElement.children.length>1 && el.innerText?.trim())){
    window.__wesResult={unsupported:true};return;
  }
  const host = document.createElement('wes-picker');
  document.documentElement.append(host);
  host.style.cssText = 'all:initial!important;position:fixed!important;bottom:12px!important;left:3%!important;width:94%!important;z-index:2147483647!important';
  const ui = host.attachShadow({mode:'open'});
  ui.innerHTML = `<style>section{direction:rtl;text-align:center;background:#102b44;color:white;border-radius:14px;padding:12px;font:17px/1.8 Tahoma,sans-serif}button{font:inherit;border:0;border-radius:7px;margin:4px;padding:2px 14px;cursor:pointer}button:focus-visible{outline:3px solid orange}button[aria-pressed=true],#done{background:#64efd5;color:#08263b}button:disabled{opacity:.45}b{color:#ffdd94}</style><section><div role="status"></div><b></b><br></section>`;
  const bar=ui.querySelector('section'), msg=ui.querySelector('div'), count=ui.querySelector('b');
  const buttons={}, cols=[];
  let row='', rows=[], mode='row';
  const all=(scope,css)=>Array.from(scope.querySelectorAll(css));
  function candidates(n){
    const tag=n.localName, out=[];
    for(const a of ['role','aria-label','itemprop','data-testid','data-field','name','headers']){
      const v=n.getAttribute(a);
      if(v && v.length<80 && !/\d{4}/.test(v))out.push(`${tag}[${a}="${CSS.escape(v)}"]`);
    }
    if(n.matches('a[href]'))out.push('a[href]');
    for(const c of n.classList)if(!/\d{3}|active|selected|hover/i.test(c))out.push(tag+'.'+CSS.escape(c));
    return [...out,tag];
  }
  function choose(n){
    if(n.closest('thead,tfoot'))return null;
    const semantic=n.closest(groups);
    for(let el=semantic||n;el && el!==document.body && el.parentElement;el=el.parentElement){
      const parent=el.parentElement;
      for(const part of candidates(el)){
        const group=all(parent,':scope > '+part);
        if(group.length<2)continue;
        const prefixes=parent.id?['#'+CSS.escape(parent.id)]:[];
        prefixes.push(...candidates(parent));
        if(parent.parentElement?.id)prefixes.unshift('#'+CSS.escape(parent.parentElement.id)+' > '+parent.localName);
        for(const prefix of prefixes){
          const css=prefix+' > '+part;
          if(all(document,css).length===group.length)return css;
        }
        return null;
      }
      if(semantic)break;
    }
  }
  function refresh(next,error){
    mode=next; msg.textContent=error||t[next];
    count.textContent=t.rows+' '+rows.length+'   •   '+t.cols+' '+cols.length;
    for(const [key,btn] of Object.entries(buttons)){
      btn.disabled=key==='done'?!cols.length:(!row && key!=='reset');
      btn.setAttribute('aria-pressed',String(key===mode));
    }
  }
  for(const key of ['text','link','reset','done']){
    const btn=buttons[key]=document.createElement('button');
    btn.textContent=t[key+'Button'];btn.id=key;bar.append(btn);
    btn.onclick=()=>{
      if(key==='done'){window.__wesResult={row,columns:cols};return;}
      if(key==='reset'){
        rows.forEach(r=>r.style.removeProperty('outline'));rows=[];row='';cols.length=0;refresh('row');
      }else refresh(key);
    };
  }
  refresh('row');
  document.addEventListener('click',e=>{
    if(e.target===host)return;
    e.preventDefault();e.stopImmediatePropagation();
    const n=e.target;
    if(!row){
      row=choose(n);
      if(!row)return refresh('row',t.ambiguous);
      rows=all(document,row);rows.forEach(r=>r.style.outline='2px solid #008876');
      return refresh('text');
    }
    const container=n.closest(row), node=mode==='link'?n.closest('a[href]'):n;
    if(!container||!node||node===container||!container.contains(node))return refresh(mode,t.inside);
    const css=candidates(node).find(s=>container.querySelector(s)===node && rows.every(r=>all(r,s).length===1));
    if(!css||cols.some(c=>c.css===css&&c.kind===mode))return refresh(mode,t.ambiguous);
    cols.push({css,kind:mode,name:mode+'_'+(cols.length+1)});
    refresh(mode==='text'?'link':'text');
  },true);
  // Make static cells reachable without following links. Only the picker DOM changes.
  const targets=document.querySelectorAll('td,li,article,[role=cell],[role=row],a[href]');
  for(const target of targets)if(target.tabIndex<0)target.tabIndex=0;
  const style=document.createElement('style');
  style.textContent=':focus-visible{outline:3px solid #cb5600!important;outline-offset:2px}body{padding-bottom:190px!important}';
  document.head.append(style);
  document.addEventListener('keydown',e=>{
    if(e.key==='Escape'){window.__wesResult={cancel:true};}
    if(e.target!==host && ['Enter',' '].includes(e.key) && e.target.matches('td,li,article,[role=cell],[role=row],a[href]')){
      e.preventDefault();e.target.click();
    }
  });
}
