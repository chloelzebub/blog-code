"""Check the notes, or refresh a sibling Quarto site's static modules with --sync SITE."""
import argparse
import re
import shutil
from pathlib import Path

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
mode = parser.add_mutually_exclusive_group()
mode.add_argument("--site", type=Path)
mode.add_argument("--sync", type=Path)
args = parser.parse_args()
notes = root / "notes"
pages = [next(notes.glob(f"m{i}-*.html")) for i in range(15)]
assert len(list(notes.glob("m*-*.html"))) == len(pages)
catalog = (root/"skills/README.md").read_text()
skills = list((root/"skills").glob("*/SKILL.md"))
for file in skills:
    assert f"]({file.parent.name}/SKILL.md)" in catalog, file
    for link in re.findall(r'\]\(([^)]+)\)', file.read_text()):
        if not link.startswith("https://"):
            assert (file.parent/link.split("#")[0]).exists(), (file,link)
for i, page in enumerate(pages):
    html = page.read_text()
    assert f"M{i} · {i+1} of 15" in html
    for neighbor in pages[max(0,i-1):i+2]:
        assert page == neighbor or f'href="{neighbor.name}"' in html, page
    for link in re.findall(r'href="([^"]+)"', html):
        if link.startswith("https://github.com/chloelzebub/blog-code/"):
            assert (root/link.split("/main/")[1]).exists(), (page,link)
        elif not link.startswith(("https://", "$")) and link != "index.html":
            assert (notes/link).exists(), (page,link)
    assert 'class="terms-card apply-skill"' in html
    assert html.count('data-ok="true"') == (0 if i in (1,14) else 1), page
    if i == 1:
        assert html.count("ok: true") == html.count("bet: {") == 5
site = args.site or args.sync
if site:
    index = (site/"notes/index.qmd").read_text()
    manifest = (site/"_quarto.yml").read_text()
    for page in pages:
        assert f'href="{page.name}"' in index, page
    for source in pages + [notes/"inkcanvas.js", notes/"banner.png"]:
        target = site/"notes"/source.name
        assert "notes/"+source.name in manifest, source
        if args.sync and (not target.exists() or source.read_bytes()!=target.read_bytes()):
            shutil.copyfile(source,target)
        assert source.read_bytes() == target.read_bytes(), target
print(f"Checked {len(pages)} modules and {len(skills)} skills.")
