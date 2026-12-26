"""cover of version 2: python3 cover2.py PLATE OUT"""
import sys; from pathlib import Path; from playwright.sync_api import sync_playwright
H=Path(__file__).resolve().parent; css=(H/"page.html").read_text(); css=css[css.index("<style>")+7:css.index("</style>")].replace("__REPO__",H.parents[2].as_uri()); svg=(H/"page.html").read_text(); svg=svg[svg.index("<svg"):svg.index("</svg>")+6]
r=H/"cover_run.html"; r.write_text(f'''<meta charset=utf-8><style>{css} #a{{position:absolute;left:0;width:1080px;top:1175px;text-align:center;font:800 112px/1.06 Pop;color:#fff;-webkit-text-stroke-width:22px}}#a b{{color:#ffd23c;font-weight:800;font-size:142px}}</style>{svg}<img id=p src="{Path(sys.argv[1]).resolve().as_uri()}"><div id=a class=o>It took a<br><b>whole life</b><br>to make this.</div>''')
with sync_playwright() as p:
    b=p.chromium.launch(args=["--allow-file-access-from-files"]); g=b.new_page(viewport=dict(width=1080,height=1920)); g.goto(r.as_uri()); g.evaluate("Promise.all([...document.fonts].map(f=>f.load()))"); g.wait_for_timeout(300); g.screenshot(path=sys.argv[2],type="jpeg",quality=94); b.close()
r.unlink()
