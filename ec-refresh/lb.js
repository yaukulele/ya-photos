/* 看大圖（2026-12-04：愛莉反映電腦版點開一張圖後不能左右切換）
   用法：LB.init('.gal img,.vimg', '.card')
     第一個參數＝哪些縮圖點了會開大圖；第二個＝同一組的範圍（同一張卡片裡的圖可以左右切）。
   電腦：← → 切換、Esc 關閉、點左右箭頭；手機：左右滑、點黑底關閉。 */
(function(){
  var css='.lb{position:fixed;inset:0;background:rgba(10,10,10,.92);display:none;z-index:50;user-select:none;-webkit-user-select:none;touch-action:pan-y}'
  +'.lb.on{display:block}'
  +'.lb-stage{position:absolute;inset:48px 0 56px;display:flex;align-items:center;justify-content:center}'
  +'.lb-stage img{max-width:calc(100vw - 140px);max-height:100%;object-fit:contain;box-shadow:0 4px 30px rgba(0,0,0,.5);background:#fff;transition:opacity .15s}'
  +'.lb-btn{position:absolute;top:50%;transform:translateY(-50%);width:56px;height:56px;border-radius:50%;border:0;background:rgba(255,255,255,.14);color:#fff;font-size:30px;line-height:56px;text-align:center;cursor:pointer;padding:0}'
  +'.lb-btn:hover{background:rgba(255,255,255,.3)}.lb-prev{left:14px}.lb-next{right:14px}.lb-btn[disabled]{opacity:.2;cursor:default}'
  +'.lb-top{position:absolute;top:0;left:0;right:0;height:48px;display:flex;align-items:center;justify-content:space-between;padding:0 14px;color:#fff;font:14px/1.4 -apple-system,"PingFang TC","Microsoft JhengHei",sans-serif}'
  +'.lb-close{border:0;background:rgba(255,255,255,.14);color:#fff;width:40px;height:40px;border-radius:50%;font-size:22px;cursor:pointer}.lb-close:hover{background:rgba(255,255,255,.3)}'
  +'.lb-cap{position:absolute;bottom:0;left:0;right:0;height:56px;display:flex;align-items:center;justify-content:center;gap:12px;color:#ddd;font:13px/1.4 -apple-system,"PingFang TC","Microsoft JhengHei",sans-serif;padding:0 12px;text-align:center}'
  +'.lb-cap a{color:#9cc7ff}'
  +'.lb-hint{opacity:.6;font-size:12px}'
  +'@media (max-width:700px){.lb-stage img{max-width:100vw}.lb-btn{width:44px;height:44px;line-height:44px;font-size:24px;background:rgba(0,0,0,.35)}.lb-prev{left:6px}.lb-next{right:6px}.lb-hint{display:none}}';
  var st=document.createElement('style');st.textContent=css;document.head.appendChild(st);
  var el,img,cnt,cap,dl,prev,next,list=[],idx=0;
  function build(){
    el=document.createElement('div');el.className='lb';
    el.innerHTML='<div class="lb-top"><span class="lb-cnt"></span><button class="lb-close" title="關閉（Esc）">×</button></div>'
      +'<div class="lb-stage"><img alt=""></div>'
      +'<button class="lb-btn lb-prev" title="上一張（←）">‹</button><button class="lb-btn lb-next" title="下一張（→）">›</button>'
      +'<div class="lb-cap"><span class="lb-txt"></span><a class="lb-dl" target="_blank" rel="noopener">開原圖</a><span class="lb-hint">← → 切換・Esc 關閉</span></div>';
    document.body.appendChild(el);
    img=el.querySelector('.lb-stage img');img.referrerPolicy='no-referrer';cnt=el.querySelector('.lb-cnt');cap=el.querySelector('.lb-txt');dl=el.querySelector('.lb-dl');
    prev=el.querySelector('.lb-prev');next=el.querySelector('.lb-next');
    prev.onclick=function(e){e.stopPropagation();go(-1)};
    next.onclick=function(e){e.stopPropagation();go(1)};
    el.querySelector('.lb-close').onclick=close;
    // 點黑底關閉；點圖片本身＝下一張
    el.addEventListener('click',function(e){if(e.target===img){go(1);return}if(e.target.closest('.lb-cap,.lb-top'))return;close()});
    var sx=null,sy=0;
    el.addEventListener('touchstart',function(e){if(e.touches.length===1){sx=e.touches[0].clientX;sy=e.touches[0].clientY}},{passive:true});
    el.addEventListener('touchend',function(e){if(sx===null)return;var t=e.changedTouches[0],dx=t.clientX-sx,dy=t.clientY-sy;sx=null;
      if(Math.abs(dx)>40&&Math.abs(dx)>Math.abs(dy)){go(dx<0?1:-1)}},{passive:true});
    document.addEventListener('keydown',function(e){if(!el.classList.contains('on'))return;
      if(e.key==='ArrowRight'){go(1);e.preventDefault()}else if(e.key==='ArrowLeft'){go(-1);e.preventDefault()}else if(e.key==='Escape')close()});
  }
  function caption(t){var f=t.closest('figure'),fc=f&&f.querySelector('figcaption');return ((fc&&fc.textContent)||t.title||t.alt||'').replace(/\s*下載\s*$/,'')}
  function show(){
    var t=list[idx];img.src=t.currentSrc||t.src;dl.href=t.src;
    cnt.textContent=list.length>1?(idx+1)+' / '+list.length:'';cap.textContent=caption(t);
    prev.disabled=idx===0;next.disabled=idx===list.length-1;
    prev.style.display=next.style.display=list.length>1?'':'none';
    [idx-1,idx+1].forEach(function(i){if(list[i]){var p=new Image();p.src=list[i].src}});
  }
  function go(d){var n=idx+d;if(n<0||n>=list.length)return;idx=n;show()}
  function close(){el.classList.remove('on');document.body.style.overflow=''}
  window.LB={init:function(sel,group){
    document.addEventListener('click',function(e){
      var t=e.target.closest&&e.target.closest(sel);if(!t||(el&&el.contains(t)))return;
      e.preventDefault();if(!el)build();
      var scope=(group&&t.closest(group))||document;
      list=Array.prototype.filter.call(scope.querySelectorAll(sel),function(x){return x.src&&x.offsetParent!==null});
      idx=Math.max(0,list.indexOf(t));if(!list.length){list=[t];idx=0}
      show();el.classList.add('on');document.body.style.overflow='hidden';
    });
  }};
})();
