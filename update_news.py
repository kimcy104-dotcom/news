import datetime
import json
import os
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

# 카테고리별 구글 뉴스 검색어
CATEGORIES = {
    "fashion": "패션 트렌드 OR 브랜드 OR 셀럽 패션",
    "economy": "한국 경제 OR 금리 OR 증시",
    "politics": "한국 정치 OR 국회 OR 정부",
    "society": "사회 이슈 OR 생활",
    "marketing": "마케팅 캠페인 OR 브랜딩",
}

GEMINI_API_KEY = os.environ["GEMINI_API_KEY"].strip()


def pick_available_model() -> str:
    url = f"https://generativelanguage.googleapis.com/v1beta/models?key={GEMINI_API_KEY}"
    req = urllib.request.Request(url, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"모델 목록 조회 실패 HTTP {e.code}: {err_body}")

    supported = [
        m["name"].replace("models/", "")
        for m in data.get("models", [])
        if "generateContent" in m.get("supportedGenerationMethods", [])
        and "embedding" not in m["name"].lower()
        and "tts" not in m["name"].lower()
        and "image" not in m["name"].lower()
    ]
    if not supported:
        raise RuntimeError(f"사용 가능한 모델이 없습니다: {data}")

    # flash -> hydrogen -> pro 순으로 우선 선택
    for keyword in ("flash", "hydrogen", "pro"):
        for name in supported:
            if keyword in name.lower():
                print(f"[자동 선택된 모델]: {name}")
                return name

    print(f"[자동 선택된 모델]: {supported[0]}")
    return supported[0]


def fetch_rss(query: str, limit: int = 8) -> list[dict]:
    encoded = urllib.parse.quote(query)
    url = f"https://news.google.com/rss/search?q={encoded}&hl=ko&gl=KR&ceid=KR:ko"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        xml_data = resp.read()

    root = ET.fromstring(xml_data)
    items = []
    for item in root.findall("./channel/item")[:limit]:
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        pub_date = (item.findtext("pubDate") or "").strip()
        source_el = item.find("source")
        source = (source_el.text or "").strip() if source_el is not None else ""

        if source and title.endswith(f" - {source}"):
            title = title[: -(len(source) + 3)].strip()

        date_str = datetime.date.today().isoformat()
        if pub_date:
            try:
                dt = datetime.datetime.strptime(pub_date, "%a, %d %b %Y %H:%M:%S %Z")
                date_str = dt.strftime("%Y-%m-%d")
            except ValueError:
                pass

        items.append({
            "title": title,
            "source": source,
            "date": date_str,
            "url": link,
        })
    return items


def summarize_with_gemini(model: str, cat_key: str, articles: list[dict], today: str) -> dict:
    if cat_key == "fashion":
        extra_rule = '- celebs: 기사에서 언급된 화제 셀럽 이름 3~6명 (없으면 [])\n- blogs: []'
        extra_schema = '  "celebs": ["셀럽1", "셀럽2"],\n  "blogs": [],\n'
    else:
        extra_rule = '- overview: 오늘 뉴스 전체 총평 1~2문장 (60자 이내)'
        extra_schema = '  "overview": "...",\n'

    prompt = f"""
너는 뉴스 사이트 "what's in my tray!"의 편집자야.
아래는 오늘({today}) 수집된 '{cat_key}' 카테고리의 실제 기사 목록이야.
반드시 아래 기사 내용만 근거로 해서 JSON 형식으로만 답해 줘. 다른 설명이나 마크다운 코드 블록은 붙이지 마.

[규칙]
- keywords: 핵심 키워드 3~5개 (모두 '#'으로 시작)
{extra_rule}
- summary: 주제별 정리 카드 4개
  - title: 주제 (15자 이내)
  - subtitle: "기사 N건 · 언론사"
  - text: 핵심 1~2문장 (70자 이내)
- news: 입력받은 기사를 모두 포함 (title, summary(한두 문장 요약), source, date, url 그대로 유지)
- url은 절대 지어내거나 바꾸지 말고 입력된 url을 그대로 넣어.
- 금지어: 반찬

[출력 JSON 스키마]
{{
  "keywords": ["#키워드1", "#키워드2"],
{extra_schema}  "summary": [
    {{"title": "...", "subtitle": "...", "text": "..."}}
  ],
  "news": [
    {{"title": "...", "summary": "...", "source": "...", "date": "{today}", "url": "..."}}
  ]
}}

[기사 목록]
{json.dumps(articles, ensure_ascii=False, indent=2)}
""".strip()

    api_url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={GEMINI_API_KEY}"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
    }
    req = urllib.request.Request(
        api_url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            result = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {e.code} 오류 내용: {err_body}")

    text = result["candidates"][0]["content"]["parts"][0]["text"].strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1].rsplit("```", 1)[0].strip()
    return json.loads(text)


def main():
    kst = datetime.timezone(datetime.timedelta(hours=9))
    today = datetime.datetime.now(kst).strftime("%Y-%m-%d")
    model = pick_available_model()

    news_data = {"updated": today}
    for cat_key, query in CATEGORIES.items():
        articles = fetch_rss(query, limit=8)
        if not articles:
            news_data[cat_key] = {"keywords": [], "overview": "", "summary": [], "news": []}
            continue
        news_data[cat_key] = summarize_with_gemini(model, cat_key, articles, today)

    js_content = (
        "// 자동 업데이트된 뉴스 데이터 파일 (GitHub Actions)\n"
        "window.NEWS_DATA = "
        + json.dumps(news_data, ensure_ascii=False, indent=2)
        + ";\n"
    )
    with open("news.js", "w", encoding="utf-8") as f:
        f.write(js_content)


if __name__ == "__main__":
    main()
