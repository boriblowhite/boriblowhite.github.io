"""Build the password-protected /research/ page.

Usage: python3 -I build.py <content.html> <blog_index.html> <out.html>
Password comes from the RESEARCH_PW environment variable.

The content is encrypted with AES-256-GCM using a key from PBKDF2-SHA256.
Only ciphertext goes into the output, so the public repo never holds the plaintext.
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
.gate{max-width:420px;padding:72px 0 40px}
.gate h1{font-family:var(--head);font-weight:500;font-size:40px;margin:0 0 8px}
.gate p{color:var(--muted);margin:0 0 20px}
.gate form{display:flex;gap:8px}
.gate input{flex:1;font:inherit;padding:8px 12px;border:1px solid var(--line);border-radius:6px;background:var(--paper);color:var(--ink)}
.gate button{font:inherit;padding:8px 16px;border:1px solid var(--accent);border-radius:6px;background:var(--accent);color:var(--bg);cursor:pointer}
.gate .err{color:#a3243b;font-size:14px;min-height:22px;margin-top:8px}
.gate label.keep{display:flex;gap:6px;align-items:center;font-size:13.5px;color:var(--muted);margin-top:10px}
.updated{font-size:13px;margin-top:6px!important}
.toc{display:flex;flex-wrap:wrap;gap:6px;padding:0 0 22px;border-bottom:1px solid var(--line)}
.toc a{border:1px solid var(--line);border-radius:999px;padding:2px 12px;font-size:13px;color:var(--ink-soft);background:var(--paper)}
.toc a:hover{border-color:var(--accent);color:var(--accent);text-decoration:none}
.prose{padding-bottom:24px}
.prose h2{scroll-margin-top:84px}
.kw{display:flex;gap:8px;flex-wrap:wrap}
.kw span{font-family:var(--head);font-style:italic;font-size:18px;color:var(--accent);border:1px solid var(--line);border-radius:999px;padding:2px 14px}
.pill{display:inline-block;font-size:12px;font-weight:600;padding:1px 9px;border-radius:999px;white-space:nowrap}
.pill.hot{background:#f6dcdc;color:#8a1f2b}.pill.mid{background:#f3ead6;color:#7a5a12}.pill.open{background:#dcefe2;color:#1f6b3a}
.prose details{border:1px solid var(--line);border-radius:8px;padding:10px 16px;margin:0 0 10px;background:var(--paper)}
.prose details[open]{padding-bottom:4px}
.prose summary{cursor:pointer;font-weight:600;color:var(--ink)}
.prose details>ul,.prose details>p{margin-top:10px}
.checks{list-style:none;padding-left:0!important}
.checks li{margin:6px 0}
.checks label{display:flex;gap:10px;align-items:baseline;cursor:pointer}
.checks input{flex:none;transform:translateY(2px)}
.checks input:checked+*{opacity:.6}
.lock{font:inherit;font-size:13px;background:none;border:1px solid var(--line);border-radius:6px;color:var(--muted);padding:2px 10px;cursor:pointer}
"""

SCRIPT = r"""
<script>
(function(){
var D=__DATA__,IT=__ITER__,KEY='research-pw';
function b(s){return Uint8Array.from(atob(s),function(c){return c.charCodeAt(0)})}
async function dec(pw){
 var k=await crypto.subtle.importKey('raw',new TextEncoder().encode(pw),'PBKDF2',false,['deriveKey']);
 var key=await crypto.subtle.deriveKey({name:'PBKDF2',salt:b(D.salt),iterations:IT,hash:'SHA-256'},k,{name:'AES-GCM',length:256},false,['decrypt']);
 var pt=await crypto.subtle.decrypt({name:'AES-GCM',iv:b(D.iv)},key,b(D.ct));
 return new TextDecoder().decode(pt)}
function checks(){[].forEach.call(document.querySelectorAll('.checks'),function(ul){
 var k='research-checks-'+ul.dataset.key,s={};try{s=JSON.parse(localStorage.getItem(k)||'{}')}catch(e){}
 [].forEach.call(ul.querySelectorAll('input'),function(c,i){c.checked=!!s[i];c.onchange=function(){s[i]=c.checked;try{localStorage.setItem(k,JSON.stringify(s))}catch(e){}}})})}
async function open(pw,keep){
 var html=await dec(pw);var m=document.getElementById('main');m.innerHTML=html;
 if(keep){try{localStorage.setItem(KEY,pw)}catch(e){}}
 checks();document.getElementById('lock').hidden=false;
 if(location.hash){var t=document.getElementById(location.hash.slice(1));if(t)t.scrollIntoView()}}
var f=document.getElementById('gate-form'),err=document.getElementById('gate-err');
f.onsubmit=function(e){e.preventDefault();err.textContent='여는 중...';
 open(document.getElementById('pw').value,document.getElementById('keep').checked).catch(function(){err.textContent='비밀번호가 맞지 않습니다.'})};
document.getElementById('lock').onclick=function(){try{localStorage.removeItem(KEY)}catch(e){}location.reload()};
var saved=null;try{saved=localStorage.getItem(KEY)}catch(e){}
if(saved)open(saved,true).catch(function(){try{localStorage.removeItem(KEY)}catch(e){}});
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
    body = f"""</head>
<body>
<div class="wrap">
<header class="top">
<a class="mono" href="/">Sungmin Yang</a>
<nav><a href="/">Home</a><a href="/blog/">Blog</a><a class="on" href="/research/">Research</a></nav>
<button class="lock" id="lock" hidden title="저장된 비밀번호를 지우고 잠급니다">잠그기</button>
</header>
<main id="main">
<section class="gate">
<h1>Research Compass</h1>
<p>비공개 노트입니다. 비밀번호를 입력하세요.</p>
<form id="gate-form"><input id="pw" type="password" autocomplete="current-password" placeholder="비밀번호" autofocus><button type="submit">열기</button></form>
<label class="keep"><input id="keep" type="checkbox" checked> 이 기기에서 기억하기</label>
<div class="err" id="gate-err"></div>
</section>
</main>
<footer><span>© 2026 Sungmin Yang</span><span>private</span></footer>
</div>
{js}
</body>
</html>
"""
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(head + body)


if __name__ == "__main__":
    main(*sys.argv[1:4])
