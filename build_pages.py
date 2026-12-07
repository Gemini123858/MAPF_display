"""Build an index for the standalone trajectory and network pages."""

import argparse
from collections import defaultdict
from html import escape
from pathlib import Path
from shutil import copyfile
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent

INDEX = """<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>MAPF 实验与网络结构</title>
<style>
  :root { color-scheme: dark; font: 16px system-ui, sans-serif; background: #101722; color: #e2e8f0 }
  main { max-width: 1040px; margin: 3rem auto; padding: 0 1rem }
  p { color: #afbed1; line-height: 1.5 }
  ul { padding: 0; list-style: none; margin: 0 }
  .scenes { display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 1rem }
  .scene { border: 1px solid #304057; border-radius: 10px; background: #192435; padding: 1rem }
  h2 { margin: 0 0 .6rem; font-size: 1rem; overflow-wrap: anywhere }
  a { color: #89d4ff; display: inline-block; margin: .2rem 0 }
</style>
</head>
<body>
<main>
  <h1>MAPF 实验与网络结构</h1>
  <nav aria-label="内容"><a href="#runs">轨迹报告</a> · <a href="#networks">网络结构</a></nav>
  <h2 id="networks">网络结构</h2>
  <ul class="scenes">
__NETWORKS__
  </ul>
  <h2 id="runs">轨迹报告</h2>
  <p>共 __SCENE_COUNT__ 个场景，__REPORT_COUNT__ 份报告。打开报告即可回放轨迹、切换方法和查看额外代价事件。</p>
  <ul class="scenes">
__SCENES__
  </ul>
</main>
</body>
</html>
"""


def build(output):
    reports = sorted((ROOT / "runs").glob("*/*/report.html"))
    if not reports:
        raise ValueError("No report.html files found under runs/<scene>/<run>/")
    if output.exists() and any(output.iterdir()):
        raise ValueError(f"Output directory must be empty: {output}")
    output.mkdir(parents=True, exist_ok=True)

    scenes = defaultdict(list)
    for report in reports:
        relative = report.relative_to(ROOT)
        destination = output / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        copyfile(report, destination)
        scene, run = relative.parts[1:3]
        href = escape(quote(relative.as_posix()), quote=True)
        scenes[scene].append(f'<li><a href="{href}">{escape(run)}</a></li>')

    cards = [
        f'    <li class="scene"><h2>{escape(scene)}</h2><ul>{"".join(links)}</ul></li>'
        for scene, links in scenes.items()
    ]
    network_cards = []
    for network in sorted((ROOT / "networks").glob("*.html")):
        relative = network.relative_to(ROOT)
        destination = output / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        copyfile(network, destination)
        href = escape(quote(relative.as_posix()), quote=True)
        label = escape(network.stem.upper())
        network_cards.append(f'    <li class="scene"><a href="{href}">{label}</a></li>')
    page = (INDEX.replace("__SCENE_COUNT__", str(len(scenes)))
            .replace("__REPORT_COUNT__", str(len(reports)))
            .replace("__NETWORKS__", "\n".join(network_cards))
            .replace("__SCENES__", "\n".join(cards)))
    (output / "index.html").write_text(page, encoding="utf-8")
    print(f"Built {len(reports)} reports and {len(network_cards)} network pages at {output / 'index.html'}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "public")
    args = parser.parse_args()
    try:
        build(args.output)
    except (ValueError, OSError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
