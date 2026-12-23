"""Build the password-protected /math/ page.

Usage: python3 -I build.py <content.html> <blog_index.html> <research_index.html> <out.html>
Password comes from the RESEARCH_PW environment variable (the same one as /research/).

Same scheme as tools/research/build.py: AES-256-GCM, key from PBKDF2-SHA256.
Only ciphertext goes into the output. Everything in this file is public, so page
content and its styling stay in content.html (which is never committed).

The password is checked against <research_index.html> first, so a typo cannot
produce a page that opens with a different password than /research/.
"""
import base64
import importlib.util
import json
import os
import re
import sys
from pathlib import Path

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

_spec = importlib.util.spec_from_file_location("research_build", Path(__file__).resolve().parent.parent / "research" / "build.py")
rb = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rb)

# shell + gate styles only (the rest of the research CSS is for that page's layout)
_css = rb.EXTRA_CSS
SHELL_CSS = _css[_css.index("/* ---------- shell"):_css.index("/* ---------- hero")]

BODY = """<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css" crossorigin="anonymous">
</head>
<body>
<div class="wrap">
<header class="top">
<a class="mono" href="/">Sungmin Yang</a>
<nav><a href="/">Home</a><a href="/blog/">Blog</a><a href="/research/">Research</a><a class="on" href="/math/">Math</a></nav>
<button class="theme" id="theme" aria-label="Toggle coffee theme" title="Toggle coffee theme"><i class="fa-solid fa-mug-hot"></i></button>
<button class="lock" id="lock" hidden title="저장된 비밀번호를 지우고 잠급니다"><i class="fa-solid fa-lock"></i> 잠그기</button>
</header>
<main id="main">
<section class="gate" id="gate">
<div class="gate-ic"><i class="fa-solid fa-lock"></i></div>
<h1>Math</h1>
<p>비공개 노트입니다. 비밀번호를 입력하세요.</p>
<form id="gate-form"><div class="pwbox"><input id="pw" type="password" autocomplete="current-password" placeholder="비밀번호" aria-label="비밀번호" autofocus><button type="button" class="eye" id="eye" aria-label="비밀번호 보기" title="비밀번호 보기"><i class="fa-regular fa-eye"></i></button></div><button type="submit" id="go">열기</button></form>
<label class="keep"><input id="keep" type="checkbox" checked> 이 기기에서 기억하기</label>
<div class="err" id="gate-err" role="alert"></div>
</section>
</main>
<footer><span>© 2026 Sungmin Yang</span><span>private</span></footer>
</div>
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
var tb=$('#theme');
function icon(){tb.innerHTML=R.dataset.theme==='dark'?'<i class="fa-solid fa-sun"></i>':'<i class="fa-solid fa-mug-hot"></i>'}
icon();tb.onclick=function(){R.dataset.theme=R.dataset.theme==='dark'?'light':'dark';try{localStorage.setItem('theme',R.dataset.theme)}catch(e){}icon()};

function b(s){return Uint8Array.from(atob(s),function(c){return c.charCodeAt(0)})}
async function dec(pw){
 var k=await crypto.subtle.importKey('raw',new TextEncoder().encode(pw),'PBKDF2',false,['deriveKey']);
 var key=await crypto.subtle.deriveKey({name:'PBKDF2',salt:b(D.salt),iterations:IT,hash:'SHA-256'},k,{name:'AES-GCM',length:256},false,['decrypt']);
 var pt=await crypto.subtle.decrypt({name:'AES-GCM',iv:b(D.iv)},key,b(D.ct));
 return new TextDecoder().decode(pt)}

/* Runs on the decrypted DOM: external links, contents highlight, jump to #section. */
function enhance(){
 var main=$('#main');
 $$('a[href^="http"]',main).forEach(function(a){a.target='_blank';a.rel='noopener'});
 var ls=$$('.toc a',main),hs=ls.map(function(a){return document.getElementById(a.hash.slice(1))});
 function u(){var k=0;hs.forEach(function(h,i){if(h&&h.getBoundingClientRect().top<=140)k=i});ls.forEach(function(a,i){a.classList.toggle('on',i===k)})}
 addEventListener('scroll',u,{passive:true});u();
 if(location.hash){var t=document.getElementById(decodeURIComponent(location.hash.slice(1)));if(t)t.scrollIntoView()}}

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
 open(saved,true).catch(function(){}).then(function(){main.classList.remove('pending')})}
})();
</script>
"""


def check_password(research_path, password):
    """Refuse a password that does not open /research/."""
    page = open(research_path, encoding="utf-8").read()
    m = re.search(r"var D=(\{[^}]*\}),IT=(\d+)", page)
    if not m:
        sys.exit(f"{research_path}: 암호문을 찾지 못했습니다.")
    d = {k: base64.b64decode(v) for k, v in json.loads(m.group(1)).items()}
    key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=d["salt"], iterations=int(m.group(2))).derive(password.encode())
    try:
        AESGCM(key).decrypt(d["iv"], d["ct"], None)
    except Exception:
        sys.exit("비밀번호가 /research/ 의 비밀번호와 다릅니다. 아무것도 쓰지 않았습니다.")


def main(content_path, blog_path, research_path, out_path):
    password = os.environ["RESEARCH_PW"]
    if research_path != "-":
        check_password(research_path, password)
    content = open(content_path, encoding="utf-8").read()
    blog = open(blog_path, encoding="utf-8").read()
    head = blog[: blog.index("</head>")]
    head = re.sub(r"<title>.*?</title>", "<title>Math</title>", head, flags=re.S)
    head = re.sub(r'<meta name="description"[^>]*>', '<meta name="robots" content="noindex,nofollow">', head)
    head = re.sub(r'<meta property="og:[^>]*>\n?', "", head)
    head = re.sub(r'<link rel="alternate"[^>]*>', "", head)
    head = re.sub(r'<script data-goatcounter[^<]*</script>', "", head)
    head = head.replace("</style>", SHELL_CSS + "</style>")
    data = rb.encrypt(content, password)
    js = SCRIPT.replace("__DATA__", repr(data).replace("'", '"')).replace("__ITER__", str(rb.ITERATIONS))
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(head + BODY.replace("__JS__", js))
    print(f"{out_path}: 암호화 완료 ({len(data['ct']) // 1024} KB)")


if __name__ == "__main__":
    main(*sys.argv[1:5])
