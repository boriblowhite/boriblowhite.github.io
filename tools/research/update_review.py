"""Replace (or add) the review-audit block of the encrypted /research/ page.

Usage: RESEARCH_PW=... python3 -I update_review.py <research/index.html> <section.html> <blog/index.html> [content_out.html]

Decrypts the page with the password, swaps the text between the two markers for the
given section file (when the markers are absent it goes before the log heading, or at the end of the article),
and rebuilds the page with build.py. Nothing readable is written unless content_out
is given; keep that file out of the repo (content.html is gitignored).
"""
import base64
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build  # noqa: E402

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

START, END = "<!-- review-audit:start -->", "<!-- review-audit:end -->"


def decrypt(page: str, password: str) -> str:
    m = re.search(r'\{"salt":\s*"[^"]+",\s*"iv":\s*"[^"]+",\s*"ct":\s*"[^"]+"\}', page)
    d = {k: base64.b64decode(v) for k, v in json.loads(m.group(0)).items()}
    key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=d["salt"], iterations=build.ITERATIONS).derive(password.encode())
    return AESGCM(key).decrypt(d["iv"], d["ct"], None).decode()


def main(page_path, section_path, blog_path, content_out=None):
    content = decrypt(open(page_path, encoding="utf-8").read(), os.environ["RESEARCH_PW"])
    section = open(section_path, encoding="utf-8").read().strip()
    if START in content and END in content:
        content = content[: content.index(START)] + section + content[content.index(END) + len(END):]
    else:
        i = content.find('<h2 id="log"')  # keep the log last
        i = content.rfind("</article>") if i < 0 else i
        content = content[:i] + section + "\n\n" + content[i:] if i >= 0 else content + "\n" + section + "\n"
    tmp = content_out or page_path + ".content.tmp"
    open(tmp, "w", encoding="utf-8").write(content)
    try:
        build.main(tmp, blog_path, page_path)
    finally:
        if not content_out:
            os.remove(tmp)


if __name__ == "__main__":
    main(*sys.argv[1:5])
