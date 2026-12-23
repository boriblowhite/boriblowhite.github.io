// /blog/math/ 페이지를 만든다. 내용은 math.md만 고치면 된다.
//   cd tools/math && npm install --no-save katex@0.16.11 markdown-it@14 && node build.mjs
// 디자인(CSS, 상단 메뉴, 테마 버튼)은 blog/index.html에서 그대로 가져온다.
// math.md 규칙: 수식은 $$...$$ (한 줄에 단독이면 가운데 정렬), 제목 바로 다음 줄의 {: #id}는 링크용 id.
import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import katex from "katex";
import MarkdownIt from "markdown-it";

const at = (p) => new URL(p, import.meta.url);
const [, front, body] = readFileSync(at("math.md"), "utf8").match(/^---\n([\s\S]*?)\n---\n([\s\S]*)$/);
const meta = Object.fromEntries(front.split("\n").map((l) => l.split(/:\s(.*)/).slice(0, 2)));

const math = [];
const keep = (tex, displayMode) =>
  `MATH${math.push(katex.renderToString(tex.trim(), { displayMode, throwOnError: true })) - 1}END`;
const code = [];
let src = body
  .replace(/^```[\s\S]*?^```$/gm, (m) => `CODE${code.push(m) - 1}END`)
  .replace(/^\$\$([^$]+)\$\$$/gm, (_, t) => keep(t, true))
  .replace(/\$\$([^$]+)\$\$/g, (_, t) => keep(t, false))
  .replace(/CODE(\d+)END/g, (_, i) => code[i]);

let html = new MarkdownIt({ html: true })
  .render(src)
  .replace(/<h2>([^<]*)\n\{: #([\w-]+)\}<\/h2>/g, '<h2 id="$2">$1</h2>')
  .replace(/<h2>([^<]*)<\/h2>\n<p>\{: #([\w-]+)\}<\/p>/g, '<h2 id="$2">$1</h2>')
  .replace(/<p>(MATH\d+END)<\/p>/g, "$1")
  .replace(/MATH(\d+)END/g, (_, i) => math[i]);
if (/\{: #|MATH\d+END|\$\$/.test(html)) throw new Error("변환되지 않은 부분이 남아 있음");

const shell = readFileSync(at("../../blog/index.html"), "utf8");
const css = `
.prose details{border:1px solid var(--line);border-radius:6px;padding:10px 18px;margin:0 0 22px;background:var(--paper)}
.prose summary{cursor:pointer;font-weight:600;color:var(--ink)}
.prose details[open] summary{margin-bottom:12px}
.prose details>:last-child{margin-bottom:6px}
.prose td{vertical-align:middle}
.prose td:first-child{min-width:7.5em}
.prose .katex{font-size:1.08em}
.prose td .katex{white-space:nowrap}
.to-sheet{position:fixed;right:22px;bottom:22px;z-index:45;padding:7px 14px;border:1px solid var(--line);border-radius:999px;background:var(--paper);color:var(--ink-soft);font-size:13px;box-shadow:0 6px 18px -8px rgba(0,0,0,.3)}
.to-sheet:hover{color:var(--accent);border-color:var(--accent);text-decoration:none}
@media print{.to-sheet,.top{display:none}}
</style>`;
const main = `<main><article class="post"><div class="post-meta"><a class="cat" href="/blog/?category=math">수학 공식</a><span>${meta.date.replaceAll("-", ".")}</span></div>
<h1>${meta.title}</h1><p class="desc">${meta.description}</p><hr class="sep">
<div class="prose">
${html}</div>
<a class="back" href="/blog/?category=math">← Blog</a></article></main>
<a class="to-sheet" href="#cheat-sheet">↑ 공식표</a>`;
const page = shell
  .replace(/<title>.*?<\/title>/, () => `<title>${meta.title} · Sungmin Yang</title>`)
  .replace(/(<meta name="description" content=")[^"]*/, (_, a) => a + meta.description)
  .replace(/(<meta property="og:title" content=")[^"]*/, (_, a) => a + meta.title)
  .replace(/(<meta property="og:description" content=")[^"]*/, (_, a) => a + meta.description)
  .replace("</style>", () => css)
  .replace("</head>", '<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css" crossorigin="anonymous">\n</head>')
  .replace(/<main>[\s\S]*<\/main>/, () => main)
  .replace(/<script>\n\(function\(\)\{var q=new URLSearchParams[\s\S]*?<\/script>\n/, "");
mkdirSync(at("../../blog/math/"), { recursive: true });
writeFileSync(at("../../blog/math/index.html"), page);
console.log(`blog/math/index.html: 수식 ${math.length}개`);
