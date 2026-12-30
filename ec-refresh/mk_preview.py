# 2026-12-28 杰哥「改之前我看一下想改怎樣」：程式要改的內容預覽（PChome 換圖＋前台品名、MOMO 品名）
import json,requests,html,re
K='AIzaSyBFIekk-vqXwYlnwBSRqJ6LtIq1vgInOaI';DB='https://order-system-dddca-default-rtdb.firebaseio.com'
t=requests.post(f"https://identitytoolkit.googleapis.com/v1/accounts:signUp?key={K}",json={"returnSecureToken":True}).json()['idToken']
rv=requests.get(f"{DB}/ecImgReview.json",params={'auth':t}).json() or {}
sets=json.load(open('sets.json',encoding='utf8'))['sets']
fk=lambda k:k.replace('.','_').replace('#','_').replace('$','_').replace('/','_').replace('[','_').replace(']','_')
ACC=['琴袋','琴盒','琴椅','耳機','踏板','調音器','配件包','背帶','譜架','保護貼','琴架','腳架','導線','變壓器','移調夾','鼓椅','鼓毯','鼓棒','Pick','pick','彈片','擦琴布','教材','譜']
E=html.escape
B='https://momo-integration-production.up.railway.app'
TOK=re.search(r'token=([A-Za-z0-9_-]+)',open('D:/Coding/yu-toolbox/app.py',encoding='utf-8').read()).group(1)
pc={};mo={}
for st in ('live','paused'):
    for x in requests.get(f'{B}/api/pchome/listings?status={st}&token={TOK}',timeout=600).json().get('items') or []: pc[str(x.get('groupId'))[:16]]=x
    for x in requests.get(f'{B}/api/momo/listings?status={st}&token={TOK}',timeout=600).json().get('items') or []: mo[str(x['goodsCode'])]=x
CP=json.load(open('D:/Coding/_營業文件/電商紅字標語_20261228/copy.json',encoding='utf8'))
def pcsafe(t): return t.replace('＋','+').replace('×','x').replace('、',' ').replace('／','/').replace('：',':').replace('，',' ').replace('！','!')

MD=json.load(open('D:/Coding/_營業文件/電商紅字標語_20261228/models.json',encoding='utf8'))
SYN={'琴袋':['琴袋','琴包','琴盒','軟袋','硬盒','水桶包'],'琴盒':['琴盒','硬盒'],'配件包':['配件包','撥片','彈片','五大配件','小配件'],'彈片':['彈片','撥片'],'Pick':['撥片','彈片'],'pick':['撥片','彈片']}
def acc_diff(key,new):
    box=' '.join((MD.get(key) or {}).get('box') or [])
    if not box or '依賣場' in box: return []
    cat=(MD.get(key) or {}).get('cat')
    # 12/28 杰哥：吉他都會送保護貼（MC10 系列除外），烏克麗麗沒送
    return [a for a in ACC if a in new and not any(x in box for x in SYN.get(a,[a])) and not (a=='保護貼' and cat=='木吉他' and not key.endswith('MC10'))]
rows=[];n={'PChome':0,'MOMO':0};warn=0
for s in sets:
    if s['key'].startswith('範例') or (rv.get(fk(s['key'])) or {}).get('review')!='ok': continue
    imgs=[i['src'] for i in s['images']]
    mains=[i for i in imgs if '_m0' in i]; intro=[i for i in imgs if '_i' in i]
    h=[f"<section data-k='{E(fk(s['key']))}'><h2>{E(s['brand'])} {E(s['model'])} <small>{len(s['listings'])} 個賣場</small></h2>"]
    for l in s['listings']:
        pf=l['pf']; n[pf]+=1
        nn=l['newName'] if pf=='PChome' else re.sub(r'^【[^】]*】','',l['newName'])
        d=acc_diff(s['key'],l['newName']); warn+=bool(d)
        w=f"<div class=warn>新品名寫有附：{E('、'.join(d))}，但主人審過的內容物圖沒有，要確認</div>" if d else ""
        if pf=='PChome':
            f1=l.get('first') or (mains[0] if mains else '')
            old=l.get('firstOld') or ''
            what=f"換主圖 {1+max(0,len(mains)-1)} 張（第 1 張用這個賣場專屬的）＋描述圖 {len(intro)} 張＋前台品名＋紅字＋三行賣點"
            pic=f"<div class=pics><figure><img loading=lazy src='{E(old)}'><figcaption>現在</figcaption></figure><span>→</span><figure><img loading=lazy src='{E(f1)}'><figcaption>改成</figcaption></figure></div>"
        else:
            what="改品名＋紅字＋三行重點（換圖沒有 API，雨停手動換）"; pic=""
        cp=CP.get(s['key'])
        if cp:
            if pf=='MOMO':
                cur=mo.get(str(l['id'])) or {}; oh=cur.get('headline',''); oc=(cur.get('content') or '').replace('\n',' / ')
                pr=float(cur.get('salePrice') or 0); nh=cp['headline'] if pr>=290 else cp['headline_nofree']; nc=' / '.join(cp['content'])
                red=f"<div class=red><div class=o>紅字現在：{E(oh) or '（空白）'}</div><div class=nr>紅字改成：{E(nh)}</div><div class=o>三行重點現在：{E(oc) or '（空白）'}</div><div class=n>三行重點改成：{E(nc)}</div></div>"
            else:
                cur=pc.get(str(l['id'])[:16]) or {}; oh=cur.get('tagLine','')
                nh=pcsafe(cp['headline_nofree']); nc=' / '.join(pcsafe(x) for x in cp['content'])
                red=f"<div class=red><div class=o>紅字現在：{E(oh) or '（空白）'}</div><div class=nr>紅字改成：{E(nh)}</div><div class=n>三行賣點改成：{E(nc)}</div></div>"
        else: red="<div class=warn>這組還沒寫紅字</div>"
        h.append(f"<div class='row {pf}'><div class=hd><b>{pf}</b> <a href='{E(l['url'])}' target=_blank>{E(l['id'])}</a> <span class=what>{what}</span></div>{pic}<div class=nm><div class=o>現在：{E(l['name'])}</div><div class=n>改成：{E(nn)}</div>{w}{red}</div><textarea class=bn data-k='{E(fk(s['key']))}' data-l='{E(fk(pf+'_'+str(l['id'])))}' placeholder='這個賣場要調整什麼（打完自動存）'></textarea></div>")
    h.append(f"<div class=setnote><b>這一組要調整的（全部賣場一起）</b><textarea class=bn data-k='{E(fk(s['key']))}' data-l='_set' placeholder='例：紅字改成…／這組先不要送'></textarea></div></section>"); rows.append("".join(h))
page=f"""<!doctype html><html lang=zh-Hant><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><meta name=robots content=noindex><title>程式改圖改名預覽</title>
<style>body{{font-family:-apple-system,"PingFang TC","Microsoft JhengHei",sans-serif;margin:0;background:#f4f2ee;color:#222}}header{{position:sticky;top:0;background:#1d2b44;color:#fff;padding:12px 16px;z-index:2}}header h1{{font-size:17px;margin:0 0 4px}}header p{{margin:0;font-size:13px;opacity:.85}}
main{{max-width:980px;margin:auto;padding:10px}}section{{background:#fff;border-radius:12px;margin:12px 0;padding:12px 14px;box-shadow:0 1px 3px #0001}}h2{{font-size:16px;margin:2px 0 8px}}h2 small{{color:#888;font-weight:400}}
.row{{border-top:1px solid #eee;padding:10px 0}}.hd{{font-size:13px}}.hd b{{display:inline-block;padding:1px 8px;border-radius:9px;color:#fff;background:#c0392b}}.MOMO .hd b{{background:#d6336c}}.PChome .hd b{{background:#e8590c}}.what{{color:#555;margin-left:6px}}
.pics{{display:flex;align-items:center;gap:10px;margin:8px 0}}.pics img{{width:150px;height:150px;object-fit:contain;background:#fafafa;border:1px solid #ddd;border-radius:6px}}figure{{margin:0;text-align:center;font-size:12px;color:#666}}.pics span{{font-size:22px;color:#999}}
.nm{{font-size:13.5px;line-height:1.5}}.o{{color:#888}}.n{{color:#0b6b2f;font-weight:600}}.red{{margin-top:6px;border-left:3px solid #d0021b;padding-left:8px}}.nr{{color:#d0021b;font-weight:700}}.warn{{background:#fff3cd;color:#8a5a00;border-radius:6px;padding:3px 8px;margin-top:4px;font-size:12.5px}}
textarea.bn{{width:100%;box-sizing:border-box;min-height:38px;margin-top:6px;border:1px dashed #bbb;border-radius:6px;padding:6px 8px;font:inherit;font-size:13.5px;background:#fffef6}}textarea.bn.has{{border:2px solid #d97706;background:#fff7e6}}.setnote{{margin-top:10px;padding-top:8px;border-top:2px solid #1d2b44;font-size:13px}}.sv{{font-size:12px;color:#0b6b2f;margin-left:6px}}#bar{{margin-top:6px;font-size:13px}}#bar label{{cursor:pointer}}section.hide{{display:none}}
@media(max-width:600px){{.pics img{{width:120px;height:120px}}}}.amyf{{background:#eef6ff;border:1px solid #9cc3f5;color:#0b3d80;border-radius:6px;padding:5px 9px;margin-top:6px;font-size:13px}}.amyf b{{color:#1c64d1}}.amyf span{{font-weight:600}}.amy{{background:#e8f1fd;border-left:3px solid #1c64d1;color:#123a72;border-radius:6px;padding:5px 9px;margin-top:6px;font-size:13px;white-space:pre-line}}.amy b{{color:#1c64d1}}</style>
<header><h1>程式要改的內容預覽（還沒送出）</h1><p>PChome {n['PChome']} 個：換圖＋前台品名＋紅字＋三行賣點｜MOMO {n['MOMO']} 個：品名＋紅字＋三行重點（紅字＝免運＋附件＋賣點，不寫折扣；290元以下小東西不寫免運；PChome 運費未確認先不寫免運）｜黃色＝新品名寫的附件跟內容物圖對不上，要確認（{warn} 個）｜杰哥說 OK 才送</p><div id=bar>每個賣場和每一組下面都可以打備註，打完自動存，Amy 會一次看 <span id=cnt></span> <label><input type=checkbox id=only> 只看有備註的</label> <label><input type=checkbox id=onlyamy> 只看有 Amy 建議的</label> <span id=acnt></span></div></header><main>{''.join(rows)}</main>
<script>
const K='{K}',DB='{DB}',ROOT='ecImgReview';let T=null;
async function tok(){{if(T&&T.exp>Date.now())return T.t;let d=null;try{{d=JSON.parse(localStorage.getItem('pvTok')||'null')}}catch(e){{}}
 if(d&&d.exp>Date.now()){{T=d;return d.t}}
 if(d&&d.rt){{const r=await fetch('https://securetoken.googleapis.com/v1/token?key='+K,{{method:'POST',headers:{{'Content-Type':'application/x-www-form-urlencoded'}},body:'grant_type=refresh_token&refresh_token='+encodeURIComponent(d.rt)}});if(r.ok){{const j=await r.json();d={{t:j.id_token,rt:j.refresh_token,exp:Date.now()+3000e3}}}}else d=null}}else d=null;
 if(!d){{const r=await fetch('https://identitytoolkit.googleapis.com/v1/accounts:signUp?key='+K,{{method:'POST',headers:{{'Content-Type':'application/json'}},body:'{{"returnSecureToken":true}}'}});const j=await r.json();d={{t:j.idToken,rt:j.refreshToken,exp:Date.now()+3000e3}}}}
 localStorage.setItem('pvTok',JSON.stringify(d));T=d;return d.t}}
const tas=[...document.querySelectorAll('textarea.bn')];
function count(){{const n=tas.filter(t=>t.value.trim()).length;document.getElementById('cnt').textContent=n?('（目前 '+n+' 則）'):'';tas.forEach(t=>t.classList.toggle('has',!!t.value.trim()));filt()}}
function filt(){{const on=document.getElementById('only').checked,oa=document.getElementById('onlyamy').checked;document.querySelectorAll('section').forEach(s=>s.classList.toggle('hide',(on&&![...s.querySelectorAll('textarea.bn')].some(t=>t.value.trim()))||(oa&&!s.querySelector('.amy,.amyf'))))}}
document.getElementById('onlyamy').onchange=filt;
document.getElementById('only').onchange=filt;
async function load(){{const d=await (await fetch(DB+'/'+ROOT+'.json?auth='+await tok())).json()||{{}};let na=0;tas.forEach(t=>{{const v=((d[t.dataset.k]||{{}}).bossNotes||{{}})[t.dataset.l];if(v&&v.t)t.value=v.t;const f=((d[t.dataset.k]||{{}}).amyFinal||{{}})[t.dataset.l];if(f){{const e=document.createElement('div');e.className='amyf';let h='<b>Amy 版（套用建議後）</b>';if(f.name)h+='<div>品名：<span></span></div>';if(f.red)h+='<div>紅字：<span></span></div>';if(f.lines)h+='<div>三行：<span></span></div>';e.innerHTML=h;const sp=e.querySelectorAll('span');let j=0;if(f.name)sp[j++].textContent=f.name;if(f.red)sp[j++].textContent=f.red;if(f.lines)sp[j++].textContent=f.lines.join(' / ');t.before(e);na++}}const a=((d[t.dataset.k]||{{{{}}}}).amyNotes||{{{{}}}})[t.dataset.l];if(a&&a.t){{const e=document.createElement('div');e.className='amy';e.innerHTML='<b>Amy 建議：</b>';e.appendChild(document.createTextNode(a.t));t.before(e);na++}}}});document.getElementById('acnt').textContent=na?('（Amy 建議 '+na+' 則）'):'';count()}}
let tm={{}};
tas.forEach(t=>t.addEventListener('input',()=>{{clearTimeout(tm[t.dataset.k+t.dataset.l]);tm[t.dataset.k+t.dataset.l]=setTimeout(async()=>{{
 const v=t.value.trim();const u=DB+'/'+ROOT+'/'+t.dataset.k+'/bossNotes/'+t.dataset.l+'.json?auth='+await tok();
 const r=await fetch(u,{{method:'PUT',body:JSON.stringify(v?{{t:v,at:new Date().toISOString()}}:null)}});
 let s=t.nextElementSibling;if(!s||!s.classList.contains('sv')){{s=document.createElement('span');s.className='sv';t.after(s)}}s.textContent=r.ok?'已存':'沒存到，請再打一次';s.style.color=r.ok?'#0b6b2f':'#c0392b';count()}},800)}}));
load();
</script></html>"""
open('preview.html','w',encoding='utf8').write(page); print(n,warn,len(rows))
