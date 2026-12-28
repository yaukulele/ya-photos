# 2026-12-28 杰哥「改之前我看一下想改怎樣」：程式要改的內容預覽（PChome 換圖＋前台品名、MOMO 品名）
import json,requests,html,re
K='AIzaSyBFIekk-vqXwYlnwBSRqJ6LtIq1vgInOaI';DB='https://order-system-dddca-default-rtdb.firebaseio.com'
t=requests.post(f"https://identitytoolkit.googleapis.com/v1/accounts:signUp?key={K}",json={"returnSecureToken":True}).json()['idToken']
rv=requests.get(f"{DB}/ecImgReview.json",params={'auth':t}).json() or {}
sets=json.load(open('sets.json',encoding='utf8'))['sets']
fk=lambda k:k.replace('.','_').replace('#','_').replace('$','_').replace('/','_').replace('[','_').replace(']','_')
ACC=['琴袋','琴盒','琴椅','耳機','踏板','調音器','配件包','背帶','譜架','保護貼','琴架','腳架','導線','變壓器','移調夾','鼓椅','鼓毯','鼓棒','Pick','pick','彈片','擦琴布','教材','譜']
E=html.escape
def acc_diff(old,new):
    return [a for a in ACC if a in new and a not in old]
rows=[];n={'PChome':0,'MOMO':0};warn=0
for s in sets:
    if s['key'].startswith('範例') or (rv.get(fk(s['key'])) or {}).get('review')!='ok': continue
    imgs=[i['src'] for i in s['images']]
    mains=[i for i in imgs if '_m0' in i]; intro=[i for i in imgs if '_i' in i]
    h=[f"<section><h2>{E(s['brand'])} {E(s['model'])} <small>{len(s['listings'])} 個賣場</small></h2>"]
    for l in s['listings']:
        pf=l['pf']; n[pf]+=1
        nn=l['newName'] if pf=='PChome' else re.sub(r'^【[^】]*】','',l['newName'])
        d=acc_diff(l['name'],l['newName']); warn+=bool(d)
        w=f"<div class=warn>新品名有寫、舊品名沒寫：{E('、'.join(d))}（舊的可能只寫「五大配件」，請確認真的有附）</div>" if d else ""
        if pf=='PChome':
            f1=l.get('first') or (mains[0] if mains else '')
            old=l.get('firstOld') or ''
            what=f"換主圖 {1+max(0,len(mains)-1)} 張（第 1 張用這個賣場專屬的）＋描述圖 {len(intro)} 張＋前台品名"
            pic=f"<div class=pics><figure><img loading=lazy src='{E(old)}'><figcaption>現在</figcaption></figure><span>→</span><figure><img loading=lazy src='{E(f1)}'><figcaption>改成</figcaption></figure></div>"
        else:
            what="只改品名（MOMO 換圖沒有 API，雨停手動換）"; pic=""
        h.append(f"<div class='row {pf}'><div class=hd><b>{pf}</b> <a href='{E(l['url'])}' target=_blank>{E(l['id'])}</a> <span class=what>{what}</span></div>{pic}<div class=nm><div class=o>現在：{E(l['name'])}</div><div class=n>改成：{E(nn)}</div>{w}</div></div>")
    h.append("</section>"); rows.append("".join(h))
page=f"""<!doctype html><html lang=zh-Hant><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><meta name=robots content=noindex><title>程式改圖改名預覽</title>
<style>body{{font-family:-apple-system,"PingFang TC","Microsoft JhengHei",sans-serif;margin:0;background:#f4f2ee;color:#222}}header{{position:sticky;top:0;background:#1d2b44;color:#fff;padding:12px 16px;z-index:2}}header h1{{font-size:17px;margin:0 0 4px}}header p{{margin:0;font-size:13px;opacity:.85}}
main{{max-width:980px;margin:auto;padding:10px}}section{{background:#fff;border-radius:12px;margin:12px 0;padding:12px 14px;box-shadow:0 1px 3px #0001}}h2{{font-size:16px;margin:2px 0 8px}}h2 small{{color:#888;font-weight:400}}
.row{{border-top:1px solid #eee;padding:10px 0}}.hd{{font-size:13px}}.hd b{{display:inline-block;padding:1px 8px;border-radius:9px;color:#fff;background:#c0392b}}.MOMO .hd b{{background:#d6336c}}.PChome .hd b{{background:#e8590c}}.what{{color:#555;margin-left:6px}}
.pics{{display:flex;align-items:center;gap:10px;margin:8px 0}}.pics img{{width:150px;height:150px;object-fit:contain;background:#fafafa;border:1px solid #ddd;border-radius:6px}}figure{{margin:0;text-align:center;font-size:12px;color:#666}}.pics span{{font-size:22px;color:#999}}
.nm{{font-size:13.5px;line-height:1.5}}.o{{color:#888}}.n{{color:#0b6b2f;font-weight:600}}.warn{{background:#fff3cd;color:#8a5a00;border-radius:6px;padding:3px 8px;margin-top:4px;font-size:12.5px}}
@media(max-width:600px){{.pics img{{width:120px;height:120px}}}}</style>
<header><h1>程式要改的內容預覽（還沒送出）</h1><p>PChome {n['PChome']} 個：換圖＋前台品名｜MOMO {n['MOMO']} 個：只改品名｜黃色＝新品名多寫了附件，要確認（{warn} 個）｜杰哥說 OK 才送</p></header><main>{''.join(rows)}</main></html>"""
open('preview.html','w',encoding='utf8').write(page); print(n,warn,len(rows))
