"""Run python3 _essays/build.py after editing the Markdown editions (requires Markdown)."""
import json
from dataclasses import dataclass
from datetime import date
from html import escape
from pathlib import Path
from string import Template

import markdown


SOURCE = Path(__file__).resolve().parent
DEST = SOURCE.parent / "blog"
PUBLIC_BLOG_URL = "https://jacklxc.github.io/XiangciLi/blog"


@dataclass(frozen=True)
class Locale:
    language: str
    label: str
    brand: str
    language_label: str
    column: str
    play: str
    watch: str
    description: str


LOCALES = {
    "zh": Locale(
        "zh-Hans", "中文", "向磁场", "博客语言", "随笔", "播放视频", "在 YouTube 观看",
        "向磁场刊登中文、日文和英文随笔，每种语言都有对应的视频。",
    ),
    "ja": Locale(
        "ja", "日本語", "向磁場", "ブログの言語", "エッセイ", "動画を再生", "YouTube で見る",
        "向磁場では、中国語・日本語・英語でエッセイを掲載しています。各言語の動画もあります。",
    ),
    "en": Locale(
        "en", "English", "Xiangci Field", "Blog language", "Essays", "Play video", "Watch on YouTube",
        "Xiangci Field publishes essays in Chinese, Japanese, and English, with a video edition in each language.",
    ),
}
INDEX_FILES = {"zh": "zh.html", "ja": "ja.html", "en": "index.html"}
MONTHS_EN = ["January", "February", "March", "April", "May", "June",
             "July", "August", "September", "October", "November", "December"]


def date_label(iso: str, code: str) -> str:
    d = date.fromisoformat(iso)
    if code == "en":
        return f"{MONTHS_EN[d.month - 1]} {d.day}, {d.year}"
    return f"{d.year}年{d.month}月{d.day}日"


def template(name):
    return Template((SOURCE / f"{name}.html").read_text(encoding="utf-8"))


def alternate_links(pages):
    return "\n".join(
        f'  <link rel="alternate" hreflang="{LOCALES[code].language}" href="{url}">'
        for code, url in pages.items()
    )


def blog_header(code, home_url, available):
    locale = LOCALES[code]
    options = []
    for other in available:
        language = LOCALES[other].language
        label = LOCALES[other].label
        selected = " selected" if code == other else ""
        options.append(f'        <option value="{language}" lang="{language}"{selected}>{label}</option>')
    return template("header").substitute(
        brand=locale.brand, home_url=home_url, language_label=locale.language_label,
        options="\n".join(options),
    ).rstrip()


def build():
    entries = {code: [] for code in LOCALES}
    article_template = template("article")
    entry_template = template("entry")
    for manifest in sorted(SOURCE.glob("*/editions.json")):
        slug = manifest.parent.name
        editions = json.loads(manifest.read_text(encoding="utf-8"))
        article_links = alternate_links({code: f"{code}.html" for code in editions})
        article_dir = DEST / slug
        article_dir.mkdir(parents=True, exist_ok=True)
        for code, edition in editions.items():
            locale = LOCALES[code]
            source = manifest.with_name(f"{code}.md").read_text(encoding="utf-8")
            heading, body = source.split("\n", 1)
            if not heading.startswith("# "):
                raise ValueError(f"{code}.md needs a title on its first line")
            title = escape(heading[2:])
            summary = escape(edition["summary"])
            date_iso = edition.get("date", "")
            published = date.fromisoformat(date_iso)  # raises if missing/invalid
            label = date_label(date_iso, code)
            home_url = f"../{INDEX_FILES[code]}"
            page = article_template.substitute(
                language=locale.language, code=code, title=title, summary=summary, brand=locale.brand,
                column=locale.column, play=locale.play, watch=locale.watch, video=edition["video"],
                date_iso=date_iso, date_label=label,
                public_dir=f"{PUBLIC_BLOG_URL}/{slug}",
                alternates=article_links, header=blog_header(code, home_url, editions),
                home_url=home_url, body=markdown.markdown(body),
            )
            (article_dir / f"{code}.html").write_text(page, encoding="utf-8")
            entries[code].append((published, slug, entry_template.substitute(
                slug=slug, code=code, title=title, summary=summary,
                date_iso=date_iso, date_label=label,
            ).rstrip()))

    index_template = template("index")
    index_links = alternate_links(INDEX_FILES)
    for code, locale in LOCALES.items():
        page = index_template.substitute(
            language=locale.language, brand=locale.brand, description=locale.description,
            alternates=index_links, header=blog_header(code, INDEX_FILES[code], LOCALES),
            entries="\n".join(html for _, _, html in sorted(entries[code], key=lambda e: (e[0], e[1]), reverse=True)),
        )
        (DEST / INDEX_FILES[code]).write_text(page, encoding="utf-8")


if __name__ == "__main__":
    build()
