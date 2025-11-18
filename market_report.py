"""
Daily market briefing script generator.

Fetches macro and market news from public RSS feeds, then formats a
15-minute YouTube script outline (in Japanese) covering: conclusion,
introduction, chart talk, four key news items, notable charts, and
momentum tickers.
"""

import argparse
import datetime as dt
import textwrap
from dataclasses import dataclass
from typing import Iterable, List, Sequence

import feedparser
import pytz

JST = pytz.timezone("Asia/Tokyo")


@dataclass
class NewsSource:
    name: str
    url: str


@dataclass
class NewsItem:
    source: str
    title: str
    link: str
    published: dt.datetime | None


NEWS_SOURCES: Sequence[NewsSource] = (
    NewsSource("Reuters Business", "https://feeds.reuters.com/reuters/businessNews"),
    NewsSource("Reuters World", "https://feeds.reuters.com/Reuters/worldNews"),
    NewsSource("Daily Chartbook", "https://www.dailychartbook.com/feed/"),
    NewsSource("Jeff Hirsch Almanac", "https://jeffhirsch.tumblr.com/rss"),
)


def _parse_entry(source: NewsSource, entry: feedparser.util.FeedParserDict) -> NewsItem:
    published = None
    if entry.get("published_parsed"):
        published = dt.datetime.fromtimestamp(
            dt.datetime(*entry.published_parsed[:6]).timestamp(), tz=pytz.UTC
        )
    return NewsItem(source=source.name, title=entry.get("title", ""), link=entry.get("link", ""), published=published)


def fetch_latest_news(sources: Sequence[NewsSource], max_items: int = 4) -> List[NewsItem]:
    collected: List[NewsItem] = []
    for source in sources:
        feed = feedparser.parse(source.url)
        for entry in feed.entries[: max_items * 2]:
            collected.append(_parse_entry(source, entry))
    collected.sort(key=lambda item: item.published or dt.datetime.min.replace(tzinfo=pytz.UTC), reverse=True)
    return collected[:max_items]


def _format_list(title: str, items: Iterable[str]) -> str:
    rendered = "\n".join(f"- {line}" for line in items)
    return f"【{title}】\n{rendered}\n"


def build_note_summary(
    conclusion: str,
    key_news: Sequence[NewsItem],
    spotlight_us: Sequence[str],
    spotlight_jp: Sequence[str],
    momentum_us: Sequence[str],
    momentum_jp: Sequence[str],
) -> str:
    """Build a ~20 line Note-style summary article in Japanese."""

    date_label = dt.datetime.now(tz=JST).strftime("%Y-%m-%d (%a) 5:00 JST")
    news_lines = [f"- {item.source}: {item.title}" for item in key_news]
    while len(news_lines) < 4:
        news_lines.append("- (追加ニュースを取得できませんでした)")

    lines = [
        "note用サマリー (約20行)",
        f"収録日時: {date_label}",
        f"概要: {conclusion}",
        "相場トーン: 米国クローズ後の流れと東京寄り付き前の板を簡潔に整理。",
        "重要ニュース:",
        *news_lines[:4],
        f"チャート注目(米国): {', '.join(spotlight_us) if spotlight_us else '(指定なし)'}",
        f"チャート注目(日本): {', '.join(spotlight_jp) if spotlight_jp else '(指定なし)'}",
        f"モメンタム(米国): {', '.join(momentum_us) if momentum_us else '(指定なし)'}",
        f"モメンタム(日本): {', '.join(momentum_jp) if momentum_jp else '(指定なし)'}",
        "マクロ焦点: FOMC、CPI、雇用統計、ISM/PMI、PCE、GDPの発表スケジュールを確認。",
        "センチメント: CNN Fear & Greed、Isabelnet、Daily Chartbook のトーンを要約。",
        "イベント: FOMC、雇用統計、決算、主要企業イベントの日程チェック。",
        "コモディティ: 原油・天然ガス、金、銅、農作物のトレンドと在庫指標。",
        "為替: DXYとドル/円、リスクオン・リスクオフの反応を簡潔に。",
        "ポジション動向: GS/JPM/DB/Barclays 顧客フロー、CTA・HFエクスポージャーの向き。",
        "季節性・アノマリー: StockTradersAlmanac/Jeff Hirsch のシーズナリティを抜粋。",
        "短期スタンス: 数日〜数週間の売買イメージとリスク管理のメモ。",
        "中期スタンス: 1〜12か月の方向性とメガトレンドへの位置づけ。",
        "結び: 重要カタリスト前後のボラティリティと出来高に注意。",
    ]

    return "\n".join(lines)


def build_script(
    conclusion: str,
    intro: str,
    key_news: Sequence[NewsItem],
    spotlight_us: Sequence[str],
    spotlight_jp: Sequence[str],
    momentum_us: Sequence[str],
    momentum_jp: Sequence[str],
) -> str:
    date_label = dt.datetime.now(tz=JST).strftime("%Y-%m-%d (%a) 5:00 JST")

    news_lines = [f"{item.source}：{item.title} ({item.link})" for item in key_news]
    spotlight_lines = [
        "米国: " + ", ".join(spotlight_us) if spotlight_us else "米国: (指定なし)",
        "日本: " + ", ".join(spotlight_jp) if spotlight_jp else "日本: (指定なし)",
    ]
    momentum_lines = [
        "米国: " + ", ".join(momentum_us) if momentum_us else "米国: (指定なし)",
        "日本: " + ", ".join(momentum_jp) if momentum_jp else "日本: (指定なし)",
    ]

    sections = [
        f"【結論】\n{conclusion}\n",
        f"【導入】\n{intro}\n収録日時: {date_label}\n",
        "【チャート解説】\nTradingView を開きながら主要株価指数・セクター ETF・為替・コモディティを俯瞰。米国クローズ後のギャップと東京寄り付き前の板を確認し、ボラティリティと出来高の変化を押さえる。\n",
        _format_list("重要ニュース 4 本", news_lines if news_lines else ["(取得できませんでした)"]),
        _format_list("気になる銘柄チャート (日米各 2)", spotlight_lines),
        _format_list("トレンド・モメンタム銘柄 (日米各 4)", momentum_lines),
        "【中長期の注目ポイント】\nシラーCAPE、バフェット指数、季節性アノマリー、マネーフロー(M2・MMF)、政策金利(FOMC/日銀)の変化を要約。GS・JPM・DB・Barclays など顧客ポジションや CTA/ヘッジファンドのエクスポージャーを俯瞰し、メガトレンドとの整合性を確認。\n",
        "【まとめ】\n短期(数日〜数週間)と中期(1〜12か月)のスタンスを「強気・中立・弱気」でコメントし、リスク管理と次のカタリスト日程(FOMC、雇用統計、CPI、ISM/PMI、決算)を再確認する。\n",
    ]

    return "\n".join(textwrap.dedent(section).strip() for section in sections)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate a daily market YouTube script outline (Japanese).")
    parser.add_argument("--conclusion", default="米国クローズ後の価格アクションと主要マクロ指標を踏まえたハイライトをまとめます。", help="Top-line takeaway for the day.")
    parser.add_argument("--intro", default="おはようございます。東京5時のマーケットチェックです。米国クローズ後の情報と東京寄り付き前のポイントを整理していきます。", help="Opening line for the script.")
    parser.add_argument("--max-news", type=int, default=4, help="Number of key news headlines to include.")
    parser.add_argument("--spotlight-us", nargs="*", default=["SPY", "QQQ"], help="Two U.S. tickers to highlight with charts.")
    parser.add_argument("--spotlight-jp", nargs="*", default=["7203.T", "9984.T"], help="Two Japan tickers to highlight with charts.")
    parser.add_argument("--momentum-us", nargs="*", default=["NVDA", "MSFT", "AMZN", "META"], help="Four U.S. tickers showing momentum.")
    parser.add_argument("--momentum-jp", nargs="*", default=["8035.T", "6861.T", "6501.T", "5401.T"], help="Four Japan tickers showing momentum.")
    parser.add_argument("--output", help="Path to write the generated script. Prints to stdout if omitted.")
    parser.add_argument("--note-output", help="Optional path to also write a ~20-line Note summary in Japanese.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    news = fetch_latest_news(NEWS_SOURCES, max_items=args.max_news)
    script = build_script(
        conclusion=args.conclusion,
        intro=args.intro,
        key_news=news,
        spotlight_us=args.spotlight_us,
        spotlight_jp=args.spotlight_jp,
        momentum_us=args.momentum_us,
        momentum_jp=args.momentum_jp,
    )
    note_summary = None
    if args.note_output:
        note_summary = build_note_summary(
            conclusion=args.conclusion,
            key_news=news,
            spotlight_us=args.spotlight_us,
            spotlight_jp=args.spotlight_jp,
            momentum_us=args.momentum_us,
            momentum_jp=args.momentum_jp,
        )
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(script)
    else:
        print(script)

    if note_summary and args.note_output:
        with open(args.note_output, "w", encoding="utf-8") as f:
            f.write(note_summary)


if __name__ == "__main__":
    main()
