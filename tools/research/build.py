"""Build the password-protected /research/ page.

Usage: python3 -I build.py <content.html> <blog_index.html> <out.html>
Password comes from the RESEARCH_PW environment variable.

The content is encrypted with AES-256-GCM using a key from PBKDF2-SHA256.
Only ciphertext goes into the output, so the public repo never holds the plaintext.

Everything in this file (CSS, shell markup, script) is public. Keep page content
out of it: labels that describe the notes belong in content.html, and the script
reads them from the decrypted DOM.
"""
import base64
import os
import re
import sys

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

ITERATIONS = 600_000


def encrypt(plaintext: str, password: str) -> dict:
    salt = os.urandom(16)
    iv = os.urandom(12)
    key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ITERATIONS).derive(password.encode())
    ct = AESGCM(key).encrypt(iv, plaintext.encode(), None)
    b64 = lambda b: base64.b64encode(b).decode()
    return {"salt": b64(salt), "iv": b64(iv), "ct": b64(ct)}


EXTRA_CSS = """
/* ---------- shell ---------- */
html.unlocked .wrap{max-width:1140px}
.top .lock{font:inherit;font-size:13px;background:none;border:1px solid var(--line);border-radius:6px;color:var(--muted);padding:2px 10px;cursor:pointer}
.top .lock:hover{color:var(--accent);border-color:var(--accent)}
#bar{position:fixed;left:0;top:0;height:2px;width:0;background:var(--accent);z-index:60}
#totop{position:fixed;right:22px;bottom:22px;width:40px;height:40px;border-radius:50%;border:1px solid var(--line);background:var(--paper);color:var(--ink-soft);cursor:pointer;opacity:0;pointer-events:none;transition:opacity .2s;box-shadow:0 6px 18px -8px rgba(0,0,0,.3);z-index:45}
#totop.show{opacity:1;pointer-events:auto}
#totop:hover{color:var(--accent);border-color:var(--accent)}
main.pending{visibility:hidden}
button:focus-visible,input:focus-visible,a:focus-visible,summary:focus-visible{outline:2px solid var(--accent);outline-offset:2px;border-radius:4px}

/* ---------- gate ---------- */
.gate{max-width:400px;margin:12vh auto 10vh;padding:36px 32px 30px;border:1px solid var(--line);border-radius:14px;background:var(--paper);text-align:center;box-shadow:0 18px 50px -30px rgba(0,0,0,.35)}
.gate-ic{width:48px;height:48px;border-radius:50%;background:var(--accent-soft);color:var(--accent);display:grid;place-items:center;margin:0 auto 14px}
.gate h1{font-family:var(--head);font-weight:500;font-size:32px;margin:0 0 4px}
.gate p{color:var(--muted);margin:0 0 22px;font-size:14.5px}
.gate form{display:flex;gap:8px}
.pwbox{position:relative;flex:1}
.pwbox input{width:100%;font:inherit;padding:9px 38px 9px 12px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--ink)}
.pwbox .eye{position:absolute;right:4px;top:50%;transform:translateY(-50%);background:none;border:0;color:var(--muted);cursor:pointer;padding:6px 8px}
.gate button[type=submit]{font:inherit;padding:9px 18px;border:1px solid var(--accent);border-radius:8px;background:var(--accent);color:var(--bg);cursor:pointer}
.gate button[type=submit]:hover{background:var(--accent-hover)}
.gate button[disabled]{opacity:.6;cursor:progress}
.gate .err{color:#a3243b;font-size:14px;min-height:22px;margin-top:10px}
.gate label.keep{display:inline-flex;gap:6px;align-items:center;font-size:13.5px;color:var(--muted);margin-top:12px;cursor:pointer}
.gate input[type=checkbox],.checks input{accent-color:var(--accent)}
.gate.bad{animation:shake .35s}
@keyframes shake{25%{transform:translateX(-6px)}75%{transform:translateX(6px)}}

/* ---------- hero ---------- */
.rc-hero{padding:60px 0 40px;border-bottom:1px solid var(--line)}
.rc-hero h1{font-family:var(--head);font-weight:500;font-size:54px;line-height:1.05;margin:0 0 20px;letter-spacing:-.02em}
.rc-lead{font-family:var(--head);font-size:27px;line-height:1.45;color:var(--ink);max-width:28em;margin:0 0 12px;word-break:keep-all;text-wrap:balance}
.rc-lead em{color:var(--accent)}
.rc-sub{color:var(--ink-soft);max-width:64ch;margin:0 0 22px;word-break:keep-all;font-size:16.5px}
.kw{display:flex;gap:8px;flex-wrap:wrap;margin:0}
.kw span{font-family:var(--head);font-style:italic;font-size:18px;color:var(--accent);border:1px solid var(--line);border-radius:999px;padding:2px 14px;background:var(--paper)}
.rc-stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));margin:30px 0 12px;border:1px solid var(--line);border-radius:12px;background:var(--paper);overflow:hidden}
.rc-stats div{padding:14px 18px;box-shadow:1px 0 0 var(--line),0 1px 0 var(--line)}
.rc-stats b{display:block;font-family:var(--head);font-size:30px;font-weight:500;color:var(--ink);line-height:1.15;font-variant-numeric:tabular-nums}
.rc-stats span{font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}
.updated{font-size:13px;color:var(--muted);margin:0}

/* ---------- layout + contents rail ---------- */
.rc-layout{display:grid;grid-template-columns:180px minmax(0,1fr);gap:56px;align-items:start}
.rc-toc{position:sticky;top:64px;padding:40px 0 24px;max-height:calc(100vh - 64px);overflow:auto;font-size:14px;scrollbar-width:thin}
.toc-h{font-size:11.5px;letter-spacing:.12em;text-transform:uppercase;color:var(--muted);margin-bottom:10px}
.rc-toc nav{position:relative;display:flex;flex-direction:column;border-left:1px solid var(--line)}
.rc-toc nav a{display:flex;gap:10px;align-items:baseline;padding:5px 0 5px 14px;margin-left:-1px;border-left:2px solid transparent;color:var(--muted);line-height:1.45}
.rc-toc nav a:hover{color:var(--ink);text-decoration:none}
.rc-toc nav a span{font-size:11px;font-variant-numeric:tabular-nums;opacity:.7}
.rc-toc nav a.on{color:var(--ink);border-left-color:var(--accent);font-weight:600}
.side-stats{margin-top:26px;display:grid;gap:14px}
.sm div{display:flex;justify-content:space-between;font-size:12px;color:var(--muted);margin-bottom:5px}
.sm b{font-weight:600;color:var(--ink-soft);font-variant-numeric:tabular-nums}
.sm i,.meter i{display:block;height:4px;border-radius:9px;background:var(--accent-soft);position:relative;overflow:hidden}
.sm i::after,.meter i::after{content:"";position:absolute;inset:0;width:var(--p,0%);background:var(--accent);border-radius:9px;transition:width .25s}

/* ---------- sections ---------- */
.rc-body .prose{counter-reset:sec;padding-bottom:48px}
.rc-body .prose>h2{counter-increment:sec;font-size:32px;margin:56px 0 16px;padding-top:44px;border-top:1px solid var(--line);scroll-margin-top:0}
.rc-body .prose>h2:first-child{margin-top:0;border-top:0}
.rc-body .prose>h2::before{content:counter(sec,decimal-leading-zero);display:block;font:600 12px/1 'Inter Tight',sans-serif;letter-spacing:.14em;color:var(--accent);margin-bottom:12px}
.lede{color:var(--muted);font-size:15px;margin:-6px 0 20px!important}
.flash{animation:flash2 1.3s ease-out}
@keyframes flash2{0%,30%{box-shadow:0 0 0 3px color-mix(in srgb,var(--accent) 35%,transparent)}100%{box-shadow:0 0 0 3px transparent}}
.duo{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px;margin:0 0 20px}
.card{border:1px solid var(--line);border-radius:12px;background:var(--paper);padding:16px 18px;font-size:15px;line-height:1.7}
.card p{margin:0}
.lab{display:block;font-size:11.5px;font-weight:600;letter-spacing:.1em;text-transform:uppercase;color:var(--accent);margin-bottom:4px}
.card b.big{display:block;font-family:var(--head);font-weight:500;font-size:20px;color:var(--ink);margin-bottom:2px}
.note{border-left:3px solid var(--accent);background:var(--accent-soft);padding:10px 16px;border-radius:0 8px 8px 0;font-size:15px;margin:0 0 20px}
.note p{margin:0}
.layers{display:grid;gap:0;margin:0 0 22px;border-top:1px solid var(--line)}
.layer{display:grid;grid-template-columns:150px 1fr;gap:20px;padding:16px 0;border-bottom:1px solid var(--line)}
.layer>div:first-child b{display:block;font-family:var(--head);font-style:italic;font-weight:500;font-size:22px;color:var(--accent);line-height:1.2}
.layer>div:first-child span{font-size:13px;color:var(--muted)}
.layer p,.layer ul{margin:0}
.pill{display:inline-block;font-size:12px;font-weight:600;padding:1px 9px;border-radius:999px;white-space:nowrap}
.pill.hot{background:#f6dcdc;color:#8a1f2b}.pill.mid{background:#f3ead6;color:#7a5a12}.pill.open{background:#dcefe2;color:#1f6b3a}

/* ---------- bottleneck cards ---------- */
.bn-filter{margin:0 0 16px}
.bn-filter .chip span{font-size:11.5px;opacity:.7}
.bn-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:14px;margin:0 0 8px}
.bn{border:1px solid var(--line);border-top:3px solid var(--lv,var(--line));border-radius:12px;background:var(--paper);padding:14px 18px 12px;display:flex;flex-direction:column;gap:8px;font-size:14.5px;line-height:1.6;scroll-margin-top:12px;transition:box-shadow .15s,transform .15s}
.bn[data-level=hot]{--lv:#c9737b}.bn[data-level=mid]{--lv:#cfae62}.bn[data-level=open]{--lv:#5fae7c}
.bn:hover{box-shadow:0 12px 28px -20px rgba(0,0,0,.45);transform:translateY(-1px)}
.bn[hidden]{display:none}
.bn:has(details[open]){grid-column:1/-1}
.bn-top{display:flex;justify-content:space-between;align-items:center}
.bn-n{font-family:var(--head);font-style:italic;font-size:26px;color:var(--accent);line-height:1}
.prose .bn h3{margin:0;font-size:17px;line-height:1.4}
.bn p{margin:0 0 8px}.bn>p{margin:0}
.prose .bn details{border:0;padding:0;margin:0;background:none}
.prose .bn summary{font-size:13px;color:var(--muted);font-weight:500}
.bn details>*:not(summary){margin-top:8px}
.bn-foot{margin-top:auto;padding-top:6px;font-size:13px}
.prose .bn-foot a{border:0}
.bn-foot a::after{content:" →"}

/* ---------- research questions ---------- */
.rq-list{display:grid;gap:14px;margin:0 0 20px}
.rq{border:1px solid var(--line);border-radius:12px;padding:18px 20px 14px;background:var(--paper);display:grid;grid-template-columns:1fr 1fr;gap:10px 28px;font-size:15px;line-height:1.7}
.rq>h3,.rq>.rq-q,.rq>.rq-tags{grid-column:1/-1}
.prose .rq h3{margin:0;font-family:var(--head);font-weight:500;font-size:21px}
.rq p{margin:0}
.rq-q{color:var(--ink)}
.rq .lab{color:var(--muted)}
.rq-tags{font-size:13px;color:var(--muted);padding-top:8px;border-top:1px solid var(--line)}
.prose .rq-tags a{display:inline-block;border:1px solid var(--line);border-radius:999px;padding:0 10px;margin-left:4px;background:var(--bg)}
.prose .rq-tags a:hover{border-color:var(--accent)}

/* ---------- papers ---------- */
.ptools{position:sticky;top:var(--stick,64px);z-index:30;display:flex;gap:8px;align-items:center;flex-wrap:wrap;padding:10px 0;margin:0 0 10px;background:var(--bg);border-bottom:1px solid var(--line)}
.psearch{flex:1 1 220px;position:relative}
.psearch input{width:100%;font:inherit;font-size:14.5px;padding:7px 40px 7px 34px;border:1px solid var(--line);border-radius:8px;background:var(--paper);color:var(--ink)}
.psearch>i{position:absolute;left:12px;top:50%;transform:translateY(-50%);color:var(--muted);font-size:13px}
.psearch kbd{position:absolute;right:9px;top:50%;transform:translateY(-50%);font:12px ui-monospace,Menlo,monospace;color:var(--muted);border:1px solid var(--line);border-radius:4px;padding:0 6px;background:var(--bg)}
.btn{font:inherit;font-size:13px;padding:7px 12px;border:1px solid var(--line);border-radius:8px;background:var(--paper);color:var(--ink-soft);cursor:pointer}
.btn:hover{border-color:var(--accent);color:var(--accent)}
.pcount{flex-basis:100%;font-size:13px;color:var(--muted)}
.pcount:empty{display:none}
.pz h3{font-size:12px;letter-spacing:.1em;text-transform:uppercase;color:var(--muted);margin:22px 0 10px}
.prose details{border:1px solid var(--line);border-radius:10px;padding:10px 16px;margin:0 0 10px;background:var(--paper)}
.prose summary{cursor:pointer;font-weight:600;color:var(--ink)}
.prose details.pg{padding:0;scroll-margin-top:60px}
.pg summary{display:flex;align-items:center;gap:10px;list-style:none;padding:11px 16px}
.pg summary::-webkit-details-marker{display:none}
.pg summary::before{content:"";width:6px;height:6px;border:solid var(--muted);border-width:0 1.5px 1.5px 0;transform:rotate(-45deg);transition:transform .15s;flex:none}
.pg[open] summary::before{transform:rotate(45deg)}
.pg summary:hover{color:var(--accent)}
.pg-c{margin-left:auto;font-size:12px;font-weight:500;color:var(--muted);font-variant-numeric:tabular-nums;border:1px solid var(--line);border-radius:999px;padding:0 9px;background:var(--bg)}
.prose .pg ul{list-style:none;padding:0 16px 6px;margin:0}
.pg li{padding:9px 0;border-top:1px solid var(--line);margin:0;font-size:15px;line-height:1.95}
.pg li>strong:first-child{display:block;font-size:11.5px;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);font-weight:600;line-height:1.7}
.pp{display:inline-flex;align-items:baseline;gap:6px;max-width:100%;transition:opacity .15s}
.rd{width:15px;height:15px;flex:none;align-self:center;border-radius:50%;border:1.5px solid color-mix(in srgb,var(--muted) 55%,transparent);background:none;cursor:pointer;padding:0;position:relative}
.rd:hover{border-color:var(--accent)}
.pp.read .rd{background:var(--accent);border-color:var(--accent)}
.pp.read .rd::after{content:"";position:absolute;left:4px;top:1.5px;width:3.5px;height:6.5px;border:solid var(--bg);border-width:0 1.5px 1.5px 0;transform:rotate(45deg)}
.prose .pp.read a,.prose a.read{color:var(--muted);border-bottom-color:transparent}
.pz.searching .pp:not(.hit){opacity:.25}
.pz.searching .pp.hit a{background:color-mix(in srgb,#f2cf5b 40%,transparent);border-radius:3px}
.pz.searching .nomatch,.pz.searching h3{display:none}

/* ---------- study, checklists ---------- */
.meter{display:flex;align-items:center;gap:10px;font-size:12.5px;color:var(--muted);margin:0 0 8px;font-variant-numeric:tabular-nums}
.meter i{flex:1}
.prose .checks{list-style:none;padding-left:0;margin-bottom:22px}
.checks li{margin:6px 0;border:1px solid var(--line);border-radius:8px;background:var(--paper);font-size:15px;line-height:1.6}
.checks label{display:flex;gap:10px;align-items:baseline;cursor:pointer;padding:9px 14px}
.checks input{flex:none;transform:translateY(2px)}
.checks li:hover{border-color:color-mix(in srgb,var(--accent) 40%,var(--line))}
.checks label:has(input:checked){color:var(--muted);text-decoration:line-through;text-decoration-color:color-mix(in srgb,var(--muted) 50%,transparent)}
.checks .tag{flex:none}
.res{display:grid;gap:0;margin:0 0 22px;border-top:1px solid var(--line)}
.res>div{display:grid;grid-template-columns:200px 1fr;gap:6px 20px;padding:14px 0;border-bottom:1px solid var(--line);font-size:15px;line-height:1.7}
.res b{color:var(--ink);font-weight:600}
.res small{display:block;font-size:13.5px;color:var(--muted);line-height:1.5}

/* ---------- keywords, people, log ---------- */
.kwgrid{display:grid;grid-template-columns:110px 1fr;gap:10px 18px;align-items:baseline;margin:0 0 24px}
.kwgrid dt{font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}
.kwgrid dd{margin:0}
.tag{display:inline-block;border:1px solid var(--line);border-radius:999px;padding:0 11px;font-size:13px;line-height:1.8;margin:2px 4px 2px 0;background:var(--paper);color:var(--ink-soft);text-decoration:none}
.tag.pri{border-color:var(--accent);color:var(--accent);font-weight:600}
.people{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:10px;margin:0 0 22px}
.people div{border:1px solid var(--line);border-radius:10px;background:var(--paper);padding:10px 14px;font-size:14px;line-height:1.5}
.people b{display:block;color:var(--ink)}
.people span{color:var(--muted);font-size:13px}
.log{list-style:none;padding:0!important;margin:0 0 22px;border-left:1px solid var(--line)}
.log li{position:relative;padding:0 0 18px 22px;margin:0;font-size:15px}
.log li::before{content:"";position:absolute;left:-4.5px;top:10px;width:8px;height:8px;border-radius:50%;background:var(--accent)}
.log time{display:block;font-size:13px;color:var(--muted);font-variant-numeric:tabular-nums}

/* ---------- small screens ---------- */
@media (max-width:1000px){
.rc-layout{display:block}
.rc-toc{top:var(--hh,64px);z-index:40;padding:0;margin:0 -28px;max-height:none;overflow:visible;border-bottom:1px solid var(--line);background:color-mix(in srgb,var(--bg) 92%,transparent);-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px)}
.toc-h,.side-stats{display:none}
.rc-toc nav{flex-direction:row;overflow-x:auto;border:0;padding:8px 28px;gap:6px;scrollbar-width:none}
.rc-toc nav::-webkit-scrollbar{display:none}
.rc-toc nav a{white-space:nowrap;border:1px solid var(--line);border-radius:999px;padding:1px 12px;margin:0;font-size:13px;background:var(--paper)}
.rc-toc nav a.on{background:var(--accent);border-color:var(--accent);color:var(--bg);font-weight:500}
.rc-toc nav a span{display:none}
.rc-body .prose>h2,.bn,.prose details.pg{scroll-margin-top:50px}
.rc-body .prose>h2:first-child{padding-top:36px}
}
@media (max-width:760px){
.rc-hero{padding:36px 0 28px}.rc-hero h1{font-size:40px}.rc-lead{font-size:22px}
.rc-body .prose>h2{font-size:27px;margin-top:40px;padding-top:32px}
.layer,.res>div{grid-template-columns:1fr;gap:6px}
.rq{grid-template-columns:1fr}
.kwgrid{grid-template-columns:1fr;gap:2px}.kwgrid dd{margin-bottom:10px}
.psearch{flex-basis:100%}.ptools .btn{flex:1}
.gate{margin:6vh auto;padding:28px 20px}
}
@media (max-width:480px){.rc-toc{margin:0 -16px}.rc-toc nav{padding:8px 16px}}
@media (prefers-reduced-motion:reduce){.flash,.gate.bad{animation:none}.bn:hover{transform:none}}
@media print{.top,.rc-toc,.ptools,#totop,#bar,.rd{display:none!important}.rc-layout{display:block}.prose details>*{display:block!important}}
"""

BODY = """</head>
<body>
<div id="bar"></div>
<div class="wrap">
<header class="top">
<a class="mono" href="/">Sungmin Yang</a>
<nav><a href="/">Home</a><a href="/blog/">Blog</a><a class="on" href="/research/">Research</a></nav>
<button class="theme" id="theme" aria-label="Toggle coffee theme" title="Toggle coffee theme"><i class="fa-solid fa-mug-hot"></i></button>
<button class="lock" id="lock" hidden title="저장된 비밀번호를 지우고 잠급니다"><i class="fa-solid fa-lock"></i> 잠그기</button>
</header>
<main id="main">
<section class="gate" id="gate">
<div class="gate-ic"><i class="fa-solid fa-lock"></i></div>
<h1>Research Compass</h1>
<p>비공개 노트입니다. 비밀번호를 입력하세요.</p>
<form id="gate-form"><div class="pwbox"><input id="pw" type="password" autocomplete="current-password" placeholder="비밀번호" aria-label="비밀번호" autofocus><button type="button" class="eye" id="eye" aria-label="비밀번호 보기" title="비밀번호 보기"><i class="fa-regular fa-eye"></i></button></div><button type="submit" id="go">열기</button></form>
<label class="keep"><input id="keep" type="checkbox" checked> 이 기기에서 기억하기</label>
<div class="err" id="gate-err" role="alert"></div>
</section>
</main>
<footer><span>© 2026 Sungmin Yang</span><span>private</span></footer>
</div>
<button id="totop" aria-label="맨 위로" title="맨 위로"><i class="fa-solid fa-arrow-up"></i></button>
__JS__
</body>
</html>
"""

SCRIPT = r"""
<script>
(function(){
var D=__DATA__,IT=__ITER__,KEY='research-pw',R=document.documentElement;
function $(s,r){return (r||document).querySelector(s)}
function $$(s,r){return [].slice.call((r||document).querySelectorAll(s))}
function el(t,c,h){var e=document.createElement(t);if(c)e.className=c;if(h!=null)e.innerHTML=h;return e}
function esc(s){return s.replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
var ls={get:function(k,d){try{var v=JSON.parse(localStorage.getItem(k));return v==null?d:v}catch(e){return d}},
 set:function(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}}};

/* theme toggle + header height (the contents bar and paper toolbar stick below it) */
var tb=$('#theme');
function icon(){tb.innerHTML=R.dataset.theme==='dark'?'<i class="fa-solid fa-sun"></i>':'<i class="fa-solid fa-mug-hot"></i>'}
icon();tb.onclick=function(){R.dataset.theme=R.dataset.theme==='dark'?'light':'dark';try{localStorage.setItem('theme',R.dataset.theme)}catch(e){}icon()};
function sizes(){var h=$('.top').offsetHeight,t=$('.rc-toc'),bar=t&&getComputedStyle(t).overflowY==='visible'?t.offsetHeight:0;
 R.style.setProperty('--hh',h+'px');R.style.setProperty('--stick',(h+bar)+'px')}
sizes();addEventListener('resize',sizes);

function b(s){return Uint8Array.from(atob(s),function(c){return c.charCodeAt(0)})}
async function dec(pw){
 var k=await crypto.subtle.importKey('raw',new TextEncoder().encode(pw),'PBKDF2',false,['deriveKey']);
 var key=await crypto.subtle.deriveKey({name:'PBKDF2',salt:b(D.salt),iterations:IT,hash:'SHA-256'},k,{name:'AES-GCM',length:256},false,['decrypt']);
 var pt=await crypto.subtle.decrypt({name:'AES-GCM',iv:b(D.iv)},key,b(D.ct));
 return new TextDecoder().decode(pt)}

/* Everything below runs on the decrypted DOM. It reads labels from the content and holds none itself. */
function enhance(){
 var main=$('#main'),art=$('.prose',main);if(!art)return;
 R.classList.add('unlocked');
 $$('a[href^="http"]',main).forEach(function(a){a.target='_blank';a.rel='noopener'});

 /* layout: contents rail built from the h2 headings */
 var lay=el('div','rc-layout'),side=el('aside','rc-toc'),body=el('div','rc-body');
 art.parentNode.insertBefore(lay,art);body.appendChild(art);lay.appendChild(side);lay.appendChild(body);
 var hs=$$('h2[id]',art);
 side.innerHTML='<div class="toc-h">Contents</div><nav aria-label="Contents">'+hs.map(function(h,i){
  return '<a href="#'+h.id+'"><span>'+(i<9?'0':'')+(i+1)+'</span>'+esc(h.dataset.toc||h.textContent)+'</a>'}).join('')+
  '</nav><div class="side-stats"><div class="sm" data-m="read"><div><span>Papers read</span><b></b></div><i></i></div>'+
  '<div class="sm" data-m="todo"><div><span>Checklist</span><b></b></div><i></i></div></div>';
 var links=$$('nav a',side),nav=$('nav',side);
 sizes();

 /* papers: read marks, per-group counts */
 var read=ls.get('research-read',{}),groups=$$('details.pg',main),pz=$('.pz',main);
 groups.forEach(function(g){
  $$('a[href^="http"]',g).forEach(function(a){var s=el('span','pp'),r=el('button','rd');r.type='button';r.title='읽음 표시';
   a.parentNode.insertBefore(s,a);s.appendChild(r);s.appendChild(a);
   r.onclick=function(){if(read[a.href])delete read[a.href];else read[a.href]=1;ls.set('research-read',read);paint()}});
  $('summary',g).appendChild(el('span','pg-c'))});
 function uniq(){var s={};groups.forEach(function(g){$$('.pp a',g).forEach(function(a){s[a.href]=1})});return Object.keys(s)}
 function meter(m,a,n){$('b',m).textContent=a+'/'+n;$('i',m).style.setProperty('--p',(n?a/n*100:0)+'%')}
 function stats(){var u=uniq(),r=u.filter(function(h){return read[h]}).length,cs=$$('.checks input',main),d=cs.filter(function(c){return c.checked}).length;
  var v={bn:$$('.bn',main).length,rq:$$('.rq',main).length,papers:u.length,read:r+'/'+u.length,todo:d+'/'+cs.length};
  $$('[data-stat]',main).forEach(function(e){e.textContent=v[e.dataset.stat]});
  meter($('[data-m=read]',side),r,u.length);meter($('[data-m=todo]',side),d,cs.length)}
 function paint(){
  $$('a[href^="http"]',main).forEach(function(a){a.classList.toggle('read',!!read[a.href])});
  $$('.pp',main).forEach(function(s){var on=!!read[$('a',s).href];s.classList.toggle('read',on);$('.rd',s).setAttribute('aria-pressed',on)});
  groups.forEach(function(g){var as=$$('.pp a',g);$('.pg-c',g).textContent=as.filter(function(a){return read[a.href]}).length+'/'+as.length});
  stats()}

 /* papers: remember which groups are open */
 var was=null,op=ls.get('research-open',null);
 if(op)groups.forEach(function(g){g.open=!!op[g.id]});
 groups.forEach(function(g){g.addEventListener('toggle',function(){if(was)return;var o={};groups.forEach(function(x){if(x.open)o[x.id]=1});ls.set('research-open',o)})});

 /* papers: search */
 var q=$('#psearch'),pc=$('.pcount',main);
 function search(){var v=q.value.trim().toLowerCase();
  if(v&&!was)was=groups.map(function(g){return g.open});
  pz.classList.toggle('searching',!!v);
  if(!v){$$('.hit,.nomatch',pz).forEach(function(e){e.classList.remove('hit','nomatch')});pc.textContent='';
   if(was){var w=was;groups.forEach(function(g,i){g.open=w[i]});setTimeout(function(){was=null},0)}return}
  var hits=0;
  groups.forEach(function(g){var gm=$('summary',g).firstChild.textContent.toLowerCase().indexOf(v)>=0,gh=0;
   $$('li',g).forEach(function(li){var pps=$$('.pp',li),lm=gm||li.textContent.toLowerCase().indexOf(v)>=0,ph=0;
    pps.forEach(function(p){var t=p.textContent;for(var n=p.nextSibling;n&&!(n.classList&&n.classList.contains('pp'));n=n.nextSibling)t+=n.textContent;
     var m=t.toLowerCase().indexOf(v)>=0;p.classList.toggle('hit',m);if(m)ph++});
    if(lm&&!ph){pps.forEach(function(p){p.classList.add('hit')});ph=pps.length}
    li.classList.toggle('nomatch',!lm);if(lm)gh+=ph});
   g.classList.toggle('nomatch',!gh);if(gh)g.open=true;hits+=gh});
  pc.textContent=hits?hits+'편 일치':'일치하는 논문이 없습니다'}
 if(q){q.addEventListener('input',search);
  q.addEventListener('keydown',function(e){if(e.key==='Escape'){q.value='';search();q.blur()}});
  addEventListener('keydown',function(e){if(e.key==='/'&&!e.metaKey&&!e.ctrlKey&&!/^(INPUT|TEXTAREA)$/.test(document.activeElement.tagName)){e.preventDefault();q.focus();q.scrollIntoView({block:'center'})}})}
 $$('[data-act]',main).forEach(function(bt){bt.onclick=function(){var o=bt.dataset.act==='open';groups.forEach(function(g){if(!g.classList.contains('nomatch'))g.open=o})}});

 /* bottleneck cards: level filter, paper counts */
 var chips=$$('.bn-filter .chip',main),cards=$$('.bn',main);
 chips.forEach(function(c){var v=c.dataset.level;
  c.appendChild(el('span','',' '+cards.filter(function(x){return !v||x.dataset.level===v}).length));
  c.onclick=function(){chips.forEach(function(x){x.classList.toggle('on',x===c);x.setAttribute('aria-pressed',x===c)});
   cards.forEach(function(x){x.hidden=!!v&&x.dataset.level!==v})}});
 $$('.bn-foot a',main).forEach(function(a){var g=document.getElementById(a.getAttribute('href').slice(1)),n=$('.n',a);if(g&&n)n.textContent=$$('.pp',g).length});

 /* checklists: saved per browser, with progress */
 $$('.checks',main).forEach(function(ul){var k='research-checks-'+ul.dataset.key,s=ls.get(k,{}),cs=$$('input',ul),m=el('div','meter','<i></i><span></span>');
  ul.parentNode.insertBefore(m,ul);
  function up(){var d=cs.filter(function(c){return c.checked}).length;$('span',m).textContent=d+'/'+cs.length;$('i',m).style.setProperty('--p',(cs.length?d/cs.length*100:0)+'%')}
  cs.forEach(function(c,i){c.checked=!!s[i];c.onchange=function(){s[i]=c.checked;ls.set(k,s);up();stats()}});up()});

 /* in-page links: open whatever the target sits in, then scroll and flash it */
 function reveal(id,push){var t=id&&document.getElementById(id);if(!t||!main.contains(t))return false;
  if(t.hidden&&chips[0])chips[0].click();
  if(pz&&q&&q.value&&pz.contains(t)){q.value='';search()}
  for(var p=t;p&&p!==main;p=p.parentNode)if(p.tagName==='DETAILS')p.open=true;
  t.scrollIntoView();t.classList.remove('flash');void t.offsetWidth;t.classList.add('flash');
  if(push)history.pushState(null,'','#'+id);return true}
 main.addEventListener('click',function(e){var a=e.target.closest('a[href^="#"]');if(a&&reveal(a.getAttribute('href').slice(1),true))e.preventDefault()});
 addEventListener('hashchange',function(){reveal(location.hash.slice(1))});

 /* scroll: progress bar, current section, back to top */
 var bar=$('#bar'),top=$('#totop'),tick=false,cur=-1;
 function onScroll(){tick=false;var y=scrollY,max=R.scrollHeight-innerHeight;
  bar.style.width=(max>0?Math.min(100,y/max*100):0)+'%';top.classList.toggle('show',y>700);
  var line=(parseFloat(getComputedStyle(R).getPropertyValue('--stick'))||64)+90,n=0;
  for(var i=0;i<hs.length;i++)if(hs[i].getBoundingClientRect().top<=line)n=i;
  if(n!==cur&&links.length){cur=n;links.forEach(function(a,i){a.classList.toggle('on',i===n);if(i===n)a.setAttribute('aria-current','true');else a.removeAttribute('aria-current')});
   if(nav.scrollWidth>nav.clientWidth)nav.scrollTo({left:links[n].offsetLeft-nav.clientWidth/2+links[n].offsetWidth/2})}}
 addEventListener('scroll',function(){if(!tick){tick=true;requestAnimationFrame(onScroll)}},{passive:true});
 top.onclick=function(){scrollTo({top:0})};

 paint();onScroll();
 if(location.hash)reveal(location.hash.slice(1));
}

async function open(pw,keep){
 var html=await dec(pw);$('#main').innerHTML=html;
 if(keep){try{localStorage.setItem(KEY,pw)}catch(e){}}
 $('#lock').hidden=false;
 try{enhance()}catch(e){console.error(e)}}

var main=$('#main'),gate=$('#gate'),f=$('#gate-form'),err=$('#gate-err'),go=$('#go'),pwi=$('#pw');
$('#eye').onclick=function(){var s=pwi.type==='password';pwi.type=s?'text':'password';this.innerHTML=s?'<i class="fa-regular fa-eye-slash"></i>':'<i class="fa-regular fa-eye"></i>'};
f.onsubmit=function(e){e.preventDefault();if(go.disabled)return;err.textContent='';go.disabled=true;go.textContent='여는 중…';
 open(pwi.value,$('#keep').checked).catch(function(){go.disabled=false;go.textContent='열기';err.textContent='비밀번호가 맞지 않습니다.';
  gate.classList.remove('bad');void gate.offsetWidth;gate.classList.add('bad');pwi.select()})};
$('#lock').onclick=function(){try{localStorage.removeItem(KEY)}catch(e){}location.reload()};
var saved=null;try{saved=localStorage.getItem(KEY)}catch(e){}
if(saved){main.classList.add('pending');
 open(saved,true).catch(function(){try{localStorage.removeItem(KEY)}catch(e){}}).then(function(){main.classList.remove('pending')})}
})();
</script>
"""


def main(content_path, blog_path, out_path):
    password = os.environ["RESEARCH_PW"]
    content = open(content_path, encoding="utf-8").read()
    blog = open(blog_path, encoding="utf-8").read()
    head = blog[: blog.index("</head>")]
    head = re.sub(r"<title>.*?</title>", "<title>Research Compass</title>", head, flags=re.S)
    head = re.sub(r'<meta name="description"[^>]*>', '<meta name="robots" content="noindex,nofollow">', head)
    head = re.sub(r'<meta property="og:[^>]*>\n?', "", head)
    head = re.sub(r'<link rel="alternate"[^>]*>', "", head)
    head = re.sub(r'<script data-goatcounter[^<]*</script>', "", head)
    head = head.replace("</style>", EXTRA_CSS + "</style>")
    data = encrypt(content, password)
    js = SCRIPT.replace("__DATA__", repr(data).replace("'", '"')).replace("__ITER__", str(ITERATIONS))
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(head + BODY.replace("__JS__", js))


if __name__ == "__main__":
    main(*sys.argv[1:4])
