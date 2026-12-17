// =====================================================================
//  what's in my tray! — 뉴스 데이터 파일
//  이 파일만 수정하면 사이트 내용이 바뀝니다. (news_tray.html과 같은 폴더에 두기)
//
//  카테고리: fashion(패션) economy(경제) politics(정치) society(사회) marketing(마케팅)
//
//  [모든 카테고리 공통]
//  keywords : 핵심 키워드 3~5개, '#'으로 시작          → 게임기 화면
//  summary  : 주제별 정리 4~6개 (위치는 카테고리마다 다름, 아래 참고)
//             { title: 주제(15자 이내), subtitle: "기사 3건 · 언론사", text: 핵심 1~2문장(70자 이내) }
//  news     : 기사 5~10개, 최신순 (summary·keywords의 근거)
//             { title, summary, source, date: "YYYY-MM-DD", url }
//
//  [경제·정치·사회]  가운데 칸이 신문 지면 형태
//  news     : 첫 번째 기사가 신문 1면 헤드라인, 나머지는 신문 기사처럼 배치   → 가운데 칸
//  summary  : 오른쪽 칸 "총 정리"에 번호 목록으로 표시
//  overview : 오늘 뉴스 전체 총평 1~2문장 (60자 이내)                       → 포스트잇
//
//  [마케팅]
//  papers   : 논문 정리 → 가운데 칸 "마케팅 논문 정리" (모눈 노트)
//             { title: 논문 제목, authors: "저자 (예: Kim & Lee)", journal: 학술지, year: "2025",
//               question: 연구 질문, method: 연구 방법, findings: 핵심 결과, implication: 시사점,
//               memo: 내 메모(선택), url: 논문 링크(DOI 등, 모르면 "") }
//  news → 오른쪽 "기사 목록" / overview → 포스트잇 / summary는 쓰지 않아도 됨
//
//  [패션만 다름]
//  celebs   : 오늘 패션 뉴스·SNS에서 화제인 셀럽 이름 3~6명  → 포스트잇 "오늘의 핫한 셀럽"
//             예: ["제니", "카리나"]
//  brands   : 오늘 뜨는 패션 브랜드 3~8개 (화제 순)          → 오른쪽 칸 "오늘 뜨는 브랜드"
//             { name: 브랜드 이름, reason: 왜 화제인지 1~2문장(60자 이내),
//               category: "디자이너 / SPA / 명품 / 스트리트" 등, source: 근거 언론사·출처, url: 관련 기사 링크(모르면 "") }
//  summary  : 패션은 가운데 칸에 이미지 없는 직사각형 카드로 표시
//
//  규칙: updated에 오늘 날짜 / summary·keywords·celebs·brands는 실제 기사·글 내용만 근거로 /
//        url은 실제 링크만 (모르면 "") / 맨 첫 줄 window.NEWS_DATA = 은 그대로 둘 것
// =====================================================================

window.NEWS_DATA = {
  "updated": "",

  "fashion": {
    "keywords": [],
    "celebs": [],
    "summary": [],
    "news": [],
    "brands": []
  },

  "economy": {
    "keywords": [],
    "overview": "",
    "summary": [],
    "news": []
  },

  "politics": {
    "keywords": [],
    "overview": "",
    "summary": [],
    "news": []
  },

  "society": {
    "keywords": [],
    "overview": "",
    "summary": [],
    "news": []
  },

  "marketing": {
    "keywords": [],
    "overview": "",
    "papers": [],
    "news": []
  }
};
