# -*- coding: utf-8 -*-
"""@ai_biseo_kr 자동 DM용 공개 페이지 2종(+허브) 정적 HTML 빌더."""
import html
import pathlib
import re

OUT = pathlib.Path(__file__).resolve().parent
SITE = "https://ghd061500-hue.github.io/ai-biseo-guide/"

# ---------------------------------------------------------------- 공통 조각
SPARK = (
    '<svg class="spark" viewBox="0 0 24 24" aria-hidden="true">'
    '<g stroke="currentColor" stroke-width="2.3" stroke-linecap="round">'
    '<path d="M12 2.4v5.2M12 16.4v5.2M2.4 12h5.2M16.4 12h5.2'
    'M5.2 5.2l3.7 3.7M15.1 15.1l3.7 3.7M18.8 5.2l-3.7 3.7M8.9 15.1l-3.7 3.7"/></g></svg>'
)

COPY_ICON = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<rect x="9" y="9" width="12" height="12" rx="2.6"/>'
    '<path d="M5.5 15H4.6A1.6 1.6 0 0 1 3 13.4V4.6A1.6 1.6 0 0 1 4.6 3h8.8A1.6 1.6 0 0 1 15 4.6v.9"/></svg>'
)

BLANK = re.compile(r"\[[^\[\]]{0,60}\]")


def esc(text):
    return html.escape(text, quote=False)


def rich(text):
    """프롬프트 본문 → HTML. [ ] 빈칸은 강조 표시."""
    return BLANK.sub(
        lambda m: '<mark class="blank">%s</mark>' % m.group(0), esc(text)
    )


def head(title, desc, path):
    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover" />
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}" />
<meta name="theme-color" content="#FBF8F1" />
<meta property="og:type" content="article" />
<meta property="og:site_name" content="@ai_biseo_kr" />
<meta property="og:title" content="{esc(title)}" />
<meta property="og:description" content="{esc(desc)}" />
<meta property="og:url" content="{SITE}{path}" />
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml" />
<link rel="stylesheet" href="assets/style.css" />
</head>
"""


def topbar(series, progress=True, meta_left="프롬프트 <b>15선</b> · 치트키 <b>3가지</b>", meta_right="복붙용", progress_label="세팅 체크리스트", progress_total=24):
    if progress:
        meta = (
            '<div class="progressmeta">'
            f'<span>{progress_label} <b data-progress-count>0 / {progress_total}</b></span>'
            '<span><b data-progress-pct>0%</b>'
            '<button class="reset" data-reset type="button">초기화</button></span>'
            "</div>"
        )
        line = '<div class="progressline"><i data-progress-fill></i></div>'
    else:
        meta = (
            '<div class="progressmeta">'
            f"<span>{meta_left}</span>"
            f"<span>{meta_right}</span></div>"
        )
        line = ""
    return f"""<header class="topbar">
  <div class="topbar-in">
    <div class="brandrow">{SPARK}<span>@ai_biseo_kr</span><span class="dot">·</span><span class="series">{series}</span></div>
    {line}
    {meta}
  </div>
</header>
"""


def footer(next_href, next_label, share_title, show_hub=True):
    hub_link = '\n    <a href="index.html">자료 모음</a>' if show_hub else ""
    return f"""<footer class="footer">
  <div class="fbrand">{SPARK}<span>@ai_biseo_kr</span></div>
  <p>AI·자동화로 혼자 서비스 만들고 운영하는 과정을<br />도식과 프롬프트로 정리해 올립니다.<br />다음 편도 놓치지 않게 팔로우해 두세요.</p>
  <div class="actions">
    <a class="btn btn-primary" href="{next_href}">{next_label}</a>
    <button class="btn btn-ghost" type="button" data-share="{SITE}{share_title}"><span class="copy-label">공유하기</span></button>
  </div>
  <p class="disclaimer">이 자료는 정보 제공 목적의 일반 안내이며, 수익이나 결과를 보장하지 않습니다.<br />결제·세무·법률 사항은 해당 서비스와 전문가 안내를 함께 확인해 주세요.</p>
  <div class="footlinks">
    <a href="https://www.instagram.com/ai_biseo_kr/" target="_blank" rel="noopener">인스타그램</a>{hub_link}
  </div>
</footer>
"""


# ---------------------------------------------------------------- 데이터
CHECK_GROUPS = [
    (
        "start",
        "A-1",
        "시작 전",
        [
            "만들 서비스 한 줄 정의하기 — “누구의 어떤 문제를 어떤 화면으로”",
            "타깃 1명 구체화 (직업·상황·지불 의향)",
            "경쟁 서비스 3개 가격 조사",
            "무료로 공개할 범위 / 유료로 잠글 범위 결정",
            "결제 단위 결정 (예: 월 4,900원 / 건당 1,900원)",
        ],
    ),
    (
        "legal",
        "A-2",
        "사업자·법적 준비",
        [
            "사업자등록 (간이과세 여부 확인)",
            "통신판매업 신고 필요 여부 확인",
            "이용약관 페이지 (결제·환불 조항 포함)",
            "개인정보처리방침 (수집 항목·보유 기간 명시)",
            "사업자 정보 표기 (상호·대표·주소·연락처·사업자번호)",
            "환불·청약철회 정책 문구",
        ],
    ),
    (
        "build",
        "A-3",
        "제작·배포",
        [
            "프롬프트 1번으로 서비스 정의서 뽑기",
            "랜딩 1장 + 핵심 기능 1개만 먼저",
            "GitHub 저장소 생성 후 첫 커밋",
            "무료 클라우드(Render/Vercel) 연결 → 자동 배포",
            "환경변수(.env)로 키 분리, 코드에 키 하드코딩 금지",
            "공개 URL + HTTPS 확인, 모바일 화면 확인",
        ],
    ),
    (
        "money",
        "A-4",
        "수익화",
        [
            "영구 DB 연결 (Neon/Supabase 무료 플랜)",
            "PG 가입 심사 서류 제출",
            "테스트 결제 1건 → 취소까지 확인",
            "결제 완료 후 권한 해제 로직 확인",
        ],
    ),
    (
        "traf",
        "A-5",
        "유입",
        [
            "정보성 카드뉴스 6장 발행",
            "댓글 키워드 자동화 연결 (자동/가이드/세팅)",
            "프로필 상단 고정 3개 + 링크 1개 정리",
        ],
    ),
]

STEPS = [
    (
        "01",
        "서비스 3줄 정의",
        "프롬프트 1번",
        "“누구의 어떤 문제를 어떤 화면으로”를 한 줄로. 핵심 기능은 3개까지만 남깁니다.",
    ),
    (
        "02",
        "랜딩 1장 + 기능 1개",
        "프롬프트 3·4번",
        "화면 설계를 텍스트로 뽑고, 한 파일짜리 HTML로 만들어 로컬에서 먼저 열어 봅니다.",
    ),
    (
        "03",
        "GitHub에 첫 커밋",
        "프롬프트 9번",
        "저장소를 만들고 코드를 올립니다. 여기까지가 가장 오래 헤매는 구간입니다.",
    ),
    (
        "04",
        "무료 클라우드 자동 배포",
        "프롬프트 8번",
        "Render·Vercel에 저장소를 연결하면 push할 때마다 자동 배포. 공개 URL과 HTTPS를 확인합니다.",
    ),
    (
        "05",
        "무료 DB + 결제 1건",
        "프롬프트 5·6·7번",
        "Neon/Supabase로 기록이 남게 하고, PG 가입 후 1건 결제·취소까지 확인합니다. (심사 대기로 하루 이상 걸릴 수 있어요)",
    ),
    (
        "06",
        "카드뉴스 → 댓글 키워드 → 자동 DM",
        "프롬프트 11·12번",
        "정보성 카드뉴스로 유입을 만들고, 댓글 키워드에 DM 링크를 붙여 자료를 자동 발송합니다.",
    ),
]

GUIDE_PROMPTS = [
    ("서비스 정의", "아이디어를 3줄로 압축", """나는 [타깃]의 [문제]를 해결하는 웹서비스를 만들려고 해.
아래 형식으로 3줄로만 정리해줘. 추측은 '가정:'으로 표시해.
1) 한 줄 정의 2) 핵심 기능 3개 3) 유료로 팔 부분 1개"""),
    ("아이디어 검증", "반대 입장에서 심판", """아래 아이디어를 반대 입장에서 심판해줘. 칭찬 금지.
경쟁 3개, 사람들이 돈을 안 낼 이유 3개, 1주 안에 검증할 방법 1개.
아이디어: [한 줄]"""),
    ("화면 설계", "텍스트 와이어프레임", """[서비스]의 첫 화면을 텍스트 와이어프레임으로 그려줘.
위→아래 순서로: 헤드라인 / 서브 / 입력 폼 / 결과 영역 / 결제 버튼 / FAQ.
각 블록에 들어갈 실제 한국어 카피까지 써줘."""),
    ("랜딩 페이지 코드", "한 파일 HTML+CSS+JS", """한 파일짜리 HTML+CSS+JS로 만들어줘. 프레임워크 없이.
조건: 모바일 우선, Pretendard, 크림 배경(#FBF8F1), 포인트(#D96236),
폼 제출 시 아래 결과 영역에 즉시 출력. 주석은 한국어로."""),
    ("DB 스키마", "Postgres 최소 설계", """이 서비스의 최소 DB 스키마를 SQL로 써줘. Postgres 기준.
테이블 3개 이내, 각 컬럼에 용도 주석, 결제 상태 필드는 enum으로.
서비스: [설명]"""),
    ("저장 기능 붙이기", "폼 제출 → DB 저장", """위 스키마를 사용해서 폼 제출 → DB 저장 → 새로고침해도 남게 하는
API 코드를 Node(Express)로 작성해줘. 환경변수로 접속 문자열 처리."""),
    ("결제 연동", "PG 단계 분해", """[페이앱/토스페이먼츠] 1건 결제를 붙이려고 해.
필요한 순서: 가입→심사서류→키 발급→결제 요청→승인→웹훅.
각 단계에서 내가 직접 해야 하는 일과 코드로 처리되는 일을 나눠서 알려줘."""),
    ("배포 설정", "Render 무료 플랜", """이 프로젝트를 Render 무료 플랜에 배포하려고 해.
필요한 파일(render.yaml, package.json 스크립트)과
환경변수 목록, 자주 나는 에러 3개와 해결법을 알려줘."""),
    ("QA·에러 점검", "배포 후 터질 지점 10개", """이 코드에서 배포 후 터질 만한 지점 10개를 찾아줘.
우선순위(치명/보통/사소)와 각각 한 줄 수정안을 붙여줘.
코드: [붙여넣기]"""),
    ("약관·정책 초안", "월 구독 서비스 기준", """쇼핑몰이 아닌 '월 구독 웹서비스' 기준으로
이용약관 / 개인정보처리방침 / 환불정책 초안을 작성해줘.
법률 자문이 아님을 문서 상단에 명시하고, 사업자 정보 기입 칸은 [ ]로 비워둬.
서비스: [설명]"""),
    ("카드뉴스 카피", "인스타 6장 분할", """아래 내용을 인스타 카드뉴스 6장으로 나눠줘.
각 장: 15자 이내 헤드라인 + 25자 이내 서브 + 도식 아이디어 1줄.
1장은 훅, 6장은 '댓글 키워드 → DM' CTA로 끝내줘.
내용: [요약]"""),
    ("자동 DM 문구", "대댓글 3종 + 오프닝 DM 2종", """인스타 댓글 키워드 자동화의 대댓글 3종과 오프닝 DM 2종을 써줘.
조건: 과장·수익 보장 표현 금지, 3줄 이내, 링크 버튼 1개 유도.
키워드: 자동 / 가이드 / 세팅"""),
]

CATS = [
    ("work", "A", "일·보고"),
    ("content", "B", "콘텐츠·마케팅"),
    ("data", "C", "데이터·업무 자동화"),
    ("life", "D", "학습·생활"),
]

PROMPTS_15 = [
    ("work", "보고서 초안", "역할 + 기준 + 자기검증", """너는 10년차 [업무 분야] 실무자야.
아래 내용으로 보고서 초안을 써줘. 조건:
1) 결론을 첫 문단에 3줄로
2) 근거 숫자를 최소 3개 포함 (없는 숫자는 '가정:' 표시)
3) 마지막에 '이 보고서에서 틀렸거나 약한 부분 3개'를 스스로 찾아줘
내용: [상황/데이터 붙여넣기]"""),
    ("work", "회의록 → 액션아이템", "결정·미결정·할 일 3칸", """너는 회의를 정리하는 PM이야.
아래 회의 메모를 ① 결정된 것 ② 결정 안 된 것 ③ 담당자·기한 있는 할 일
세 칸으로만 정리해줘. 추측은 쓰지 말고, 메모에 없는 담당자는 '미정'으로 둬.
정리 후 '내가 놓친 결정 사항 같은 게 있는지 3개만 짚어줘'.
메모: [붙여넣기]"""),
    ("work", "이메일·메신저 답장", "3문장, 결론부터", """너는 [관계: 거래처/상사/고객]에게 쓰는 10년차 실무자야.
아래 받은 메시지에 답장을 써줘. 조건:
1) 3문장 이내 2) 정중하지만 결론부터 3) 요청은 한 가지만 명확히
톤 예시: "확인했습니다. 이번 주 금요일까지 정리해서 공유드리겠습니다."
받은 메시지: [붙여넣기]"""),
    ("work", "기획서 3줄 정의", "정의·기능·지표", """나는 [타깃]의 [문제]를 해결하는 [서비스/프로젝트]를 기획 중이야.
아래 형식으로만 3줄로 정리해줘. 1) 한 줄 정의 2) 핵심 기능 3개 3) 성공 지표 1개
추측한 부분은 '가정:'으로 표시하고, 마지막에 '이 기획이 실패할 이유 3개'를 붙여줘."""),
    ("work", "아이디어 20개 → 평가", "냉정한 심사역", """너는 냉정한 사업 심사역이야. 칭찬은 하지 마.
주제: [아이디어 주제]
1) 아이디어 20개를 한 줄씩 (뻔한 것 포함해서 일부러 넓게)
2) 그중 3개만 골라 '왜 되는지 / 왜 안 되는지'를 각각 2줄씩
3) 1주 안에 돈 안 들이고 검증할 방법 1개"""),
    ("content", "상세페이지 카피", "후킹→불편→해결→구매이유", """너는 전환율을 올리는 10년차 이커머스 카피라이터야.
제품: [제품명/특징]
구매자: [누가, 어떤 상황에서 사는지]
아래 구조로 카피를 써줘:
① 한 줄 후킹 ② 불편 3개 ③ 해결 3개 ④ 구매 이유 3개 ⑤ 망설임 제거(반품·보증)
과장·최상급 표현은 쓰지 말고, 마지막에 '근거 없는 주장 3개'를 스스로 골라 표시해줘."""),
    ("content", "릴스 대본 20초", "시간·화면·자막·내레이션 표", """너는 릴스를 매일 만드는 10년차 숏폼 기획자야.
주제: [주제]
20초 대본을 아래 표로 써줘: 시간 / 화면(무엇을 보여줄지) / 자막(15자 이내) / 내레이션(한 문장)
조건: 0~3초 훅에 시청자가 겪는 문제, 마지막 3초는 저장·댓글 유도. 첫 3초에 인사말 금지."""),
    ("content", "블로그·뉴스레터 글", "1,200자, 소제목 3개", """너는 [분야]를 10년 다룬 에디터야.
주제: [주제] / 독자: [독자]
1,200자 글로 써줘. 조건: 소제목 3개, 문단은 3줄 이내, 예시는 실제 사례처럼 1개,
전문용어는 괄호로 한 번 풀어 쓰기. 예시 톤: "예를 들어, 카페 사장님이라면 이렇게 씁니다."
마지막에 '이 글에서 빼도 되는 문장 3개'를 알려줘."""),
    ("content", "인스타 캐러셀 6장", "훅 → CTA 구조", """너는 인스타 카드뉴스를 만드는 디자이너 겸 카피라이터야.
내용: [요약]
6장으로 나눠줘. 각 장: 헤드라인 12자 이내 / 서브 25자 이내 / 넣을 도식 한 줄.
1장은 저장하고 싶은 훅, 6장은 '댓글 키워드 → DM' CTA.
과장·수익 보장 표현은 금지."""),
    ("data", "표 데이터 분석", "없는 숫자는 만들지 않기", """너는 데이터 분석가야. 아래 표를 보고
1) 가장 눈에 띄는 변화 3개 (숫자로)
2) 그 원인 후보 3개 (근거가 약하면 '가정:' 표시)
3) 다음에 확인해야 할 데이터 2개
를 표로 정리해줘. 표에 없는 값은 절대 만들어내지 마.
표: [엑셀 복사해서 붙여넣기]"""),
    ("data", "엑셀·스프레드시트 수식", "수식 하나 + 설명", """너는 엑셀 자동화를 10년 해온 실무자야.
상황: [예: 시트2의 A열 이름과 일치하는 값을 시트1에서 가져오고, 없으면 빈칸]
조건: 1) 수식 하나로 2) 어떤 함수인지 설명 3) 초보가 자주 틀리는 지점 2개
엑셀 버전: [2019 / 365 / 구글시트]"""),
    ("data", "경쟁사·시장 조사 프레임", "사실과 추정 구분", """너는 시장 조사원이야. 확인된 사실과 추정을 반드시 구분해줘.
시장: [시장/제품]
1) 경쟁사 5곳의 포지셔닝 (가격대·타깃·차별점) 표
2) 아직 아무도 안 하는 빈틈 3개
3) 내가 직접 확인해야 할 것 3개 (전화·방문·설문 등)
확실하지 않은 정보는 '확인 필요'로 표시해줘."""),
    ("life", "개념 설명 + 퀴즈", "비유 → 예시 → 퀴즈", """너는 중학생도 이해시키는 과외 선생님이야.
개념: [개념]
1) 비유 하나로 3문장 설명
2) 실제로 쓰이는 예 2개
3) 헷갈리기 쉬운 반대 개념과 차이 1줄
4) 확인 퀴즈 3문제 (정답은 맨 아래에 따로)
설명이 틀렸을 수 있는 부분은 마지막에 '내가 부정확하게 설명한 부분'으로 짚어줘."""),
    ("life", "번역 (톤 유지)", "직역 금지, 말투 유지", """너는 한국어-영어 비즈니스 번역가야.
아래 문장을 번역해줘. 조건:
1) 직역 금지, 원문의 말투(정중/캐주얼) 유지
2) 고유명사·제품명은 그대로
3) 번역 후 '의미가 어긋날 수 있는 표현 2개'를 원문과 함께 짚어줘
문장: [붙여넣기]"""),
    ("life", "결정 도우미", "가중치 표 + 추천 + 반증", """너는 나를 대신해 결정을 검토하는 컨설턴트야. 감정적 위로는 하지 마.
결정할 것: [A vs B]
1) 판단 기준 4개를 먼저 제안하고, 각 기준 가중치를 정해줘
2) A/B를 10점 만점으로 채점한 표
3) 표를 근거로 추천 1개 + '그 추천이 틀릴 조건 2개'
내 상황: [예산·기한·포기할 수 없는 것]"""),
]


# ---------------------------------------------------------------- 2탄 · 말투 데이터
TONE_STEPS = [
    (
        "01",
        "내 글 3개 모으기",
        "카톡 · 메일 · 후기",
        "내가 평소에 쓴 글 3개를 그대로 모읍니다. 잘 쓴 글이 아니어도 괜찮아요. 카톡 대화 2~3줄, 보낸 메일 1통, 내가 쓴 후기나 캡션 1개면 충분합니다.",
    ),
    (
        "02",
        "말투 규칙만 뽑아내기",
        "말투 추출 프롬프트",
        "아래 추출 프롬프트에 모은 글을 붙여넣으면 말투만 골라 규칙 5개로 정리해 줍니다. 이 규칙을 저장해 두고 새 글을 쓸 때마다 그대로 붙입니다.",
    ),
    (
        "03",
        "AI 말투 금지 목록 붙이기",
        "금지 표현 25개",
        "'결론적으로', '첫째, 둘째' 같은 AI 특유의 표현을 금지 목록에 넣고 쓰지 말라고 지정합니다. 이 한 줄이 빠지면 규칙을 넣어도 AI 티가 다시 올라옵니다.",
    ),
    (
        "04",
        "내 글로 다시 써서 검증",
        "실전 예시 5종",
        "카톡·메일·캡션·회의록·상품 답장, 다섯 상황에서 AI가 쓴 글과 내 말투로 고친 글을 비교해 보세요. 내 말투 규칙이 제대로 먹혔는지 바로 보입니다.",
    ),
]

TONE_PROMPTS = [
    (
        "말투 추출 프롬프트",
        "내 글 3개 → 말투 규칙 5개",
        """아래는 내가 평소에 쓴 글 3개야. 이 글들에서 내 말투만 뽑아서 규칙 5개로 정리해줘.

조건:
1) 문장 길이, 종결 방식(~해요 / ~한다 / ~음), 자주 쓰는 단어, 이모지·문장부호 습관 순으로
2) 각 규칙은 '규칙 한 줄 + 내 글에서 찾은 예 1개' 형태로
3) 글의 내용·주제는 빼고 말투만
4) 마지막에 '이 말투를 흉내 낼 때 조심할 점 1개'도 적어줘

내 글 1: [카톡 대화 2~3줄 붙여넣기]
내 글 2: [보낸 메일 1통 붙여넣기]
내 글 3: [후기·캡션 등 내가 쓴 글 붙여넣기]""",
    ),
    (
        "말투 적용 프롬프트",
        "매번 쓰는 기본형",
        """너는 아래 '내 말투 규칙'대로만 글을 써. 새로 만드는 글이 아니라 내가 쓰던 말투로 다듬는 거야.

[내 말투 규칙]
(여기에 위에서 뽑은 규칙 5개를 붙여넣기)

조건:
1) 규칙에 없는 표현은 새로 만들지 말고, 내가 쓴 예시의 단어를 우선 써줘
2) 문장은 짧게 끊고, 한 문단은 2~3줄 이내
3) 마지막에 '말투 규칙 중 지킨 것 / 애매한 것'을 한 줄로 체크해줘

쓸 내용: [전달할 내용이나 초안 붙여넣기]""",
    ),
    (
        "AI 말투 금지 프롬프트",
        "금지 목록 + 다시 쓰기",
        """아래 문장은 AI가 쓴 티가 나. 내 말투 규칙과 금지 목록을 지켜서 다시 써줘.

[내 말투 규칙]
(규칙 5개 붙여넣기)

[금지 표현 — 하나라도 쓰면 다시 써]
- 결론적으로 말씀드리면 / 요약하자면 / 정리하자면
- 첫째, 둘째, 셋째 / 또한, / 따라서, / 한편,
- ~하실 수 있습니다 / ~로 판단됩니다 / ~하는 것이 중요합니다
- 도움이 되셨다면 / 추가로 궁금한 점이 있으시면
- 과한 감탄사와 이모지

결과는 다시 쓴 글만, 설명 없이 출력해줘.
다시 쓸 글: [AI가 쓴 글 붙여넣기]""",
    ),
    (
        "말투 학습 최종 세팅",
        "한 번에 저장용",
        """오늘부터 너는 내 말투로만 글을 써. 아래 규칙을 기억해 두고, 내가 따로 말하지 않아도 항상 적용해.

1) 내 말투 규칙 5개: [추출한 규칙 붙여넣기]
2) 내 말투 예시 1개: [내가 쓴 글 중 가장 나다운 1개]
3) 금지 표현: '결론적으로', '첫째, 둘째', '~하실 수 있습니다', '도움이 되셨다면', 과한 이모지
4) 모르는 건 아는 척하지 말고 '확인 필요'라고 한 줄로
5) 답을 쓰기 전에 내 말투 규칙에 어긋난 문장이 있으면 고쳐서 출력해

준비되면 '내 말투 세팅 완료'라고만 답해줘.""",
    ),
]

BAN_GROUPS = [
    ("서론·결론 상투어", ["결론적으로 말씀드리면", "요약하자면", "정리하자면 다음과 같습니다", "이처럼 정리할 수 있습니다", "다시 말해"]),
    ("번호 나열·접속사", ["첫째, 둘째, 셋째", "또한,", "따라서,", "한편,", "그러므로"]),
    ("지나친 격식·수동태", ["~하실 수 있습니다", "~로 판단됩니다", "~에 대해 알아보겠습니다", "~하는 것이 중요합니다", "~라고 할 수 있습니다"]),
    ("마무리 인사", ["도움이 되셨다면 좋아요", "추가로 궁금한 점이 있으시면", "언제든지 문의해 주세요", "더 나은 결정을 위해 참고해 주세요", "많은 관심 부탁드립니다"]),
    ("과장·상투 표현", ["매우 중요한", "혁신적인", "완벽한", "긍정적인 영향", "다양한 측면에서"]),
]

TONE_EXAMPLES = [
    (
        "카톡 답장 · 약속 시간 변경",
        "안녕하세요! 요청하신 일정 변경에 대해 말씀드리겠습니다. 결론적으로 금요일 오후 7시는 어렵고, 대안으로 토요일 오전 11시를 제안드립니다. 검토 후 회신 부탁드립니다.",
        "넵 금요일은 좀 어렵고요, 토요일 오전 11시에 보는 게 가능해요? 저는 그때 괜찮아요!",
        "결론부터 말하고, 실제로 쓰는 말('넵', '괜찮아요')로 시작하기",
    ),
    (
        "업무 메일 · 자료 회신",
        "안녕하세요, 담당자님. 요청해 주신 자료를 아래와 같이 송부드립니다. 추가로 궁금한 점이 있으시면 언제든지 문의해 주세요. 감사합니다.",
        "안녕하세요! 요청하신 견적서 첨부드렸어요. 확인해 보시고 수정할 부분 있으면 편하게 말씀해 주세요.",
        "인사는 짧게, '첨부드렸어요'처럼 평소 쓰는 동사로",
    ),
    (
        "인스타 캡션 · 카페 방문기",
        "오늘은 성수동의 한 카페를 소개해 드리겠습니다. 첫째, 아늑한 인테리어. 둘째, 훌륭한 커피. 셋째, 친절한 서비스. 많은 관심 부탁드립니다.",
        "성수동에서 커피 마시러 갔다가 사진을 다섯 장이나 찍었어요. 창가 자리는 오후 2시쯤이 제일 좋고요, 디저트는 스콘이 제일 나아요.",
        "번호 나열을 빼고, 말하듯 문장으로 이어 쓰기",
    ),
    (
        "회의록 · 결정 사항 정리",
        "회의록을 정리해드리겠습니다. 첫째, 일정 확정. 둘째, 담당자 배정. 셋째, 다음 회의 안내. 이상입니다.",
        "오늘 정한 건 세 개예요. 출시는 다음 주 화요일, 디자인은 지수님이, 나머지 글은 제가 맡기로 했어요. 다음 회의는 수요일 오전 10시예요.",
        "항목 이름만 남기지 말고 '누가·언제·무엇을'을 문장에 담기",
    ),
    (
        "상품 문의 답장 · 스마트스토어",
        "문의해 주셔서 감사합니다. 해당 상품은 재고가 보유되어 있으며, 주문 후 2~3일 내 배송이 가능합니다. 추가로 궁금한 점이 있으시면 문의해 주세요.",
        "네, 지금 재고 있어요! 오늘 주문하시면 모레까지 받아보실 수 있어요. 원하는 사이즈나 색상 있으시면 주문 메모에 적어 주세요.",
        "감사 인사 대신 답부터, 배송 날짜는 '모레'처럼 구체적으로",
    ),
]

TONE_CHECKS = [
    (
        "sample",
        "A-1",
        "샘플 준비",
        [
            "내가 쓴 글 3개를 모았다 (카톡·메일·후기 등)",
            "그중 '나답다' 싶은 글을 하나 골랐다",
        ],
    ),
    (
        "extract",
        "A-2",
        "말투 추출",
        [
            "말투 추출 프롬프트로 규칙 5개를 뽑았다",
            "규칙에 내가 실제로 쓰는 단어가 들어 있다",
            "규칙을 메모장·노션에 저장했다",
        ],
    ),
    (
        "ban",
        "A-3",
        "금지 목록",
        [
            "AI 말투 금지 목록을 프롬프트 끝에 붙였다",
            "결과에서 금지 표현이 사라졌는지 확인했다",
        ],
    ),
    (
        "verify",
        "A-4",
        "검증",
        [
            "같은 내용을 두 번 써서 말투가 같은지 비교했다",
            "카톡·메일 등 실제 쓰는 상황 하나에 적용해 봤다",
        ],
    ),
]


# ---------------------------------------------------------------- 페이지 1
def build_guide():
    counts = [len(g[3]) for g in CHECK_GROUPS]
    idx = 0
    groups_html = []
    for gi, (gid, label, title, items) in enumerate(CHECK_GROUPS):
        rows = []
        for text in items:
            idx += 1
            rows.append(
                f'      <button class="checkitem" type="button" role="checkbox" aria-checked="false"'
                f' data-id="c{idx}" data-group="{gid}">'
                f'<span class="box" aria-hidden="true"></span>'
                f'<span class="ctext">{esc(text)}</span></button>'
            )
        groups_html.append(
            f"""  <div class="card cgroup" data-group="{gid}">
    <div class="cgroup-top">
      <h3><b>{label}</b>{esc(title)}</h3>
      <span class="cgroup-count" data-group-count>0/{len(items)}</span>
    </div>
{chr(10).join(rows)}
  </div>"""
        )

    steps_html = "\n".join(
        f"""    <li>
      <span class="flownum">{num}</span>
      <div class="flowbody">
        <h3>{esc(title)}<span>{esc(note)}</span></h3>
        <p>{esc(body)}</p>
      </div>
    </li>"""
        for num, title, note, body in STEPS
    )

    prompt_html = []
    for i, (title, tag, body) in enumerate(GUIDE_PROMPTS, 1):
        prompt_html.append(
            f"""  <article class="pcard" id="g{i}">
    <div class="ptop">
      <span class="pnum">{i:02d}</span>
      <div class="ptitle"><h3>{esc(title)}</h3><p>{esc(tag)}</p></div>
      <button class="copy" type="button" data-copy-target="#g{i}-body" aria-label="{esc(title)} 프롬프트 복사">{COPY_ICON}<span class="copy-label">복사</span></button>
    </div>
    <div class="pbody" id="g{i}-body">{rich(body)}</div>
  </article>"""
        )

    total = sum(counts)
    return (
        head(
            "AI 자동화 지도 1탄 · 개발비 0원 세팅 가이드 | @ai_biseo_kr",
            "체크리스트 24개와 복붙용 프롬프트 12개로 따라 하는 무료 배포·결제·자동 DM 세팅 순서. 체크 상태는 이 브라우저에 저장됩니다.",
            "guide-01.html",
        )
        + f"""<body class="has-progress" data-storage-key="aibiseo:guide01:checks:v1">
{topbar("1탄 · 세팅 가이드", progress=True)}
<main class="wrap">
  <div class="hero">
    <span class="eyebrow">{SPARK}1탄 · 세팅 가이드</span>
    <h1>AI 자동화 지도 1탄<br /><em>개발비 0원</em> 세팅 가이드</h1>
    <p class="lead">기획서 한 줄에서 시작해 무료 배포 → 결제 → 자동 DM까지.<br />순서대로 체크만 하면 오늘 안에 내 서비스 하나가 라이브에 올라갑니다.</p>
    <ul class="chips">
      <li>체크리스트 {total}개</li>
      <li>프롬프트 {len(GUIDE_PROMPTS)}개</li>
      <li>설치 없음</li>
      <li>무료 도구만</li>
    </ul>
  </div>

  <section id="flow">
    <div class="sechead">
      <span class="secnum">01</span>
      <div><h2>6단계 흐름</h2><p>전체 그림부터 보고 체크리스트로 내려가면 덜 헤맵니다.</p></div>
    </div>
    <ul class="flow">
{steps_html}
    </ul>
  </section>

  <section id="checklist">
    <div class="sechead">
      <span class="secnum">02</span>
      <div><h2>체크리스트 {total}개</h2><p>탭해서 체크하면 이 브라우저에 자동 저장됩니다. 다시 와도 그대로예요.</p></div>
    </div>
{chr(10).join(groups_html)}
  </section>

  <section id="prompts">
    <div class="sechead">
      <span class="secnum">03</span>
      <div><h2>복붙 프롬프트 {len(GUIDE_PROMPTS)}개</h2><p>[ ] 안만 내 상황으로 바꿔 붙여넣으면 됩니다.</p></div>
    </div>
    <p class="note">순서대로 쓰면 좋아요. 1번으로 정의를 잡고 → 3·4번으로 화면과 랜딩을 만들고 → 5~8번으로 저장·결제·배포를 붙입니다.</p>
{chr(10).join(prompt_html)}
  </section>

{footer("prompts-15.html", "프롬프트 15선 보기", "guide-01.html")}
</main>
<script src="assets/app.js" defer></script>
</body>
</html>
"""
    )


# ---------------------------------------------------------------- 페이지 2
def build_prompts():
    cats_count = {c[0]: sum(1 for p in PROMPTS_15 if p[0] == c[0]) for c in CATS}

    tabs = [
        f'<button class="tab" type="button" role="tab" data-cat-filter="all" aria-selected="true">전체<span class="n">{len(PROMPTS_15)}</span></button>'
    ]
    for cid, letter, name in CATS:
        tabs.append(
            f'<button class="tab" type="button" role="tab" data-cat-filter="{cid}" aria-selected="false">{name}<span class="n">{cats_count[cid]}</span></button>'
        )

    blocks = []
    for cid, letter, name in CATS:
        blocks.append(
            f'  <div class="catlabel" data-cat-label="{cid}">{letter}. {name}</div>'
        )
        for pcat, title, tag, body in PROMPTS_15:
            if pcat != cid:
                continue
            n = [p[1] for p in PROMPTS_15].index(title) + 1
            blocks.append(
                f"""  <article class="pcard" data-cat="{cid}" id="p{n}">
    <div class="ptop">
      <span class="pnum">{n:02d}</span>
      <div class="ptitle"><h3>{esc(title)}</h3><p>{esc(tag)}</p></div>
      <button class="copy" type="button" data-copy-target="#p{n}-body" aria-label="{esc(title)} 프롬프트 복사">{COPY_ICON}<span class="copy-label">복사</span></button>
    </div>
    <div class="pbody" id="p{n}-body">{rich(body)}</div>
  </article>"""
            )

    cheat_body = """[복붙용 요약]
① 역할 + 기준  : "전문가처럼" → "10년차 OO 기준으로, 숫자 3개 포함"
② 예시 1줄     : "예) 일단 정리해볼게요"처럼 써줘  → AI 티 제거
③ 자기검증     : "틀린 점 3개 스스로 찾아줘"  → 답 + 검증까지

붙이는 순서: 역할 → 자료 → 예시 → 조건 → 자기검증
이 순서만 지켜도 같은 AI에서 결과가 달라집니다."""

    return (
        head(
            "실전 프롬프트 15선 + 치트키 3가지 | @ai_biseo_kr",
            "보고서·회의록·이메일·상세페이지·릴스 대본·엑셀 수식까지, 복붙해서 쓰는 AI 프롬프트 15선과 치트키 3가지.",
            "prompts-15.html",
        )
        + f"""<body data-storage-key="aibiseo:prompts15:v1">
{topbar("프롬프트 팩", progress=False)}
<main class="wrap">
  <div class="hero">
    <span class="eyebrow">{SPARK}프롬프트 팩</span>
    <h1>실전 프롬프트 <em>15선</em><br />+ 치트키 3가지</h1>
    <p class="lead">복붙한 뒤 <strong>[&nbsp;]</strong> 안만 내 상황으로 바꾸면 됩니다.<br />모든 프롬프트에 ‘역할+기준 → 예시 → 자기검증’이 들어 있어요.</p>
    <ul class="chips">
      <li>프롬프트 {len(PROMPTS_15)}개</li>
      <li>카테고리 {len(CATS)}개</li>
      <li>오늘 바로 사용</li>
    </ul>
  </div>

  <section id="cheat">
    <div class="sechead">
      <span class="secnum">01</span>
      <div><h2>치트키 3가지</h2><p>같은 AI로도 결과가 달라지는 세 줄. 먼저 이것만 익히세요.</p></div>
    </div>
    <div class="card cheat">
      <h3>이 3개만 바꿔도 답이 달라집니다</h3>
      <ol>
        <li>
          <span class="k">1</span>
          <div class="kbody">
            <strong>‘전문가처럼’ 대신 역할 + 기준</strong>
            <p><code>10년차 마케터 기준으로, 숫자 3개 포함해 써줘</code><br />누가 쓰는지와 무엇을 만족해야 하는지를 같이 지정합니다.</p>
          </div>
        </li>
        <li>
          <span class="k">2</span>
          <div class="kbody">
            <strong>내 말투·예시 1줄 먼저 던지기</strong>
            <p><code>예) 일단 정리해볼게요</code>처럼 써달라고 하면 AI 티가 줄고 문장이 내 쪽으로 붙습니다.</p>
          </div>
        </li>
        <li>
          <span class="k">3</span>
          <div class="kbody">
            <strong>마지막에 자기검증 요청</strong>
            <p><code>틀린 점 3개 스스로 찾아줘</code><br />답만 받지 않고 검증까지 한 번 더 받습니다.</p>
          </div>
        </li>
      </ol>
      <p class="orderline">붙이는 순서 · <b>역할 → 자료 → 예시 → 조건 → 자기검증</b></p>
      <div class="bulkrow" style="margin-top:12px;margin-bottom:0">
        <button class="btn btn-ghost" type="button" data-copy-target="#cheat-copy" style="height:40px;font-size:13.5px">{COPY_ICON}<span class="copy-label">치트키 요약 복사</span></button>
      </div>
      <div class="pbody sr-only" id="cheat-copy">{rich(cheat_body)}</div>
    </div>
  </section>

  <section id="list">
    <div class="sechead">
      <span class="secnum">02</span>
      <div><h2>프롬프트 {len(PROMPTS_15)}선</h2><p>카테고리를 골라 보거나, 전체를 한 번에 복사해도 됩니다.</p></div>
    </div>
    <div class="tabs" role="tablist" aria-label="프롬프트 카테고리">
      {chr(10) + "      ".join(tabs)}
    </div>
    <div class="bulkrow">
      <button class="copy" type="button" data-copy-cat="all" style="height:38px">{COPY_ICON}<span class="copy-label">15선 전체 복사</span></button>
    </div>
{chr(10).join(blocks)}
  </section>

{footer("guide-01.html", "1탄 세팅 가이드 보기", "prompts-15.html")}
</main>
<script src="assets/app.js" defer></script>
</body>
</html>
"""
    )


# ---------------------------------------------------------------- 2탄 페이지
def build_tone():
    checks_total = sum(len(g[3]) for g in TONE_CHECKS)
    idx = 0
    groups_html = []
    for gid, label, title, items in TONE_CHECKS:
        rows = []
        for text in items:
            idx += 1
            rows.append(
                f'      <button class="checkitem" type="button" role="checkbox" aria-checked="false"'
                f' data-id="t{idx}" data-group="{gid}">'
                f'<span class="box" aria-hidden="true"></span>'
                f'<span class="ctext">{esc(text)}</span></button>'
            )
        groups_html.append(
            f"""  <div class="card cgroup" data-group="{gid}">
    <div class="cgroup-top">
      <h3><b>{label}</b>{esc(title)}</h3>
      <span class="cgroup-count" data-group-count>0/{len(items)}</span>
    </div>
{chr(10).join(rows)}
  </div>"""
        )

    steps_html = "\n".join(
        f"""    <li>
      <span class="flownum">{num}</span>
      <div class="flowbody">
        <h3>{esc(title)}<span>{esc(note)}</span></h3>
        <p>{esc(body)}</p>
      </div>
    </li>"""
        for num, title, note, body in TONE_STEPS
    )

    prompt_html = []
    for i, (title, tag, body) in enumerate(TONE_PROMPTS, 1):
        prompt_html.append(
            f"""  <article class="pcard" id="tone-p{i}">
    <div class="ptop">
      <span class="pnum">{i:02d}</span>
      <div class="ptitle"><h3>{esc(title)}</h3><p>{esc(tag)}</p></div>
      <button class="copy" type="button" data-copy-target="#tone-p{i}-body" aria-label="{esc(title)} 프롬프트 복사">{COPY_ICON}<span class="copy-label">복사</span></button>
    </div>
    <div class="pbody" id="tone-p{i}-body">{rich(body)}</div>
  </article>"""
        )

    ban_total = sum(len(g[1]) for g in BAN_GROUPS)
    ban_html = []
    ban_copy_lines = [f"[AI 말투 금지 목록 — 이 표현들은 쓰지 마]"]
    for gname, items in BAN_GROUPS:
        lis = "".join(f"<li>{esc(x)}</li>" for x in items)
        ban_html.append(
            f"    <div class=\"bangroup\">\n      <h4>{esc(gname)}</h4>\n      <ul class=\"banlist\">{lis}</ul>\n    </div>"
        )
        ban_copy_lines.append(f"- {gname}: " + ", ".join(items))
    ban_copy = "\n".join(ban_copy_lines) + "\n\n이런 표현이 하나라도 나오면 다시 써줘."

    ex_html = []
    for i, (label, bad, good, tip) in enumerate(TONE_EXAMPLES, 1):
        ex_html.append(
            f"""  <article class="pcard" id="tone-ex{i}">
    <div class="ptop">
      <span class="pnum">{i:02d}</span>
      <div class="ptitle"><h3>{esc(label)}</h3><p>AI 티 나는 글 → 내 말투로 다시 쓰기</p></div>
    </div>
    <div class="exrow">
      <div class="exbox bad"><span class="tag">AI 티 나는 답</span>{esc(bad)}</div>
      <div class="exbox good"><span class="tag">내 말투로 다시 쓴 답</span>{esc(good)}</div>
    </div>
    <p class="extip"><b>포인트</b> · {esc(tip)}</p>
  </article>"""
        )

    return (
        head(
            "내 말투 AI에게 그대로 학습시키는 법 · 2탄 말투 가이드 | @ai_biseo_kr",
            "내 글 3개로 말투를 뽑아 AI에게 그대로 학습시키는 3단계 공식. 말투 추출 프롬프트 4개, AI 말투 금지 표현 25개, 실전 예시 5종을 복붙용으로 정리했습니다.",
            "tone-guide.html",
        )
        + f"""<body class="has-progress" data-storage-key="aibiseo:tone-guide:v1">
{topbar("2탄 · 말투 가이드", progress=True, progress_label="말투 세팅 체크리스트", progress_total=checks_total)}
<main class="wrap">
  <div class="hero">
    <span class="eyebrow">{SPARK}2탄 · 말투 가이드</span>
    <h1>내 말투, AI에게<br /><em>그대로</em> 학습시키는 법</h1>
    <p class="lead">AI가 쓴 티는 모델이 아니라 말투에서 납니다.<br />내 글 3개만 넣으면 내 말투를 규칙으로 뽑아 그대로 쓸 수 있습니다.</p>
    <ul class="chips">
      <li>3단계 공식</li>
      <li>프롬프트 {len(TONE_PROMPTS)}개</li>
      <li>금지 표현 {ban_total}개</li>
      <li>실전 예시 {len(TONE_EXAMPLES)}종</li>
    </ul>
  </div>

  <section id="formula">
    <div class="sechead">
      <span class="secnum">01</span>
      <div><h2>내 말투 학습 3단계 공식</h2><p>모으고 → 뽑아내고 → 금지 목록으로 막습니다. 마지막은 검증이에요.</p></div>
    </div>
    <ul class="flow">
{steps_html}
    </ul>
  </section>

  <section id="prompts">
    <div class="sechead">
      <span class="secnum">02</span>
      <div><h2>말투 추출 프롬프트 {len(TONE_PROMPTS)}개</h2><p>[ ] 안만 내 글로 바꿔 붙여넣으면 됩니다.</p></div>
    </div>
    <p class="note">1번으로 말투 규칙을 뽑고 → 2·3번으로 새 글에 적용하고 → 4번으로 한 번에 저장해 두세요.</p>
{chr(10).join(prompt_html)}
  </section>

  <section id="ban">
    <div class="sechead">
      <span class="secnum">03</span>
      <div><h2>AI 말투 금지 리스트 {ban_total}개</h2><p>이 표현이 하나라도 나오면 AI 티가 납니다. 프롬프트 끝에 그대로 붙이세요.</p></div>
    </div>
    <div class="card bancard">
      <h3>AI 티 나는 표현 — 쓰지 마</h3>
      <p class="sub">아래 표현은 내용이 아니라 습관이에요. 내 말투 규칙을 넣어도 이게 남아 있으면 결과는 다시 AI 글이 됩니다.</p>
{chr(10).join(ban_html)}
      <div class="bulkrow" style="margin-top:14px;margin-bottom:0">
        <button class="btn btn-ghost" type="button" data-copy-target="#ban-copy" style="height:40px;font-size:13.5px">{COPY_ICON}<span class="copy-label">금지 목록 전체 복사</span></button>
      </div>
      <div class="pbody sr-only" id="ban-copy">{esc(ban_copy)}</div>
    </div>
  </section>

  <section id="examples">
    <div class="sechead">
      <span class="secnum">04</span>
      <div><h2>실전 예시 {len(TONE_EXAMPLES)}종</h2><p>같은 상황을 AI가 쓴 글과 내 말투로 고친 글로 비교합니다.</p></div>
    </div>
{chr(10).join(ex_html)}
  </section>

  <section id="checklist">
    <div class="sechead">
      <span class="secnum">05</span>
      <div><h2>말투 세팅 체크리스트 {checks_total}개</h2><p>탭해서 체크하면 이 브라우저에 자동 저장됩니다.</p></div>
    </div>
{chr(10).join(groups_html)}
  </section>

{footer("index.html", "다른 자료 보기", "tone-guide.html")}
</main>
<script src="assets/app.js" defer></script>
</body>
</html>
"""
    )


# ---------------------------------------------------------------- 허브
def build_index():
    return (
        head(
            "AI 비서 자료 모음 | @ai_biseo_kr",
            "AI 자동화 지도 1탄 세팅 가이드, 실전 프롬프트 15선, 내 말투 학습 가이드 — 세 가지 자료를 한 곳에서 엽니다.",
            "index.html",
        )
        + f"""<body data-storage-key="aibiseo:index:v1">
{topbar("자료 모음", progress=False, meta_left="<b>3</b>가지 자료", meta_right="무료")}
<main class="wrap">
  <div class="hero">
    <span class="eyebrow">{SPARK}자료 모음</span>
    <h1>DM으로 받은<br /><em>세 가지 자료</em></h1>
    <p class="lead">AI·자동화로 혼자 서비스 만들고 운영하는 과정을 도식으로 정리합니다.<br />아래에서 필요한 자료를 바로 열어 보세요.</p>
  </div>

  <section style="margin-top:26px">
    <ul class="hublist">
      <li>
        <a class="hubcard" href="tone-guide.html">
          <span class="kicker">2탄 · 말투 가이드</span>
          <h2>내 말투, AI에게<br />그대로 학습시키는 법</h2>
          <p>3단계 공식 + 말투 추출 프롬프트 4개 + AI 말투 금지 표현 25개 + 실전 예시 5종</p>
          <span class="go">열기 →</span>
        </a>
      </li>
      <li>
        <a class="hubcard" href="guide-01.html">
          <span class="kicker">1탄 · 세팅 가이드</span>
          <h2>AI 자동화 지도 1탄<br />개발비 0원 세팅 가이드</h2>
          <p>6단계 흐름 + 체크리스트 24개(자동 저장) + 복붙 프롬프트 12개</p>
          <span class="go">열기 →</span>
        </a>
      </li>
      <li>
        <a class="hubcard" href="prompts-15.html">
          <span class="kicker">프롬프트 팩</span>
          <h2>실전 프롬프트 15선<br />+ 치트키 3가지</h2>
          <p>보고서·회의록·이메일·상세페이지·릴스 대본·엑셀 수식까지 복붙용</p>
          <span class="go">열기 →</span>
        </a>
      </li>
    </ul>
  </section>

{footer("tone-guide.html", "2탄 말투 가이드 보기", "index.html", show_hub=False)}
</main>
</body>
</html>
"""
    )


FAVICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">
  <rect width="32" height="32" rx="8" fill="#FBF8F1"/>
  <g stroke="#D96236" stroke-width="2.6" stroke-linecap="round">
    <path d="M16 5v7M16 20v7M5 16h7M20 16h7M8.5 8.5l4.5 4.5M19 19l4.5 4.5M23.5 8.5L19 13M13 19l-4.5 4.5"/>
  </g>
</svg>
"""

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "assets").mkdir(exist_ok=True)
    (OUT / "assets" / "favicon.svg").write_text(FAVICON, encoding="utf-8")
    (OUT / "guide-01.html").write_text(build_guide(), encoding="utf-8")
    (OUT / "prompts-15.html").write_text(build_prompts(), encoding="utf-8")
    (OUT / "tone-guide.html").write_text(build_tone(), encoding="utf-8")
    (OUT / "index.html").write_text(build_index(), encoding="utf-8")
    print("built", [p.name for p in OUT.iterdir()])
