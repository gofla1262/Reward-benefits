import io
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

DEFAULT_CUSTOMERS_FILE = "customers_데이터전처리.csv"
DEFAULT_EVENTS_FILE = "events_데이터전처리.csv"
DEFAULT_OFFERS_FILE = "offers_데이터 전처리.csv"

FONT_URL = "https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;700&display=swap"
FONT_FAMILY_CSS = "'Noto Sans KR', -apple-system, BlinkMacSystemFont, sans-serif"
FONT_FAMILY_PLOTLY = "Noto Sans KR, sans-serif"

INCOME_ORDER = [
    "$50k 미만",
    "$50k~$75k",
    "$75k~$100k",
    "$100k 이상",
    "Unknown",
]

AGE_ORDER = [
    "10~20대",
    "30대",
    "40대",
    "50대",
    "60대+",
    "Unknown",
]

OFFER_TYPE_ORDER = [
    "bogo",
    "discount",
    "informational",
]

OFFER_TYPE_RANK = {
    "bogo": 0,
    "discount": 1,
    "informational": 2,
}

OFFER_TYPE_PREFIX = {
    "bogo": "BOGO",
    "discount": "Discount",
    "informational": "Info",
}

OFFER_TYPE_COLORS = {
    "bogo": "#6B74AA",
    "discount": "#5B8A87",
    "informational": "#8B94B8",
}

# 01 -> 04 순서대로 연한 색에서 진한 색으로 단계 차이가 명확히 드러나는 인디고-슬레이트 팔레트
TAB3_STEP_STYLES = {
    "01": {
        "top_border": "#A2B0E0",
        "badge_bg": "#454F73",
        "badge_border": "#A2B0E0",
    },
    "02": {
        "top_border": "#7E8EC8",
        "badge_bg": "#384163",
        "badge_border": "#7E8EC8",
    },
    "03": {
        "top_border": "#5D6CB0",
        "badge_bg": "#2B324E",
        "badge_border": "#5D6CB0",
    },
    "04": {
        "top_border": "#3E4B94",
        "badge_bg": "#1F243B",
        "badge_border": "#5766B8",
    },
}


def _apply_executive_styles():
    """인디고-슬레이트 테마, 아이콘 폰트 보호, 사이드바/탭/업로더 스타일 및 반응형 캔버스 적용"""
    st.markdown(
        f"""
        <style>
        @import url('{FONT_URL}');

        :root {{
            --primary-color: #6B74AA;
        }}

        .stApp {{
            background-color: #2B3044;
            color: #F1F5F9;
            font-family: {FONT_FAMILY_CSS};
        }}

        /* 아이콘 span은 Material 폰트를 유지해 글자(keyboard_double_arrow_right 등) 노출 방지 */
        .stApp p, .stApp label, .stApp li,
        .stApp button:not([data-testid="stSidebarCollapseButton"]):not([data-testid="collapsedControl"]):not([data-testid="stSidebarCollapsedControl"]) {{
            font-family: {FONT_FAMILY_CSS};
        }}

        [data-testid="stIconMaterial"],
        .material-symbols-rounded,
        .material-symbols-outlined {{
            font-family: "Material Symbols Rounded", "Material Symbols Outlined" !important;
        }}

        /* 헤더 투명화 및 사이드바 열기/닫기 버튼 노출 */
        header[data-testid="stHeader"] {{
            background: transparent !important;
            border-bottom: none !important;
        }}

        [data-testid="stDecoration"] {{
            display: none !important;
        }}

        [data-testid="stSidebarCollapseButton"] {{
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
            visibility: visible !important;
            opacity: 1 !important;
            pointer-events: auto !important;
            color: #FFFFFF !important;
            background-color: #373E57 !important;
            border: 1px solid #6B74AA !important;
            border-radius: 8px !important;
            box-shadow: none !important;
            outline: none !important;
            z-index: 1000000 !important;
        }}

        [data-testid="stSidebarCollapseButton"]:focus,
        [data-testid="stSidebarCollapseButton"]:focus-visible,
        [data-testid="stSidebarCollapseButton"]:active {{
            box-shadow: none !important;
            outline: none !important;
        }}

        [data-testid="stSidebarCollapseButton"],
        [data-testid="stSidebarCollapseButton"] * {{
            box-shadow: none !important;
        }}

        [data-testid="stSidebarCollapseButton"] > *,
        [data-testid="stSidebarCollapseButton"] > div,
        [data-testid="stSidebarCollapseButton"] span {{
            border: none !important;
            background: transparent !important;
            background-color: transparent !important;
            outline: none !important;
        }}

        [data-testid="collapsedControl"],
        [data-testid="stSidebarCollapsedControl"] {{
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
            visibility: visible !important;
            opacity: 1 !important;
            pointer-events: auto !important;
            color: #FFFFFF !important;
            background-color: #373E57 !important;
            border: 1px solid #6B74AA !important;
            border-radius: 8px !important;
            box-shadow: none !important;
            outline: none !important;
            z-index: 1000000 !important;
        }}

        [data-testid="collapsedControl"] > *,
        [data-testid="stSidebarCollapsedControl"] > *,
        button[aria-label*="sidebar" i] > *,
        button[title*="sidebar" i] > * {{
            border: none !important;
            background: transparent !important;
            background-color: transparent !important;
            box-shadow: none !important;
            outline: none !important;
        }}

        /* 사이드바 배경 및 내부 요소 (차분한 남색-슬레이트 톤 통일 및 밀도 정돈) */
        .stApp [data-testid="stSidebar"],
        section[data-testid="stSidebar"],
        section[data-testid="stSidebar"] > div {{
            background-color: #25293A !important;
            background: #25293A !important;
            border-right: 1px solid #3D4561 !important;
            color: #E2E8F0 !important;
        }}

        section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {{
            padding-top: 0.65rem !important;
            padding-bottom: 0.9rem !important;
        }}

        section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {{
            gap: 0.38rem !important;
        }}

        section[data-testid="stSidebar"] hr {{
            margin-top: 0.4rem !important;
            margin-bottom: 0.4rem !important;
        }}

        section[data-testid="stSidebar"] h4 {{
            margin-top: 0.06rem !important;
            margin-bottom: 0.1rem !important;
            font-size: 12.5px !important;
            line-height: 1.3 !important;
        }}

        .stApp [data-testid="stSidebar"] label,
        .stApp [data-testid="stSidebar"] label p,
        .stApp [data-testid="stSidebar"] .stMarkdown p,
        .stApp [data-testid="stSidebar"] .stMarkdown h4,
        .stApp [data-testid="stSidebar"] [data-testid="stCaptionContainer"],
        .stApp [data-testid="stSidebar"] [data-testid="stCaptionContainer"] * {{
            color: #D6DCEB !important;
            font-size: 12px !important;
            line-height: 1.3 !important;
        }}

        /* 데이터 소스 안내 박스 */
        .stApp [data-testid="stSidebar"] [data-testid="stAlert"],
        .stApp [data-testid="stSidebar"] .stAlert,
        .stApp [data-testid="stSidebar"] [data-testid="stNotification"] {{
            background-color: #31374F !important;
            border: 1px solid #4A5273 !important;
            border-radius: 7px !important;
            padding: 5px 8px !important;
            min-height: 0 !important;
            text-align: center !important;
            justify-content: center !important;
        }}

        .stApp [data-testid="stSidebar"] [data-testid="stAlert"] > div,
        .stApp [data-testid="stSidebar"] .stAlert > div,
        .stApp [data-testid="stSidebar"] [data-testid="stNotification"] > div {{
            padding: 0 !important;
            min-height: 0 !important;
            gap: 5px !important;
            width: 100% !important;
            text-align: center !important;
            justify-content: center !important;
        }}

        .stApp [data-testid="stSidebar"] [data-testid="stAlert"] *,
        .stApp [data-testid="stSidebar"] [data-testid="stAlert"] p,
        .stApp [data-testid="stSidebar"] [data-testid="stAlert"] span,
        .stApp [data-testid="stSidebar"] [data-testid="stAlert"] div,
        .stApp [data-testid="stSidebar"] .stAlert *,
        .stApp [data-testid="stSidebar"] .stAlert p,
        .stApp [data-testid="stSidebar"] .stAlert span,
        .stApp [data-testid="stSidebar"] .stAlert div,
        .stApp [data-testid="stSidebar"] [data-testid="stNotification"] *,
        .stApp [data-testid="stSidebar"] [data-testid="stNotification"] p,
        .stApp [data-testid="stSidebar"] [data-testid="stNotification"] span,
        .stApp [data-testid="stSidebar"] [data-testid="stNotification"] div {{
            color: #E6EBF5 !important;
            background-color: transparent !important;
            font-size: 12px !important;
            line-height: 1.25 !important;
            text-align: center !important;
            justify-content: center !important;
        }}

        /* 전체 필터 초기화 버튼 */
        .stApp [data-testid="stSidebar"] .stButton > button {{
            background-color: #2E344B !important;
            background: #2E344B !important;
            color: #D8DFEE !important;
            border: 1px solid #4A5273 !important;
            border-radius: 7px !important;
            font-weight: 500 !important;
            font-size: 12px !important;
            line-height: 1.25 !important;
            min-height: 27px !important;
            padding: 3px 8px !important;
        }}

        .stApp [data-testid="stSidebar"] .stButton > button,
        .stApp [data-testid="stSidebar"] .stButton > button * {{
            font-size: 12px !important;
            line-height: 1.25 !important;
        }}

        .stApp [data-testid="stSidebar"] .stButton > button:hover {{
            background-color: #39405C !important;
            background: #39405C !important;
            color: #F8FAFC !important;
            border-color: #6B74AA !important;
        }}

        /* 사이드바 멀티셀렉트 입력박스 및 내부 요소 */
        section[data-testid="stSidebar"] [data-baseweb="select"],
        section[data-testid="stSidebar"] [data-baseweb="select"] > div,
        section[data-testid="stSidebar"] [data-baseweb="select"] > div > div {{
            background-color: #2D3348 !important;
            background: #2D3348 !important;
            border-color: #454E70 !important;
            color: #E2E8F0 !important;
        }}

        section[data-testid="stSidebar"] [data-baseweb="select"] > div:first-child {{
            background-color: #2D3348 !important;
            background: #2D3348 !important;
            border: 1px solid #454E70 !important;
            border-radius: 7px !important;
            padding: 2px 5px !important;
            min-height: 28px !important;
            color: #E2E8F0 !important;
        }}

        section[data-testid="stSidebar"] [data-baseweb="select"] input,
        section[data-testid="stSidebar"] [data-baseweb="select"] span,
        section[data-testid="stSidebar"] [data-baseweb="select"] div[role="button"] {{
            color: #E2E8F0 !important;
        }}

        section[data-testid="stSidebar"] [data-baseweb="select"] input {{
            background-color: transparent !important;
            font-size: 11px !important;
        }}

        section[data-testid="stSidebar"] [data-baseweb="tag"],
        section[data-testid="stSidebar"] span[data-baseweb="tag"],
        section[data-testid="stSidebar"] [data-baseweb="tag"] *,
        section[data-testid="stSidebar"] span[data-baseweb="tag"] * {{
            font-size: 11px !important;
            line-height: 1.15 !important;
        }}

        section[data-testid="stSidebar"] [data-baseweb="tag"],
        section[data-testid="stSidebar"] span[data-baseweb="tag"] {{
            background-color: #465075 !important;
            background: #465075 !important;
            border: 1px solid #6B74AA !important;
            border-radius: 4px !important;
            color: #E8ECF7 !important;
            height: 18px !important;
            min-height: 18px !important;
            padding: 0 4px !important;
            margin: 1.5px 2px 1.5px 0 !important;
            max-width: 100% !important;
        }}

        section[data-testid="stSidebar"] [data-baseweb="tag"] > span,
        section[data-testid="stSidebar"] span[data-baseweb="tag"] > span {{
            background-color: transparent !important;
            background: transparent !important;
            border: none !important;
            color: #E8ECF7 !important;
            padding: 0 1px 0 0 !important;
            margin: 0 !important;
        }}

        section[data-testid="stSidebar"] [data-baseweb="tag"] span[role="presentation"],
        section[data-testid="stSidebar"] [data-baseweb="tag"] > span:last-child {{
            margin-left: 2px !important;
            padding: 0 !important;
            display: inline-flex !important;
            align-items: center !important;
        }}

        section[data-testid="stSidebar"] [data-baseweb="tag"] svg {{
            color: #D8DFEE !important;
            fill: #D8DFEE !important;
            background-color: transparent !important;
            width: 10px !important;
            height: 10px !important;
        }}

        section[data-testid="stSidebar"] [data-baseweb="select"] svg {{
            color: #B4BDD6 !important;
            fill: #B4BDD6 !important;
            background-color: transparent !important;
        }}

        /* 사이드바 범위 슬라이더(st.select_slider) */
        section[data-testid="stSidebar"] [data-testid="stSlider"] [data-testid="stTickBarMin"],
        section[data-testid="stSidebar"] [data-testid="stSlider"] [data-testid="stTickBarMax"],
        section[data-testid="stSidebar"] [data-testid="stSlider"] div[data-testid="stThumbValue"] {{
            color: #9DA7C9 !important;
            font-size: 11px !important;
        }}

        section[data-testid="stSidebar"] [data-testid="stSlider"] div[role="slider"] {{
            background-color: #6B74AA !important;
            border: 2px solid #9DA7C9 !important;
            box-shadow: none !important;
        }}

        section[data-testid="stSidebar"] [data-baseweb="slider"] > div > div:nth-child(2) {{
            background-color: #6B74AA !important;
        }}

        section[data-testid="stSidebar"] [data-baseweb="slider"] > div > div:first-child {{
            background-color: #3D4561 !important;
        }}

        .stApp [data-testid="stSidebar"] input[type="checkbox"]:checked {{
            accent-color: #6B74AA;
        }}

        /* 탭 텍스트 및 활성 밑줄 정리 */
        button[role="tab"] p,
        button[role="tab"] span {{
            color: #E2E8F0 !important;
            opacity: 1 !important;
        }}

        button[role="tab"][aria-selected="true"] p,
        button[role="tab"][aria-selected="true"] span {{
            color: #7AA6CC !important;
            font-weight: 600 !important;
        }}

        [data-testid="stTabHighlight"] {{
            background-color: #7AA6CC !important;
        }}

        /* 데이터 업로드(stFileUploader) 드롭존 및 버튼 */
        [data-testid="stFileUploader"] label p,
        [data-testid="stFileUploader"] label span {{
            color: #F1F5F9 !important;
        }}

        [data-testid="stFileUploader"] section[data-testid="stFileUploaderDropzone"] {{
            background-color: #373E57 !important;
            border: 1px dashed #6B74AA !important;
            border-radius: 10px !important;
            color: #F1F5F9 !important;
        }}

        [data-testid="stFileUploader"] section[data-testid="stFileUploaderDropzone"] span,
        [data-testid="stFileUploader"] section[data-testid="stFileUploaderDropzone"] small,
        [data-testid="stFileUploader"] section[data-testid="stFileUploaderDropzone"] div {{
            color: #F1F5F9 !important;
        }}

        [data-testid="stFileUploader"] section[data-testid="stFileUploaderDropzone"] button {{
            background-color: #434C6D !important;
            color: #FFFFFF !important;
            border: 1px solid #8B94D4 !important;
            border-radius: 8px !important;
            position: relative !important;
            overflow: visible !important;
            white-space: nowrap !important;
        }}

        [data-testid="stFileUploader"] section[data-testid="stFileUploaderDropzone"] button:hover {{
            background-color: #535E87 !important;
            border-color: #A6B0F0 !important;
        }}

        /* 일반 버튼 및 상세 보기 버튼 스타일 */
        .stButton > button:not([data-testid="stSidebarCollapseButton"]):not([data-testid="collapsedControl"]):not([data-testid="stSidebarCollapsedControl"]),
        .stButton > button[kind="secondary"]:not([data-testid="stSidebarCollapseButton"]):not([data-testid="collapsedControl"]):not([data-testid="stSidebarCollapsedControl"]),
        .stButton > button[kind="primary"]:not([data-testid="stSidebarCollapseButton"]):not([data-testid="collapsedControl"]):not([data-testid="stSidebarCollapsedControl"]) {{
            background-color: #434C6D !important;
            background: #434C6D !important;
            color: #FFFFFF !important;
            border: 1px solid #8B94D4 !important;
            border-radius: 8px !important;
            font-weight: 600 !important;
        }}

        .stButton > button:not([data-testid="stSidebarCollapseButton"]):not([data-testid="collapsedControl"]):not([data-testid="stSidebarCollapsedControl"]):hover,
        .stButton > button[kind="secondary"]:not([data-testid="stSidebarCollapseButton"]):not([data-testid="collapsedControl"]):not([data-testid="stSidebarCollapsedControl"]):hover,
        .stButton > button[kind="primary"]:not([data-testid="stSidebarCollapseButton"]):not([data-testid="collapsedControl"]):not([data-testid="stSidebarCollapsedControl"]):hover {{
            background-color: #535E87 !important;
            background: #535E87 !important;
            color: #FFFFFF !important;
            border-color: #A6B0F0 !important;
        }}

        /* 반응형 메인 캔버스 */
        .block-container {{
            width: 100%;
            max-width: 100%;
            padding-top: 2.2rem;
            padding-bottom: 2.5rem;
            box-sizing: border-box;
        }}

        @media (max-width: 767px) {{
            [data-testid="stHorizontalBlock"] {{
                flex-direction: column !important;
                gap: 0.9rem !important;
            }}

            [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {{
                width: 100% !important;
                flex: 1 1 100% !important;
                min-width: 100% !important;
            }}
        }}

        .exec-header-sub {{
            color: #C4CAE0;
            font-size: 0.92rem;
            font-weight: 400;
            margin-top: -0.35rem;
            margin-bottom: 1.0rem;
        }}

        .kpi-grid-row > div[data-testid="stHorizontalBlock"] {{
            align-items: stretch;
        }}

        .kpi-grid-row > div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {{
            display: flex;
        }}

        .kpi-box {{
            width: 100%;
            height: 132px;
            box-sizing: border-box;
            background-color: #373E57;
            border: 1px solid #4A5273;
            border-radius: 10px;
            padding: 14px 16px;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            box-shadow: 0 1px 3px rgba(0, 0, 0, 0.16);
        }}

        .kpi-box-accent {{
            background-color: #373E57;
            border: 1px solid #4A5273;
            border-radius: 10px;
        }}

        .kpi-box-label {{
            font-size: 0.82rem;
            font-weight: 700;
            color: #C4CAE0;
            line-height: 1.25;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }}

        .kpi-box-value {{
            font-size: 1.55rem;
            font-weight: 700;
            color: #FFFFFF;
            line-height: 1.2;
            margin: 2px 0;
        }}

        .kpi-box-sub {{
            font-size: 0.75rem;
            font-weight: 400;
            color: #C4CAE0;
            line-height: 1.25;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }}

        /* 탭1 하단 인사이트 3개 카드 높이 및 기준선 완전 통일 */
        .tab1-insight-row > div[data-testid="stHorizontalBlock"] {{
            align-items: stretch !important;
        }}

        .tab1-insight-row > div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {{
            display: flex !important;
            flex-direction: column !important;
            min-width: 0 !important;
        }}

        .tab1-insight-row > div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] > div,
        .tab1-insight-row > div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] > div > div,
        .tab1-insight-row > div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] > div > div > div,
        .tab1-insight-row [data-testid="stVerticalBlock"],
        .tab1-insight-row [data-testid="stMarkdownContainer"] {{
            flex: 1 1 auto !important;
            height: 100% !important;
            display: flex !important;
            flex-direction: column !important;
            width: 100% !important;
            min-width: 0 !important;
        }}

        .tab1-insight-box {{
            flex: 1 1 auto;
            width: 100%;
            min-height: 158px;
            height: 100%;
            box-sizing: border-box;
            background-color: #373E57;
            border: 1px solid #4A5273;
            border-radius: 10px;
            padding: 15px 18px;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            gap: 6px;
            box-shadow: 0 1px 3px rgba(0, 0, 0, 0.16);
            overflow-wrap: break-word;
            word-break: keep-all;
        }}

        .tab1-insight-kicker {{
            font-size: 0.78rem;
            font-weight: 700;
            color: #C4CAE0;
            letter-spacing: 0.01em;
            line-height: 1.25;
        }}

        .tab1-insight-num-row {{
            display: flex;
            align-items: baseline;
            flex-wrap: wrap;
            gap: 6px 10px;
            line-height: 1.2;
        }}

        .tab1-insight-num-primary {{
            font-size: 1.32rem;
            font-weight: 700;
            color: #FFFFFF;
            line-height: 1.2;
        }}

        .tab1-insight-num-secondary {{
            font-size: 0.98rem;
            font-weight: 700;
            color: #9DA6E0;
            line-height: 1.2;
        }}

        .tab1-insight-desc {{
            margin-top: auto;
            font-size: 0.84rem;
            line-height: 1.42;
            color: #E2E8F0;
            word-break: keep-all;
            overflow-wrap: break-word;
        }}

        div[data-testid="stVerticalBlockBorderWrapper"] {{
            background-color: #373E57;
            border-color: #4A5273 !important;
            border-radius: 10px;
        }}

        /* 탭1 하단 좌·우 차트 상단 기준선 고정 */
        .tab1-bottom-row > div[data-testid="stHorizontalBlock"] {{
            align-items: flex-start !important;
        }}

        .tab1-bottom-row > div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] > div {{
            height: auto !important;
            display: flex !important;
            flex-direction: column !important;
            justify-content: flex-start !important;
        }}

        .tab1-chart-head {{
            min-height: 4.9rem !important;
            margin-bottom: 0.35rem;
            display: flex;
            flex-direction: column;
            justify-content: flex-start;
        }}

        .tab1-chart-head .tab1-head-title {{
            font-size: 1.35rem;
            font-weight: 700;
            color: #F1F5F9;
            margin: 0 0 0.25rem 0;
            padding: 0;
            line-height: 1.28;
        }}

        .tab1-chart-head .tab1-head-sub {{
            font-size: 0.85rem;
            font-weight: 400;
            color: #C4CAE0;
            margin: 0;
            padding: 0;
            line-height: 1.35;
        }}

        /* 탭2 2x2 카드 같은 행 좌·우 카드 외곽선 아랫변과 버튼 위치 통일 */
        .tab2-mix-row {{
            margin-bottom: 1rem;
        }}

        .tab2-mix-row > div[data-testid="stHorizontalBlock"] {{
            align-items: stretch !important;
        }}

        .tab2-mix-row > div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {{
            display: flex !important;
            flex-direction: column !important;
            min-width: 0 !important;
        }}

        .tab2-mix-row > div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] > div,
        .tab2-mix-row > div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] > div > div,
        .tab2-mix-row > div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] > div > div > div,
        .tab2-mix-row > div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] [data-testid="stVerticalBlockBorderWrapper"],
        .tab2-mix-row > div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] [data-testid="stVerticalBlockBorderWrapper"] > div,
        .tab2-mix-row > div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] [data-testid="stVerticalBlockBorderWrapper"] > div > div,
        .tab2-mix-row > div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] [data-testid="stVerticalBlockBorderWrapper"] > div > div > div,
        .tab2-mix-row > div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stVerticalBlock"] {{
            flex: 1 1 auto !important;
            height: 100% !important;
            display: flex !important;
            flex-direction: column !important;
            min-width: 0 !important;
        }}

        .tab2-mix-row > div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stCaptionContainer"] {{
            margin-top: 0 !important;
            padding-bottom: 0.35rem !important;
        }}

        .tab2-mix-row > div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stButton"] {{
            margin-top: auto !important;
            width: 100% !important;
        }}

        .tab1-compact-gap {{
            height: 0.5rem;
        }}

        .tab3-action-row {{
            margin-top: 0;
            margin-bottom: 1.25rem;
        }}

        .tab3-action-row:last-child {{
            margin-bottom: 0;
        }}

        .tab3-action-row > div[data-testid="stHorizontalBlock"] {{
            align-items: stretch;
        }}

        .tab3-action-row > div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {{
            display: flex;
            flex-direction: column;
            min-width: 0;
        }}

        .tab3-action-row > div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] > div,
        .tab3-action-row > div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] > div > div,
        .tab3-action-row [data-testid="stMarkdownContainer"] {{
            flex: 1;
            display: flex;
            flex-direction: column;
            width: 100% !important;
            max-width: 100% !important;
            min-width: 0 !important;
        }}

        .tab3-action-row [data-testid="stMarkdownContainer"] p {{
            margin-bottom: 0 !important;
        }}

        .tab3-action-card {{
            flex: 1;
            width: 100%;
            height: 100%;
            box-sizing: border-box;
            background-color: #373E57;
            border: 1px solid #4A5273;
            border-top: 4px solid #6B74AA;
            border-radius: 10px;
            padding: 18px 20px;
            display: flex;
            flex-direction: column;
            justify-content: flex-start;
            gap: 12px;
            box-shadow: 0 2px 5px rgba(0, 0, 0, 0.18);
        }}

        .tab3-card-header {{
            height: 68px;
            min-height: 68px;
            max-height: 68px;
            box-sizing: border-box;
            display: flex;
            align-items: center;
            gap: 10px;
            padding-bottom: 10px;
            border-bottom: 1px solid #4A5273;
            min-width: 0;
        }}

        .tab3-card-badge {{
            flex-shrink: 0;
            background-color: #2D3348;
            border: 1px solid #6B74AA;
            color: #FFFFFF;
            font-size: 0.76rem;
            font-weight: 700;
            border-radius: 6px;
            padding: 3px 8px;
            line-height: 1.35;
            margin-top: 0;
        }}

        .tab3-card-title {{
            flex: 1;
            min-width: 0;
            font-size: 0.98rem;
            font-weight: 700;
            color: #FFFFFF;
            line-height: 1.35;
            margin: 0;
            word-break: break-word;
        }}

        .tab3-card-body {{
            flex: 1;
            display: flex;
            flex-direction: column;
            justify-content: flex-start;
            gap: 10px;
            min-width: 0;
        }}

        .tab3-item-row {{
            flex: 0 0 88px;
            height: 88px;
            min-height: 88px;
            max-height: 88px;
            width: 100%;
            box-sizing: border-box;
            display: flex;
            flex-direction: column;
            justify-content: flex-start;
            background-color: #2D3348;
            border: 1px solid rgba(196, 202, 224, 0.14);
            border-radius: 8px;
            padding: 9px 12px;
            font-size: 0.86rem;
            line-height: 1.48;
            color: #F1F5F9;
            word-break: break-word;
        }}

        .tab3-item-tag {{
            display: inline-block;
            font-weight: 700;
            color: #FFFFFF;
            margin-right: 4px;
        }}

        hr {{
            border-color: #4A5273;
            margin-top: 1.25rem;
            margin-bottom: 1.25rem;
        }}

        section[data-testid="stSidebar"] .st-emotion-cache-il56v5,
        section[data-testid="stSidebar"] .st-emotion-cache-il56v5 *,
        section[data-testid="stSidebar"] [data-baseweb="tag"] .st-emotion-cache-il56v5,
        section[data-testid="stSidebar"] [data-baseweb="tag"] .st-emotion-cache-il56v5 * {{
            font-size: 11px !important;
            line-height: 1.15 !important;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def _style_plotly_fig(fig, height=380, margin=None):
    """인디고-슬레이트 차트 테마 및 Noto Sans KR 폰트를 Plotly 차트에 적용"""
    if margin is None:
        margin = dict(l=20, r=20, t=38, b=28)
    fig.update_layout(
        height=height,
        margin=margin,
        font=dict(family=FONT_FAMILY_PLOTLY, size=12, color="#F1F5F9"),
        paper_bgcolor="#373E57",
        plot_bgcolor="#2D3348",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            font=dict(family=FONT_FAMILY_PLOTLY, size=11, color="#F1F5F9"),
            bgcolor="rgba(55, 62, 87, 0.92)",
        ),
        hoverlabel=dict(
            bgcolor="#232738",
            bordercolor="#6B74AA",
            font=dict(family=FONT_FAMILY_PLOTLY, size=12, color="#FFFFFF"),
        ),
    )
    fig.update_xaxes(
        gridcolor="#4A5273",
        linecolor="#4A5273",
        tickfont=dict(color="#C4CAE0"),
        title_font=dict(color="#C4CAE0"),
    )
    fig.update_yaxes(
        gridcolor="#4A5273",
        linecolor="#4A5273",
        tickfont=dict(color="#C4CAE0"),
        title_font=dict(color="#C4CAE0"),
    )
    return fig


def _read_csv_from_source(uploaded_file, fallback_path):
    """업로드된 파일(메모리 바이트)이 있으면 읽고, 없으면 기본 경로 CSV를 읽음 (디스크 저장 안 함)"""
    if uploaded_file is not None:
        raw_bytes = uploaded_file.getvalue()
        return pd.read_csv(io.BytesIO(raw_bytes))
    return pd.read_csv(fallback_path)


def init_session_state(
    customers_path=DEFAULT_CUSTOMERS_FILE,
    events_path=DEFAULT_EVENTS_FILE,
    offers_path=DEFAULT_OFFERS_FILE,
):
    """세션 상태 초기화 (업로드 파일 우선 로드 또는 기본 내장 데이터 로드)"""
    if "filter_reset_seq" not in st.session_state:
        st.session_state["filter_reset_seq"] = 0

    uploaded_events = st.session_state.get("upload_file")
    uploaded_fingerprint = (
        f"{uploaded_events.name}:{uploaded_events.size}"
        if uploaded_events is not None
        else None
    )

    if "last_upload_fingerprint" not in st.session_state:
        st.session_state["last_upload_fingerprint"] = uploaded_fingerprint
    elif st.session_state["last_upload_fingerprint"] != uploaded_fingerprint:
        st.session_state["last_upload_fingerprint"] = uploaded_fingerprint
        st.session_state["filter_reset_seq"] += 1
        for k in [
            "flt_offer_type",
            "flt_channels_str",
            "flt_income_tier",
            "flt_age_group",
        ]:
            st.session_state.pop(k, None)

    is_uploaded = uploaded_events is not None
    expected_source = "사용자 업로드 데이터" if is_uploaded else "기본 내장 데이터"

    if (
        "df_customers" not in st.session_state
        or st.session_state.get("data_source") != expected_source
    ):
        st.session_state["df_customers"] = pd.read_csv(customers_path)
        st.session_state["df_events"] = _read_csv_from_source(
            uploaded_events, events_path
        )
        st.session_state["df_offers"] = pd.read_csv(offers_path)
        st.session_state["data_source"] = expected_source
    elif is_uploaded:
        st.session_state["df_events"] = _read_csv_from_source(
            uploaded_events, events_path
        )


def _get_ordered_options(series, custom_order):
    """실제 데이터에 존재하는 값만 지정된 순서대로 정렬해 반환"""
    if series is None or len(series) == 0:
        return [item for item in custom_order if item != "Unknown"] if "Unknown" in custom_order else []
    present = set(series.dropna().astype(str).unique())
    ordered = [item for item in custom_order if item in present]
    extras = sorted(present - set(ordered))
    return ordered + extras


def _get_channel_options(offers_df):
    """offers['channels_str']에 존재하는 값 목록 반환"""
    if offers_df is None or len(offers_df) == 0 or "channels_str" not in offers_df.columns:
        return []
    cleaned = (
        offers_df["channels_str"]
        .dropna()
        .astype(str)
        .str.strip()
    )
    present = {val for val in cleaned.unique() if val != ""}
    return sorted(present)


def _sanitize_multiselect_state(widget_key, valid_options):
    """옵션 변경 시 현재 선택 상태를 안전하게 유지"""
    if widget_key not in st.session_state:
        st.session_state[widget_key] = list(valid_options)
    else:
        st.session_state[widget_key] = [
            val for val in st.session_state[widget_key] if val in valid_options
        ]
    return st.session_state[widget_key]


def _sanitize_slider_range_state(widget_key, valid_options):
    """범위 슬라이더 상태를 유효 옵션 범위 (first_opt, last_opt)로 안전하게 유지"""
    if not valid_options:
        st.session_state[widget_key] = (None, None)
        return (None, None)
    first_opt = valid_options[0]
    last_opt = valid_options[-1]
    cur = st.session_state.get(widget_key)
    if not isinstance(cur, (tuple, list)) or len(cur) != 2:
        st.session_state[widget_key] = (first_opt, last_opt)
        return (first_opt, last_opt)
    start_val, end_val = cur[0], cur[1]
    if start_val not in valid_options:
        start_val = first_opt
    if end_val not in valid_options:
        end_val = last_opt
    start_idx = valid_options.index(start_val)
    end_idx = valid_options.index(end_val)
    if start_idx > end_idx:
        start_idx, end_idx = end_idx, start_idx
    st.session_state[widget_key] = (valid_options[start_idx], valid_options[end_idx])
    return st.session_state[widget_key]


def _expand_slider_range(valid_options, range_val):
    """(start_val, end_val) 구간의 시작 인덱스부터 끝 인덱스까지의 항목 리스트 반환"""
    if not valid_options or not isinstance(range_val, (tuple, list)) or len(range_val) != 2:
        return []
    start_val, end_val = range_val[0], range_val[1]
    if start_val not in valid_options or end_val not in valid_options:
        return list(valid_options)
    start_idx = valid_options.index(start_val)
    end_idx = valid_options.index(end_val)
    if start_idx > end_idx:
        start_idx, end_idx = end_idx, start_idx
    return list(valid_options[start_idx : end_idx + 1])


def reset_filters():
    """모든 필터 위젯(flt_*)을 기본값으로 초기화"""
    customers_df = st.session_state["df_customers"]
    offers_df = st.session_state["df_offers"]

    offer_type_opts = _get_ordered_options(
        offers_df["offer_type"] if "offer_type" in offers_df.columns else pd.Series(dtype="object"),
        OFFER_TYPE_ORDER,
    )
    channel_opts = _get_channel_options(offers_df)
    income_opts = _get_ordered_options(
        customers_df["income_tier"] if "income_tier" in customers_df.columns else pd.Series(dtype="object"),
        INCOME_ORDER,
    )
    age_opts = _get_ordered_options(
        customers_df["age_group"] if "age_group" in customers_df.columns else pd.Series(dtype="object"),
        AGE_ORDER,
    )

    st.session_state["flt_offer_type"] = list(offer_type_opts)
    st.session_state["flt_channels_str"] = list(channel_opts)
    st.session_state["flt_income_tier"] = (
        (income_opts[0], income_opts[-1]) if income_opts else (None, None)
    )
    st.session_state["flt_age_group"] = (
        (age_opts[0], age_opts[-1]) if age_opts else (None, None)
    )


def _safe_series(df, col_name, default_val=None):
    """컬럼이 없거나 DataFrame이 비어 있을 때 안전하게 Series 반환"""
    if df is None or len(df) == 0:
        return pd.Series([], index=df.index if df is not None else [], dtype="object")
    if col_name in df.columns:
        return df[col_name]
    return pd.Series([default_val] * len(df), index=df.index, dtype="object")


def _ensure_offer_id_col(df):
    """DataFrame이 비어 있거나 컬럼이 없더라도 'offer_id' 컬럼을 안전하게 보장"""
    if df is None:
        return pd.DataFrame(columns=["offer_id"])
    out = df.copy()
    if "offer_id" not in out.columns:
        out["offer_id"] = pd.Series([None] * len(out), index=out.index, dtype="object")
    return out


def render_sidebar():
    """사이드바 UI 렌더링 및 필터링된 데이터프레임/요약 지표 반환"""
    init_session_state()

    customers = st.session_state["df_customers"]
    events = st.session_state["df_events"]
    offers = st.session_state["df_offers"]
    data_source = st.session_state["data_source"]

    offer_type_opts = _get_ordered_options(
        offers["offer_type"] if "offer_type" in offers.columns else pd.Series(dtype="object"),
        OFFER_TYPE_ORDER,
    )
    channel_opts = _get_channel_options(offers)
    income_all_opts = _get_ordered_options(
        customers["income_tier"] if "income_tier" in customers.columns else pd.Series(dtype="object"),
        INCOME_ORDER,
    )
    age_all_opts = _get_ordered_options(
        customers["age_group"] if "age_group" in customers.columns else pd.Series(dtype="object"),
        AGE_ORDER,
    )

    _sanitize_multiselect_state("flt_offer_type", offer_type_opts)
    _sanitize_multiselect_state("flt_channels_str", channel_opts)
    default_income_range = _sanitize_slider_range_state("flt_income_tier", income_all_opts)
    default_age_range = _sanitize_slider_range_state("flt_age_group", age_all_opts)

    with st.sidebar:
        badge_label = (
            "사용자 업로드 데이터"
            if data_source == "사용자 업로드 데이터"
            else "기본 내장 데이터"
        )
        st.info(f"**데이터 소스:** {badge_label}")

        st.button(
            "전체 필터 초기화",
            key="flt_reset_btn",
            on_click=reset_filters,
            use_container_width=True,
        )

        st.divider()

        st.markdown("#### 핵심 분석 필터")

        selected_offer_types = st.multiselect(
            "오퍼 유형 (offer_type)",
            options=offer_type_opts,
            key="flt_offer_type",
            placeholder="오퍼 유형을 선택하세요",
        )

        selected_channels = st.multiselect(
            "채널 조합 (channels_str)",
            options=channel_opts,
            key="flt_channels_str",
            placeholder="채널 조합을 선택하세요",
        )

        st.divider()

        st.markdown("#### 세그먼트 필터")

        if len(income_all_opts) >= 2:
            selected_income_range = st.select_slider(
                "소득 구간 (income_tier)",
                options=income_all_opts,
                value=default_income_range,
                key="flt_income_tier",
            )
            selected_income = _expand_slider_range(income_all_opts, selected_income_range)
        elif len(income_all_opts) == 1:
            selected_income = list(income_all_opts)
        else:
            selected_income = []

        if len(age_all_opts) >= 2:
            selected_age_range = st.select_slider(
                "연령대 (age_group)",
                options=age_all_opts,
                value=default_age_range,
                key="flt_age_group",
            )
            selected_age = _expand_slider_range(age_all_opts, selected_age_range)
        elif len(age_all_opts) == 1:
            selected_age = list(age_all_opts)
        else:
            selected_age = []

        empty_filter_selected = (
            (len(income_all_opts) > 0 and len(selected_income) == 0)
            or (len(age_all_opts) > 0 and len(selected_age) == 0)
            or (len(offer_type_opts) > 0 and len(selected_offer_types) == 0)
            or (len(channel_opts) > 0 and len(selected_channels) == 0)
        )
        if empty_filter_selected:
            st.warning(
                "선택된 필터 항목이 비어 있습니다. "
                "최소 1개 이상 선택하거나 [전체 필터 초기화]를 눌러주세요."
            )

        if empty_filter_selected:
            filtered_customers = customers.iloc[0:0].copy()
            filtered_offers = _ensure_offer_id_col(offers.iloc[0:0].copy())
            filtered_events = _ensure_offer_id_col(events.iloc[0:0].copy())
            selected_customers_cnt = 0
            selected_offers_cnt = 0
            valid_offer_sent_cnt = 0
        else:
            cust_income = _safe_series(customers, "income_tier", "Unknown").astype(str)
            cust_age = _safe_series(customers, "age_group", "Unknown").astype(str)
            cust_mask = pd.Series([True] * len(customers), index=customers.index)
            if len(income_all_opts) > 0:
                cust_mask = cust_mask & cust_income.isin(selected_income)
            if len(age_all_opts) > 0:
                cust_mask = cust_mask & cust_age.isin(selected_age)
            filtered_customers = customers.loc[cust_mask].copy()

            offers_safe = _ensure_offer_id_col(offers)
            if len(offers_safe) > 0:
                off_mask = pd.Series([True] * len(offers_safe), index=offers_safe.index)
                if "offer_type" in offers_safe.columns and len(offer_type_opts) > 0:
                    off_mask = off_mask & offers_safe["offer_type"].astype(str).isin(
                        selected_offer_types
                    )
                if "channels_str" in offers_safe.columns and len(channel_opts) > 0:
                    ch_clean = offers_safe["channels_str"].fillna("").astype(str).str.strip()
                    off_mask = off_mask & ch_clean.isin(selected_channels)
                filtered_offers = offers_safe.loc[off_mask].copy()
            else:
                filtered_offers = offers_safe.copy()

            valid_customer_ids = set(
                _safe_series(filtered_customers, "customer_id").dropna()
            )
            valid_offer_ids = set(_safe_series(filtered_offers, "offer_id").dropna())

            ev_offer_id = _safe_series(events, "offer_id")
            ev_customer_id = _safe_series(events, "customer_id")
            ev_event = _safe_series(events, "event", "")

            offer_event_mask = ev_offer_id.isin(valid_offer_ids)
            non_offer_tx_mask = ev_offer_id.isna() & (ev_event == "transaction")
            event_mask = ev_customer_id.isin(valid_customer_ids) & (
                offer_event_mask | non_offer_tx_mask
            )

            filtered_events = (
                events.loc[event_mask].copy()
                if len(events) > 0
                else events.iloc[0:0].copy()
            )
            filtered_events = _ensure_offer_id_col(filtered_events)

            received_mask = (
                (ev_event == "offer received")
                & ev_customer_id.isin(valid_customer_ids)
                & ev_offer_id.isin(valid_offer_ids)
            )

            selected_customers_cnt = int(
                _safe_series(filtered_customers, "customer_id").nunique()
            )
            selected_offers_cnt = int(
                _safe_series(filtered_offers, "offer_id").nunique()
            )
            valid_offer_sent_cnt = int(received_mask.sum()) if len(events) > 0 else 0

        st.divider()
        st.caption("적용 모수 요약")
        st.markdown(
            f"**선택 고객 {selected_customers_cnt:,}명 · "
            f"선택 오퍼 {selected_offers_cnt:,}개 · "
            f"유효 발송 {valid_offer_sent_cnt:,}건**"
        )

    return {
        "filtered_customers": filtered_customers,
        "filtered_events": filtered_events,
        "filtered_offers": filtered_offers,
        "selected_customers_cnt": selected_customers_cnt,
        "selected_offers_cnt": selected_offers_cnt,
        "valid_offer_sent_cnt": valid_offer_sent_cnt,
        "active_filters": {
            "offer_type": selected_offer_types,
            "channels_str": selected_channels,
            "income_tier": selected_income,
            "age_group": selected_age,
        },
    }


def _prepare_joined_events(filtered_events, filtered_offers):
    """events와 offers를 offer_id로 조인하고 duration_hours 및 숫자형 time 준비"""
    if filtered_events is None or len(filtered_events) == 0:
        return pd.DataFrame(
            columns=["customer_id", "event", "time", "offer_id", "reward", "amount", "time_num"]
        )

    if "event" not in filtered_events.columns or "time" not in filtered_events.columns:
        return pd.DataFrame(
            columns=["customer_id", "event", "time", "offer_id", "reward", "amount", "time_num"]
        )

    ev = _ensure_offer_id_col(filtered_events)
    if "customer_id" not in ev.columns:
        ev["customer_id"] = None

    offers_safe = _ensure_offer_id_col(filtered_offers)
    offer_cols = [
        col
        for col in [
            "offer_id",
            "offer_type",
            "reward",
            "difficulty",
            "duration",
            "duration_hours",
            "channels_str",
        ]
        if col in offers_safe.columns
    ]

    if len(offers_safe) > 0 and "offer_id" in offer_cols:
        offers_meta = offers_safe[offer_cols].drop_duplicates(subset=["offer_id"]).copy()
        if "duration_hours" not in offers_meta.columns and "duration" in offers_meta.columns:
            offers_meta["duration_hours"] = (
                pd.to_numeric(offers_meta["duration"], errors="coerce") * 24.0
            )
        elif "duration_hours" in offers_meta.columns:
            offers_meta["duration_hours"] = pd.to_numeric(
                offers_meta["duration_hours"], errors="coerce"
            )
            if "duration" in offers_meta.columns:
                fallback_hours = (
                    pd.to_numeric(offers_meta["duration"], errors="coerce") * 24.0
                )
                offers_meta["duration_hours"] = offers_meta["duration_hours"].fillna(
                    fallback_hours
                )
        ev = ev.merge(
            offers_meta, on="offer_id", how="left", suffixes=("", "_offer")
        )
        for col in [
            "offer_type",
            "reward",
            "difficulty",
            "duration",
            "duration_hours",
            "channels_str",
        ]:
            off_col = col + "_offer"
            if off_col in ev.columns:
                if col in ev.columns:
                    ev[col] = ev[col].fillna(ev[off_col])
                else:
                    ev[col] = ev[off_col]
                ev = ev.drop(columns=[off_col])
    else:
        for col in [
            "offer_type",
            "reward",
            "difficulty",
            "duration",
            "duration_hours",
            "channels_str",
        ]:
            if col not in ev.columns:
                ev[col] = None

    ev["time_num"] = pd.to_numeric(ev["time"], errors="coerce")
    return _ensure_offer_id_col(ev)


def _compute_genuine_conversion_rate(filtered_events, filtered_offers):
    """
    오퍼 열람(offer viewed) 후 유효기간(duration_hours) 내 완료/결제 진성 전환율 계산.
    """
    ev = _prepare_joined_events(filtered_events, filtered_offers)
    if len(ev) == 0:
        return 0.0, 0, 0

    views_df = (
        ev[ev["event"] == "offer viewed"]
        .dropna(subset=["customer_id", "time_num"])
        .reset_index(drop=True)
    )
    denom_views = int(len(views_df))
    if denom_views == 0:
        return 0.0, 0, 0

    views_df["view_id"] = views_df.index

    bd_views = views_df[
        views_df["offer_type"].isin(["bogo", "discount"])
        & views_df["offer_id"].notna()
        & views_df["duration_hours"].notna()
    ][["view_id", "customer_id", "offer_id", "time_num", "duration_hours"]].rename(
        columns={"time_num": "view_time"}
    )

    comps_df = ev[ev["event"] == "offer completed"].dropna(
        subset=["customer_id", "offer_id", "time_num"]
    )[["customer_id", "offer_id", "time_num"]].rename(columns={"time_num": "comp_time"})

    bd_converted_ids = set()
    if len(bd_views) > 0 and len(comps_df) > 0:
        bd_merged = bd_views.merge(comps_df, on=["customer_id", "offer_id"], how="inner")
        if len(bd_merged) > 0:
            delta_comp = bd_merged["comp_time"] - bd_merged["view_time"]
            bd_valid = bd_merged[
                (delta_comp >= 0) & (delta_comp <= bd_merged["duration_hours"])
            ]
            bd_converted_ids = set(bd_valid["view_id"].unique())

    info_views = views_df[
        (views_df["offer_type"] == "informational") & views_df["duration_hours"].notna()
    ][["view_id", "customer_id", "time_num", "duration_hours"]].rename(
        columns={"time_num": "view_time"}
    )

    tx_df = ev[ev["event"] == "transaction"].dropna(subset=["customer_id", "time_num"])[
        ["customer_id", "time_num"]
    ].rename(columns={"time_num": "tx_time"})

    info_converted_ids = set()
    if len(info_views) > 0 and len(tx_df) > 0:
        info_merged = info_views.merge(tx_df, on="customer_id", how="inner")
        if len(info_merged) > 0:
            delta_tx = info_merged["tx_time"] - info_merged["view_time"]
            info_valid = info_merged[
                (delta_tx >= 0) & (delta_tx <= info_merged["duration_hours"])
            ]
            info_converted_ids = set(info_valid["view_id"].unique())

    converted_count = int(len(bd_converted_ids | info_converted_ids))
    converted_count = max(0, min(converted_count, denom_views))

    rate_pct = (converted_count / denom_views) * 100.0
    rate_pct = max(0.0, min(rate_pct, 100.0))
    return rate_pct, converted_count, denom_views


def _format_short_num(val):
    """표시 라벨용 간결한 숫자 포맷"""
    num = pd.to_numeric(val, errors="coerce")
    if pd.isna(num):
        return "0"
    if float(num).is_integer():
        return str(int(num))
    return f"{float(num):.1f}"


def _compute_offer_id_metrics(filtered_events, filtered_offers):
    """
    offer_type 그룹별로 개별 offer_id의 열람율, 진성 완료율, 지급 리워드 총액 및 메타데이터 산출.
    """
    ev = _prepare_joined_events(filtered_events, filtered_offers)
    if len(ev) == 0 or "offer_id" not in ev.columns:
        return pd.DataFrame()

    offer_event_ev = ev[ev["offer_id"].notna()].copy()
    if len(offer_event_ev) == 0 or "offer_id" not in offer_event_ev.columns:
        return pd.DataFrame()

    rec_ev = offer_event_ev[offer_event_ev["event"] == "offer received"]
    rec_series = (
        rec_ev.groupby("offer_id", dropna=False).size()
        if len(rec_ev) > 0 and "offer_id" in rec_ev.columns
        else pd.Series(dtype="int64")
    )

    comp_ev = offer_event_ev[offer_event_ev["event"] == "offer completed"].copy()
    if len(comp_ev) > 0 and "offer_id" in comp_ev.columns:
        comp_ev["paid_reward_num"] = pd.to_numeric(
            comp_ev["reward"], errors="coerce"
        ).fillna(0.0)
        comp_cnt_series = comp_ev.groupby("offer_id", dropna=False).size()
        paid_sum_series = comp_ev.groupby("offer_id", dropna=False)["paid_reward_num"].sum()
    else:
        comp_cnt_series = pd.Series(dtype="int64")
        paid_sum_series = pd.Series(dtype="float64")

    views_df = (
        ev[ev["event"] == "offer viewed"]
        .dropna(subset=["customer_id", "time_num"])
        .reset_index(drop=True)
    )
    views_df["view_id"] = views_df.index
    valid_views = (
        views_df[views_df["offer_id"].notna()]
        if "offer_id" in views_df.columns
        else pd.DataFrame()
    )
    vw_series = (
        valid_views.groupby("offer_id", dropna=False)["view_id"].nunique()
        if len(valid_views) > 0
        else pd.Series(dtype="int64")
    )

    bd_views = (
        views_df[
            views_df["offer_type"].isin(["bogo", "discount"])
            & views_df["offer_id"].notna()
            & views_df["duration_hours"].notna()
        ][["view_id", "customer_id", "offer_id", "time_num", "duration_hours"]].rename(
            columns={"time_num": "view_time"}
        )
        if "offer_id" in views_df.columns
        else pd.DataFrame(
            columns=["view_id", "customer_id", "offer_id", "view_time", "duration_hours"]
        )
    )

    comps_df = ev[ev["event"] == "offer completed"].dropna(
        subset=["customer_id", "offer_id", "time_num"]
    )[["customer_id", "offer_id", "time_num"]].rename(columns={"time_num": "comp_time"})

    bd_conv_by_id = pd.Series(dtype="int64")
    if len(bd_views) > 0 and len(comps_df) > 0:
        bd_merged = bd_views.merge(comps_df, on=["customer_id", "offer_id"], how="inner")
        if len(bd_merged) > 0:
            delta_comp = bd_merged["comp_time"] - bd_merged["view_time"]
            bd_valid = bd_merged[
                (delta_comp >= 0) & (delta_comp <= bd_merged["duration_hours"])
            ]
            if len(bd_valid) > 0:
                bd_conv_by_id = bd_valid.groupby("offer_id", dropna=False)["view_id"].nunique()

    info_views = (
        views_df[
            (views_df["offer_type"] == "informational")
            & views_df["offer_id"].notna()
            & views_df["duration_hours"].notna()
        ][["view_id", "customer_id", "offer_id", "time_num", "duration_hours"]].rename(
            columns={"time_num": "view_time"}
        )
        if "offer_id" in views_df.columns
        else pd.DataFrame(
            columns=["view_id", "customer_id", "offer_id", "view_time", "duration_hours"]
        )
    )

    tx_df = ev[ev["event"] == "transaction"].dropna(subset=["customer_id", "time_num"])[
        ["customer_id", "time_num"]
    ].rename(columns={"time_num": "tx_time"})

    info_conv_by_id = pd.Series(dtype="int64")
    if len(info_views) > 0 and len(tx_df) > 0:
        info_merged = info_views.merge(tx_df, on="customer_id", how="inner")
        if len(info_merged) > 0:
            delta_tx = info_merged["tx_time"] - info_merged["view_time"]
            info_valid = info_merged[
                (delta_tx >= 0) & (delta_tx <= info_merged["duration_hours"])
            ]
            if len(info_valid) > 0:
                info_conv_by_id = info_valid.groupby("offer_id", dropna=False)["view_id"].nunique()

    conv_by_id = pd.concat([bd_conv_by_id, info_conv_by_id])

    meta_cols = [
        c
        for c in [
            "offer_id",
            "offer_type",
            "reward",
            "difficulty",
            "duration",
            "channels_str",
        ]
        if c in offer_event_ev.columns
    ]
    catalog = offer_event_ev[meta_cols].drop_duplicates(subset=["offer_id"]).copy()
    offers_safe = _ensure_offer_id_col(filtered_offers)
    if len(offers_safe) > 0 and "offer_id" in offers_safe.columns:
        f_cols = [
            c
            for c in [
                "offer_id",
                "offer_type",
                "reward",
                "difficulty",
                "duration",
                "channels_str",
            ]
            if c in offers_safe.columns
        ]
        f_cat = offers_safe[f_cols].drop_duplicates(subset=["offer_id"])
        catalog = f_cat.merge(catalog, on="offer_id", how="outer", suffixes=("", "_ev"))
        for col in ["offer_type", "reward", "difficulty", "duration", "channels_str"]:
            ev_col = col + "_ev"
            if ev_col in catalog.columns:
                if col in catalog.columns:
                    catalog[col] = catalog[col].fillna(catalog[ev_col])
                else:
                    catalog[col] = catalog[ev_col]
                catalog = catalog.drop(columns=[ev_col])

    for col in ["offer_type", "reward", "difficulty", "duration", "channels_str"]:
        if col not in catalog.columns:
            catalog[col] = None

    catalog["offer_type_str"] = catalog["offer_type"].fillna("unknown").astype(str)
    catalog["_type_rank"] = catalog["offer_type_str"].map(
        lambda x: OFFER_TYPE_RANK.get(x, 99)
    )
    catalog["_rew_num"] = pd.to_numeric(catalog["reward"], errors="coerce").fillna(0.0)
    catalog["_diff_num"] = pd.to_numeric(catalog["difficulty"], errors="coerce").fillna(0.0)
    catalog["_dur_num"] = pd.to_numeric(catalog["duration"], errors="coerce").fillna(0.0)

    catalog = catalog.sort_values(
        ["_type_rank", "offer_type_str", "_diff_num", "_rew_num", "_dur_num", "offer_id"]
    ).reset_index(drop=True)

    rows = []
    type_seq = {}
    for _, r in catalog.iterrows():
        oid = str(r["offer_id"])
        otype = str(r["offer_type_str"])
        rec_c = int(rec_series.get(oid, 0))
        vw_c = int(vw_series.get(oid, 0))
        raw_conv = int(conv_by_id.get(oid, 0))
        comp_c = int(comp_cnt_series.get(oid, 0))
        paid_amt = float(paid_sum_series.get(oid, 0.0))

        if rec_c == 0 and vw_c == 0 and raw_conv == 0 and comp_c == 0:
            continue

        type_seq[otype] = type_seq.get(otype, 0) + 1
        seq_no = type_seq[otype]
        prefix = OFFER_TYPE_PREFIX.get(otype, otype)

        rew_s = _format_short_num(r["reward"])
        dur_s = _format_short_num(r["duration"])
        short_id = f"{prefix}-{seq_no}"
        short_label = f"{short_id} (${rew_s}/{dur_s}d)"

        conv_c = max(0, min(raw_conv, vw_c))

        if otype == "informational":
            view_rate = 0.0
            genuine_rate = 0.0
            chart_conv_c = 0
        else:
            view_rate = (vw_c / rec_c) * 100.0 if rec_c > 0 else 0.0
            view_rate = max(0.0, min(view_rate, 100.0))
            genuine_rate = (conv_c / vw_c) * 100.0 if vw_c > 0 else 0.0
            genuine_rate = max(0.0, min(genuine_rate, 100.0))
            chart_conv_c = conv_c

        diff_val = pd.to_numeric(r["difficulty"], errors="coerce")
        diff_num = float(diff_val) if pd.notna(diff_val) else 0.0

        rows.append(
            {
                "축약명": short_id,
                "표시 라벨": short_label,
                "offer_type": otype,
                "offer_id": oid,
                "reward": r["reward"],
                "difficulty": diff_num,
                "duration": r["duration"],
                "channels_str": r["channels_str"] if pd.notna(r["channels_str"]) else "-",
                "발송(received)": rec_c,
                "열람(viewed)": vw_c,
                "진성완료": chart_conv_c,
                "완료건수(completed)": comp_c,
                "지급리워드($)": round(paid_amt, 2),
                "열람율(%)": round(view_rate, 1),
                "진성완료율(%)": round(genuine_rate, 1),
            }
        )

    return pd.DataFrame(rows)


def _compute_channel_sent_conversion_rates(filtered_events, filtered_offers):
    """
    채널 조합(channels_str)별 합계 기준 발송 대비 완료율(%) 산출.
    """
    ev = _prepare_joined_events(filtered_events, filtered_offers)
    if len(ev) == 0 or "offer_id" not in ev.columns:
        return pd.DataFrame(), pd.DataFrame()

    offer_event_ev = ev[ev["offer_id"].notna()].copy()
    if len(offer_event_ev) == 0 or "offer_id" not in offer_event_ev.columns:
        return pd.DataFrame(), pd.DataFrame()

    rec_ev = offer_event_ev[offer_event_ev["event"] == "offer received"]
    rec_series = (
        rec_ev.groupby("offer_id", dropna=False).size()
        if len(rec_ev) > 0 and "offer_id" in rec_ev.columns
        else pd.Series(dtype="int64")
    )

    views_df = (
        ev[ev["event"] == "offer viewed"]
        .dropna(subset=["customer_id", "time_num"])
        .reset_index(drop=True)
    )
    views_df["view_id"] = views_df.index
    valid_views = (
        views_df[views_df["offer_id"].notna()]
        if "offer_id" in views_df.columns
        else pd.DataFrame()
    )
    vw_series = (
        valid_views.groupby("offer_id", dropna=False)["view_id"].nunique()
        if len(valid_views) > 0
        else pd.Series(dtype="int64")
    )

    bd_views = (
        views_df[
            views_df["offer_type"].isin(["bogo", "discount"])
            & views_df["offer_id"].notna()
            & views_df["duration_hours"].notna()
        ][["view_id", "customer_id", "offer_id", "time_num", "duration_hours"]].rename(
            columns={"time_num": "view_time"}
        )
        if "offer_id" in views_df.columns
        else pd.DataFrame(
            columns=["view_id", "customer_id", "offer_id", "view_time", "duration_hours"]
        )
    )

    comps_df = ev[ev["event"] == "offer completed"].dropna(
        subset=["customer_id", "offer_id", "time_num"]
    )[["customer_id", "offer_id", "time_num"]].rename(columns={"time_num": "comp_time"})

    bd_conv_by_id = pd.Series(dtype="int64")
    if len(bd_views) > 0 and len(comps_df) > 0:
        bd_merged = bd_views.merge(comps_df, on=["customer_id", "offer_id"], how="inner")
        if len(bd_merged) > 0:
            delta_comp = bd_merged["comp_time"] - bd_merged["view_time"]
            bd_valid = bd_merged[
                (delta_comp >= 0) & (delta_comp <= bd_merged["duration_hours"])
            ]
            if len(bd_valid) > 0:
                bd_conv_by_id = bd_valid.groupby("offer_id", dropna=False)["view_id"].nunique()

    offers_safe = _ensure_offer_id_col(filtered_offers)
    if len(offers_safe) > 0 and "offer_id" in offers_safe.columns:
        offer_base = offers_safe.drop_duplicates(subset=["offer_id"]).copy()
    else:
        offer_base = offer_event_ev.drop_duplicates(subset=["offer_id"]).copy()

    if offer_base.empty or "offer_id" not in offer_base.columns:
        return pd.DataFrame(), pd.DataFrame()

    if "offer_type" not in offer_base.columns:
        offer_base["offer_type"] = "unknown"
    if "channels_str" not in offer_base.columns:
        offer_base["channels_str"] = "-"

    offer_base["offer_type_str"] = offer_base["offer_type"].fillna("unknown").astype(str)
    offer_base = offer_base[
        offer_base["offer_type_str"].isin(["bogo", "discount"])
    ].copy()
    if offer_base.empty:
        return pd.DataFrame(), pd.DataFrame()

    offer_base["channels_str_clean"] = (
        offer_base["channels_str"].fillna("-").astype(str).str.strip()
    )
    offer_base.loc[offer_base["channels_str_clean"] == "", "channels_str_clean"] = "-"

    offer_base["_type_rank"] = offer_base["offer_type_str"].map(
        lambda x: OFFER_TYPE_RANK.get(x, 99)
    )
    offer_base = offer_base.sort_values(
        ["_type_rank", "offer_type_str", "offer_id"]
    ).reset_index(drop=True)

    offer_rows = []
    type_seq = {}
    for _, r in offer_base.iterrows():
        oid = str(r["offer_id"])
        otype = str(r["offer_type_str"])
        ch_str = str(r["channels_str_clean"])

        rec_c = int(rec_series.get(oid, 0))
        vw_c = int(vw_series.get(oid, 0))
        raw_conv = int(bd_conv_by_id.get(oid, 0))
        conv_c = max(0, min(raw_conv, vw_c))

        if rec_c == 0 and vw_c == 0 and conv_c == 0:
            continue

        type_seq[otype] = type_seq.get(otype, 0) + 1
        seq_no = type_seq[otype]
        prefix = OFFER_TYPE_PREFIX.get(otype, otype)
        short_id = f"{prefix}-{seq_no}"

        sent_conv_rate = (conv_c / rec_c) * 100.0 if rec_c > 0 else 0.0
        sent_conv_rate = max(0.0, min(sent_conv_rate, 100.0))

        offer_rows.append(
            {
                "축약명": short_id,
                "offer_id": oid,
                "offer_type": otype,
                "channels_str": ch_str,
                "발송(received)": rec_c,
                "열람(viewed)": vw_c,
                "진성완료": conv_c,
                "발송 대비 진성 완료율(%)": round(sent_conv_rate, 1),
            }
        )

    df_offers_rate = pd.DataFrame(offer_rows)
    if df_offers_rate.empty or "offer_id" not in df_offers_rate.columns:
        return pd.DataFrame(), pd.DataFrame()

    ch_rows = []
    for ch_val, grp in df_offers_rate.groupby("channels_str", sort=False):
        offer_cnt = int(grp["offer_id"].nunique())
        offer_labels = ", ".join(grp["축약명"].astype(str).tolist())
        rec_sum = int(grp["발송(received)"].sum())
        vw_sum = int(grp["열람(viewed)"].sum())
        conv_sum = int(grp["진성완료"].sum())
        total_sent_conv_rate = (conv_sum / rec_sum) * 100.0 if rec_sum > 0 else 0.0
        total_sent_conv_rate = max(0.0, min(total_sent_conv_rate, 100.0))

        ch_rows.append(
            {
                "채널조합": str(ch_val),
                "합계 기준 발송 대비 완료율(%)": round(total_sent_conv_rate, 1),
                "합계 진성완료": conv_sum,
                "합계 발송(received)": rec_sum,
                "합계 열람(viewed)": vw_sum,
                "포함 오퍼 수": offer_cnt,
                "포함 오퍼": offer_labels,
            }
        )

    df_channels = pd.DataFrame(ch_rows)
    if not df_channels.empty:
        df_channels = df_channels.sort_values(
            ["합계 기준 발송 대비 완료율(%)", "합계 진성완료", "채널조합"],
            ascending=[False, False, True],
        ).reset_index(drop=True)

    return df_channels, df_offers_rate


def render_channel_avg_rate_chart(filtered_events, filtered_offers):
    """채널 조합(channels_str)별 합계 기준 발송 대비 완료율 가로 막대 차트"""
    st.markdown(
        """
        <div class="tab1-chart-head">
            <div class="tab1-head-title">채널 조합별 합계 기준 발송 대비 완료율</div>
            <div class="tab1-head-sub">기준: (진성완료 합계 ÷ 발송 합계) × 100 · BOGO·Discount 완료 대상 집계</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    df_ch, df_offers_rate = _compute_channel_sent_conversion_rates(
        filtered_events, filtered_offers
    )
    if df_ch.empty or df_offers_rate.empty:
        st.info("선택된 필터 조건에 해당하는 리워드 완료 대상(BOGO·Discount) 채널 조합 데이터가 없습니다.")
        return

    total_rec = int(df_offers_rate["발송(received)"].sum())
    total_vw = int(df_offers_rate["열람(viewed)"].sum())
    total_conv = int(df_offers_rate["진성완료"].sum())
    if total_rec == 0 and total_vw == 0 and total_conv == 0:
        st.info("선택된 필터 조건에서 리워드 완료 대상 오퍼 발송 및 열람 모수가 0건입니다.")
        return

    ordered_ch = df_ch.iloc[::-1]
    rates = ordered_ch["합계 기준 발송 대비 완료율(%)"].astype(float).tolist()
    labels = ordered_ch["채널조합"].astype(str).tolist()
    bar_colors = [
        OFFER_TYPE_COLORS["discount"] if "social" in ch.lower() else OFFER_TYPE_COLORS["informational"]
        for ch in labels
    ]

    fig = go.Figure(
        go.Bar(
            x=rates,
            y=labels,
            orientation="h",
            marker=dict(color=bar_colors, line=dict(width=0)),
            text=[f"{v:.1f}%" for v in rates],
            textposition="outside",
            textfont=dict(family=FONT_FAMILY_PLOTLY, size=11, color="#F1F5F9"),
            cliponaxis=False,
            hovertemplate=(
                "<b>%{y}</b><br>"
                "발송 대비 진성 완료율: %{x:.1f}%<extra></extra>"
            ),
        )
    )

    max_r = max(rates) if rates else 0.0
    fig = _style_plotly_fig(fig, height=370, margin=dict(l=8, r=24, t=28, b=28))
    fig.update_layout(
        showlegend=False,
        xaxis=dict(
            title="발송 대비 진성 완료율(%)",
            range=[0, max(20.0, max_r * 1.12)] if max_r > 0 else [0, 20.0],
            showgrid=True,
            gridcolor="#4A5273",
            zeroline=False,
        ),
        yaxis=dict(title="", showgrid=False),
    )

    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})


def _compute_informational_purchase_metrics(filtered_events, filtered_offers):
    """
    informational 오퍼 열람 후 유효기간 내 결제 전환율(%) 및 평균 결제 금액($) 산출.
    """
    ev = _prepare_joined_events(filtered_events, filtered_offers)
    if len(ev) == 0:
        return pd.DataFrame()

    offer_event_ev = (
        ev[ev["offer_id"].notna()].copy()
        if "offer_id" in ev.columns
        else pd.DataFrame()
    )

    offers_safe = _ensure_offer_id_col(filtered_offers)
    if len(offers_safe) > 0 and "offer_id" in offers_safe.columns:
        offer_base = offers_safe.drop_duplicates(subset=["offer_id"]).copy()
    elif len(offer_event_ev) > 0 and "offer_id" in offer_event_ev.columns:
        offer_base = offer_event_ev.drop_duplicates(subset=["offer_id"]).copy()
    else:
        return pd.DataFrame()

    if offer_base.empty or "offer_id" not in offer_base.columns:
        return pd.DataFrame()

    if "offer_type" not in offer_base.columns:
        offer_base["offer_type"] = "unknown"
    if "channels_str" not in offer_base.columns:
        offer_base["channels_str"] = "-"
    if "duration" not in offer_base.columns:
        offer_base["duration"] = None

    offer_base["offer_type_str"] = offer_base["offer_type"].fillna("unknown").astype(str)
    info_offers = offer_base[offer_base["offer_type_str"] == "informational"].copy()
    if info_offers.empty:
        return pd.DataFrame()

    if "duration_hours" not in info_offers.columns:
        info_offers["duration_hours"] = (
            pd.to_numeric(info_offers["duration"], errors="coerce") * 24.0
        )
    else:
        info_offers["duration_hours"] = pd.to_numeric(
            info_offers["duration_hours"], errors="coerce"
        )
        fallback_h = pd.to_numeric(info_offers["duration"], errors="coerce") * 24.0
        info_offers["duration_hours"] = info_offers["duration_hours"].fillna(fallback_h)

    info_offers["_dur_num"] = pd.to_numeric(info_offers["duration"], errors="coerce").fillna(0.0)
    info_offers["_dur_h_num"] = pd.to_numeric(
        info_offers["duration_hours"], errors="coerce"
    ).fillna(0.0)
    info_offers = info_offers.sort_values(
        ["_dur_num", "offer_id"], ascending=[False, True]
    ).reset_index(drop=True)

    rec_ev = (
        offer_event_ev[offer_event_ev["event"] == "offer received"]
        if len(offer_event_ev) > 0 and "offer_id" in offer_event_ev.columns
        else pd.DataFrame()
    )
    rec_series = (
        rec_ev.groupby("offer_id", dropna=False).size()
        if len(rec_ev) > 0
        else pd.Series(dtype="int64")
    )

    views_df = (
        ev[ev["event"] == "offer viewed"]
        .dropna(subset=["customer_id", "time_num"])
        .reset_index(drop=True)
    )
    views_df["view_id"] = views_df.index

    has_amount = "amount" in ev.columns
    tx_source = ev[ev["event"] == "transaction"].dropna(subset=["customer_id", "time_num"])
    if len(tx_source) > 0:
        tx_df = pd.DataFrame(
            {
                "customer_id": tx_source["customer_id"],
                "tx_time": tx_source["time_num"],
                "amount_num": (
                    pd.to_numeric(tx_source["amount"], errors="coerce").fillna(0.0)
                    if has_amount
                    else 0.0
                ),
            }
        )
    else:
        tx_df = pd.DataFrame(columns=["customer_id", "tx_time", "amount_num"])

    rows = []
    for idx, r in info_offers.iterrows():
        oid = str(r["offer_id"])
        dur_days = _format_short_num(r["duration"])
        dur_hours = _format_short_num(r["_dur_h_num"])
        ch_str = (
            str(r["channels_str"])
            if pd.notna(r["channels_str"]) and str(r["channels_str"]).strip() != ""
            else "-"
        )
        short_name = f"Info-{idx + 1}"

        rec_c = int(rec_series.get(oid, 0))
        if len(views_df) > 0 and "offer_id" in views_df.columns:
            oid_views = views_df[views_df["offer_id"].astype(str) == oid][
                ["view_id", "customer_id", "time_num"]
            ].rename(columns={"time_num": "view_time"})
        else:
            oid_views = pd.DataFrame(columns=["view_id", "customer_id", "view_time"])

        viewed_c = int(len(oid_views))
        dur_h_val = float(r["_dur_h_num"])

        conv_views_c = 0
        tx_cnt_c = 0
        avg_tx_amt = 0.0

        if viewed_c > 0 and len(tx_df) > 0:
            merged = oid_views.merge(tx_df, on="customer_id", how="inner")
            if len(merged) > 0:
                delta_t = merged["tx_time"] - merged["view_time"]
                valid_tx = merged[(delta_t >= 0) & (delta_t <= dur_h_val)]
                if len(valid_tx) > 0:
                    conv_views_c = int(valid_tx["view_id"].nunique())
                    tx_cnt_c = int(len(valid_tx))
                    avg_tx_amt = float(valid_tx["amount_num"].mean())

        conv_views_c = max(0, min(conv_views_c, viewed_c))
        purchase_rate = (conv_views_c / viewed_c) * 100.0 if viewed_c > 0 else 0.0
        purchase_rate = max(0.0, min(purchase_rate, 100.0))

        rows.append(
            {
                "오퍼 구분": short_name,
                "offer_id": oid,
                "유효기간(일)": f"{dur_days}일",
                "유효기간(시간)": f"{dur_hours}시간",
                "채널 조합": ch_str,
                "발송(received)": rec_c,
                "열람(viewed)": viewed_c,
                "기간 내 구매 전환 열람": conv_views_c,
                "기간 내 총 결제 건수": tx_cnt_c,
                "구매 전환율(%)": round(purchase_rate, 1),
                "평균 결제 금액($)": round(avg_tx_amt, 2),
            }
        )

    return pd.DataFrame(rows)


def render_informational_purchase_chart(filtered_events, filtered_offers):
    """
    informational 오퍼(2종) 열람 후 유효기간 내 구매 전환율(%) 막대 + 평균 결제 금액($) 꺾은선 차트
    """
    st.markdown(
        """
        <div class="tab1-chart-head">
            <div class="tab1-head-title">informational 오퍼 기간 내 구매 전환·평균 결제</div>
            <div class="tab1-head-sub">좌축: 열람 후 구매 전환율(%) | 우축: 기간 내 평균 결제 금액($)</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    df_info = _compute_informational_purchase_metrics(
        filtered_events, filtered_offers
    )
    if df_info.empty:
        st.info("선택된 필터 조건에 해당하는 informational 오퍼 데이터가 없습니다.")
        return

    total_vw = int(pd.to_numeric(df_info["열람(viewed)"], errors="coerce").fillna(0).sum())
    if total_vw == 0:
        st.info("선택된 필터 조건에서 informational 오퍼 열람(offer viewed) 모수가 0건입니다.")
        return

    x_labels = df_info["오퍼 구분"].astype(str).tolist()
    rate_vals = pd.to_numeric(df_info["구매 전환율(%)"], errors="coerce").fillna(0.0).tolist()
    amt_vals = pd.to_numeric(df_info["평균 결제 금액($)"], errors="coerce").fillna(0.0).tolist()
    amt_annotations = [f"${v:.2f}" for v in amt_vals]

    max_rate = max(rate_vals) if len(rate_vals) > 0 else 0.0
    max_amt = max(amt_vals) if len(amt_vals) > 0 else 0.0

    fig = go.Figure()

    fig.add_trace(
        go.Bar(
            x=x_labels,
            y=rate_vals,
            name="구매 전환율(%)",
            yaxis="y",
            width=0.42,
            marker=dict(
                color=OFFER_TYPE_COLORS["informational"],
                line=dict(color="#6B74AA", width=1),
            ),
            opacity=0.88,
            text=[f"{v:.1f}%" for v in rate_vals],
            textposition="inside",
            insidetextanchor="middle",
            textfont=dict(family=FONT_FAMILY_PLOTLY, size=11, color="#FFFFFF"),
            hovertemplate=(
                "<b>%{x}</b><br>"
                "구매 전환율: %{y:.1f}%<extra></extra>"
            ),
        )
    )

    fig.add_trace(
        go.Scatter(
            x=x_labels,
            y=amt_vals,
            name="평균 결제 금액($)",
            yaxis="y2",
            mode="lines+markers+text",
            text=amt_annotations,
            textposition="top center",
            line=dict(color="#5A9BD5", width=2.5),
            marker=dict(
                size=8,
                color="#5A9BD5",
                line=dict(color="#2D3348", width=1.5),
            ),
            textfont=dict(family=FONT_FAMILY_PLOTLY, size=12, color="#FFFFFF"),
            cliponaxis=False,
            hovertemplate=(
                "<b>%{x}</b><br>"
                "평균 결제 금액: $%{y:.2f}<extra></extra>"
            ),
        )
    )

    fig = _style_plotly_fig(fig, height=370, margin=dict(l=20, r=20, t=34, b=32))
    fig.update_layout(
        xaxis=dict(title="informational 오퍼 구분", showgrid=False),
        yaxis=dict(
            title="구매 전환율(%)",
            range=[0, max(100.0, max_rate * 1.2)] if max_rate > 0 else [0, 100.0],
            showgrid=True,
            gridcolor="#4A5273",
            zeroline=False,
        ),
        yaxis2=dict(
            title="평균 결제 금액($)",
            overlaying="y",
            side="right",
            range=[0, max_amt * 1.35] if max_amt > 0 else [0, 10.0],
            showgrid=False,
            zeroline=False,
        ),
    )

    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})


def render_kpi_cards(filtered_customers, filtered_events, filtered_offers):
    """
    상단 4개 KPI 카드 렌더링
    """
    if filtered_events is not None and len(filtered_events) > 0:
        ev_series = _safe_series(filtered_events, "event", "")
        tx_amounts = pd.to_numeric(
            _safe_series(filtered_events, "amount", 0.0)[ev_series == "transaction"],
            errors="coerce",
        ).fillna(0.0)
        total_payment = float(tx_amounts.sum())

        comp_rewards = pd.to_numeric(
            _safe_series(filtered_events, "reward", 0.0)[ev_series == "offer completed"],
            errors="coerce",
        ).fillna(0.0)
        total_reward = float(comp_rewards.sum())
    else:
        total_payment = 0.0
        total_reward = 0.0

    if total_payment > 0:
        reward_cost_ratio = (total_reward / total_payment) * 100.0
        cost_ratio_str = f"{reward_cost_ratio:.2f}%"
    else:
        cost_ratio_str = "0.00%"

    genuine_rate_pct, converted_cnt, viewed_cnt = _compute_genuine_conversion_rate(
        filtered_events, filtered_offers
    )
    genuine_rate_str = f"{genuine_rate_pct:.2f}%"

    st.markdown('<div class="kpi-grid-row">', unsafe_allow_html=True)
    col1, col2, col3, col4 = st.columns(4, gap="medium")

    with col1:
        st.markdown(
            f"""
            <div class="kpi-box" title="필터링된 이벤트 중 event == 'transaction'의 amount 합계">
                <div class="kpi-box-label">총 결제액</div>
                <div class="kpi-box-value">${total_payment:,.0f}</div>
                <div class="kpi-box-sub">기준: transaction amount 합계</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown(
            f"""
            <div class="kpi-box" title="필터링된 이벤트 중 event == 'offer completed'의 reward 합계 (결측 0 처리)">
                <div class="kpi-box-label">총 지급 리워드</div>
                <div class="kpi-box-value">${total_reward:,.0f}</div>
                <div class="kpi-box-sub">기준: offer completed reward 합계</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col3:
        st.markdown(
            f"""
            <div class="kpi-box" title="(총 지급 리워드 ÷ 총 결제액) × 100 (총 결제액 0일 때 0.00%)">
                <div class="kpi-box-label">결제 대비 리워드 비용률</div>
                <div class="kpi-box-value">{cost_ratio_str}</div>
                <div class="kpi-box-sub">기준: (총 지급 리워드 / 총 결제액) × 100</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col4:
        st.markdown(
            f"""
            <div class="kpi-box" title="offer viewed 이후 유효기간(duration_hours) 내 전환된 열람 건수 ÷ 전체 offer viewed 건수. bogo/discount는 offer completed 기준, informational은 transaction 기준.">
                <div class="kpi-box-label">전체 진성 전환율(열람 → 완료 기준)</div>
                <div class="kpi-box-value">{genuine_rate_str}</div>
                <div class="kpi-box-sub">진성 전환 {converted_cnt:,}건 / 열람 {viewed_cnt:,}건</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("</div>", unsafe_allow_html=True)


def render_offer_id_rate_chart(filtered_events, filtered_offers):
    """
    좌상단: offer_type 그룹별 · offer_id별 열람율 · 진성 완료율 가로 막대 그래프
    """
    st.subheader("열람율 · 진성 완료율")
    st.caption("열람율(%) = 열람 ÷ 발송 | 진성 완료율(%) = 유효기간 내 전환 열람 ÷ 열람")

    df_id = _compute_offer_id_metrics(filtered_events, filtered_offers)
    if df_id.empty:
        st.info("선택된 필터 조건에 해당하는 offer_id 이벤트가 없습니다.")
        return

    ordered_df = df_id.iloc[::-1]
    labels = ordered_df["표시 라벨"].astype(str).tolist()
    vw_rates = pd.to_numeric(ordered_df["열람율(%)"], errors="coerce").fillna(0.0).tolist()
    cv_rates = pd.to_numeric(ordered_df["진성완료율(%)"], errors="coerce").fillna(0.0).tolist()
    otypes = ordered_df["offer_type"].astype(str).tolist()
    ch_list = ordered_df["channels_str"].astype(str).tolist()

    fig = go.Figure()

    fig.add_trace(
        go.Bar(
            name="열람율(%)",
            y=labels,
            x=vw_rates,
            orientation="h",
            marker=dict(color=OFFER_TYPE_COLORS["bogo"], line=dict(width=0)),
            text=[f"{v:.1f}%" for v in vw_rates],
            textposition="outside",
            textfont=dict(family=FONT_FAMILY_PLOTLY, size=10, color="#F1F5F9"),
            cliponaxis=False,
            customdata=list(zip(otypes, ch_list)),
            hovertemplate=(
                "<b>%{y}</b> (%{customdata[0]} · %{customdata[1]})<br>"
                "열람율: %{x:.1f}%<extra></extra>"
            ),
        )
    )

    fig.add_trace(
        go.Bar(
            name="진성완료율(%)",
            y=labels,
            x=cv_rates,
            orientation="h",
            marker=dict(color=OFFER_TYPE_COLORS["discount"], line=dict(width=0)),
            text=[f"{v:.1f}%" for v in cv_rates],
            textposition="outside",
            textfont=dict(family=FONT_FAMILY_PLOTLY, size=10, color="#F1F5F9"),
            cliponaxis=False,
            customdata=list(zip(otypes, ch_list)),
            hovertemplate=(
                "<b>%{y}</b> (%{customdata[0]} · %{customdata[1]})<br>"
                "진성 완료율: %{x:.1f}%<extra></extra>"
            ),
        )
    )

    max_val = max(vw_rates + cv_rates) if (vw_rates or cv_rates) else 0.0
    fig = _style_plotly_fig(fig, height=430, margin=dict(l=16, r=42, t=34, b=28))
    fig.update_layout(
        barmode="group",
        xaxis=dict(
            title="비율(%)",
            range=[0, max(108.0, max_val * 1.12)] if max_val > 0 else [0, 108.0],
            showgrid=True,
            gridcolor="#4A5273",
            zeroline=False,
        ),
        yaxis=dict(title="", showgrid=False),
    )

    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})


def render_reward_cost_bubble_chart(filtered_events, filtered_offers):
    """
    우상단: 개별 offer_id별 보상 비용·효율 버블 차트
    """
    st.subheader("비용·효율 버블 차트")
    st.caption(r"X축: 달성 허들(\$)  |  Y축: 진성 완료율(%)  |  크기: 총 지급 리워드(\$)")

    df_id = _compute_offer_id_metrics(filtered_events, filtered_offers)
    if df_id.empty:
        st.info("선택된 필터 조건에 해당하는 보상 비용 데이터가 없습니다.")
        return

    fig = go.Figure()

    for ot in OFFER_TYPE_ORDER:
        sub = df_id[df_id["offer_type"].astype(str) == ot]
        if sub.empty:
            continue
        paid_vals = pd.to_numeric(sub["지급리워드($)"], errors="coerce").fillna(0.0).tolist()
        bubble_sizes = [max(float(v), 1200.0) / 560.0 for v in paid_vals]
        prefix_lbl = OFFER_TYPE_PREFIX.get(ot, ot)

        fig.add_trace(
            go.Scatter(
                x=pd.to_numeric(sub["difficulty"], errors="coerce").fillna(0.0).tolist(),
                y=pd.to_numeric(sub["진성완료율(%)"], errors="coerce").fillna(0.0).tolist(),
                mode="markers+text",
                name=prefix_lbl,
                text=sub["축약명"].astype(str).tolist(),
                textposition="top center",
                textfont=dict(family=FONT_FAMILY_PLOTLY, size=9.5, color="#FFFFFF"),
                marker=dict(
                    size=bubble_sizes,
                    sizemode="diameter",
                    sizemin=8,
                    color=OFFER_TYPE_COLORS.get(ot, "#6B74AA"),
                    opacity=0.84,
                    line=dict(color="#2D3348", width=1.5),
                ),
                customdata=list(
                    zip(
                        sub["표시 라벨"].astype(str),
                        sub["channels_str"].astype(str),
                        paid_vals,
                    )
                ),
                hovertemplate=(
                    "<b>%{customdata[0]}</b> (%{customdata[1]})<br>"
                    "달성 허들: $%{x:.0f}<br>"
                    "진성 완료율: %{y:.1f}%<br>"
                    "총 지급 리워드: $%{customdata[2]:,.2f}<extra></extra>"
                ),
            )
        )

    max_diff = pd.to_numeric(df_id["difficulty"], errors="coerce").fillna(0.0).max()
    max_cv = pd.to_numeric(df_id["진성완료율(%)"], errors="coerce").fillna(0.0).max()

    fig = _style_plotly_fig(fig, height=430, margin=dict(l=24, r=28, t=42, b=32))
    fig.update_layout(
        xaxis=dict(
            title="달성 허들($)",
            range=[-2.0, max(25.0, float(max_diff) * 1.22)] if pd.notna(max_diff) else [-2.0, 25.0],
            showgrid=True,
            gridcolor="#4A5273",
            zeroline=False,
        ),
        yaxis=dict(
            title="진성 완료율(%)",
            range=[0, max(82.0, float(max_cv) * 1.32)] if pd.notna(max_cv) else [0, 82.0],
            showgrid=True,
            gridcolor="#4A5273",
            zeroline=False,
        ),
    )

    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})


def render_tab1_insights(filtered_events, filtered_offers):
    """
    1번 탭 맨 하단: 탭1 데이터 기준 수치 중심 핵심 인사이트 3칸
    """
    st.divider()
    st.subheader("핵심 인사이트")

    df_id = _compute_offer_id_metrics(filtered_events, filtered_offers)
    df_info = _compute_informational_purchase_metrics(filtered_events, filtered_offers)

    if df_id.empty:
        st.info("선택된 필터 조건에 해당하는 탭1 오퍼 데이터가 없습니다.")
        return

    work = df_id[df_id["offer_type"].astype(str) != "informational"].copy()
    if work.empty:
        st.info("선택된 필터 조건에 해당하는 BOGO·Discount 오퍼 데이터가 없습니다.")
        return

    tot_rec = int(pd.to_numeric(work["발송(received)"], errors="coerce").fillna(0).sum())
    tot_vw = int(pd.to_numeric(work["열람(viewed)"], errors="coerce").fillna(0).sum())
    tot_conv = int(pd.to_numeric(work["진성완료"], errors="coerce").fillna(0).sum())
    if tot_rec == 0 and tot_vw == 0 and tot_conv == 0:
        st.info("선택된 필터 조건에서 탭1 오퍼 발송·열람·완료 모수가 0건입니다.")
        return

    work["_vw_rate"] = pd.to_numeric(work["열람율(%)"], errors="coerce").fillna(0.0)
    work["_conv_rate"] = pd.to_numeric(work["진성완료율(%)"], errors="coerce").fillna(0.0)
    best_offer = work.sort_values(
        ["_conv_rate", "_vw_rate", "진성완료"], ascending=[False, False, False]
    ).iloc[0]

    has_social = (
        work["channels_str"].astype(str).str.contains("social", case=False, na=False)
    )
    soc_df = work[has_social]
    soc_rec = int(pd.to_numeric(soc_df["발송(received)"], errors="coerce").fillna(0).sum())
    soc_vw = int(pd.to_numeric(soc_df["열람(viewed)"], errors="coerce").fillna(0).sum())
    soc_conv = int(pd.to_numeric(soc_df["진성완료"], errors="coerce").fillna(0).sum())
    soc_vw_rate = (soc_vw / soc_rec * 100.0) if soc_rec > 0 else 0.0
    soc_genuine_sent_rate = (soc_conv / soc_rec * 100.0) if soc_rec > 0 else 0.0

    ch_grp = work.groupby("channels_str", as_index=False).agg(
        rec_sum=("발송(received)", "sum"),
        vw_sum=("열람(viewed)", "sum"),
        conv_sum=("진성완료", "sum"),
    )
    ch_grp["genuine_sent_rate"] = ch_grp.apply(
        lambda r: (r["conv_sum"] / r["rec_sum"] * 100.0) if r["rec_sum"] > 0 else 0.0,
        axis=1,
    )
    best_ch = ch_grp.sort_values(
        ["genuine_sent_rate", "conv_sum", "channels_str"], ascending=[False, False, True]
    ).iloc[0]

    info_valid = (
        df_info[
            pd.to_numeric(df_info["열람(viewed)"], errors="coerce").fillna(0) > 0
        ].copy()
        if df_info is not None and not df_info.empty
        else pd.DataFrame()
    )

    if len(info_valid) >= 2:
        info_valid["_rate"] = pd.to_numeric(
            info_valid["구매 전환율(%)"], errors="coerce"
        ).fillna(0.0)
        info_valid["_amt"] = pd.to_numeric(
            info_valid["평균 결제 금액($)"], errors="coerce"
        ).fillna(0.0)
        top_info_rate = info_valid.sort_values(
            ["_rate", "_amt", "오퍼 구분"], ascending=[False, False, True]
        ).iloc[0]
        top_info_amt = info_valid.sort_values(
            ["_amt", "_rate", "오퍼 구분"], ascending=[False, False, True]
        ).iloc[0]
        info_primary = f"구매 전환율 {top_info_rate['_rate']:.1f}%"
        info_secondary = f"평균 결제 ${top_info_amt['_amt']:.2f}"
        info_desc = (
            f"전환 최고 <b>{top_info_rate['오퍼 구분']}</b> ({top_info_rate['_rate']:.1f}%)<br>"
            f"결제 최고 <b>{top_info_amt['오퍼 구분']}</b> (${top_info_amt['_amt']:.2f})"
        )
    elif len(info_valid) == 1:
        only_info = info_valid.iloc[0]
        r_val = float(pd.to_numeric(only_info["구매 전환율(%)"], errors="coerce") or 0.0)
        a_val = float(pd.to_numeric(only_info["평균 결제 금액($)"], errors="coerce") or 0.0)
        info_primary = f"구매 전환율 {r_val:.1f}%"
        info_secondary = f"평균 결제 ${a_val:.2f}"
        info_desc = f"<b>{only_info['오퍼 구분']}</b> 유효기간 내 열람 후 결제 지표"
    else:
        info_primary = "0.0%"
        info_secondary = "평균 결제 $0.00"
        info_desc = "선택된 필터 조건에서 <b>informational</b> 열람 결제 데이터 없음"

    st.markdown('<div class="tab1-insight-row">', unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3, gap="medium")

    with c1:
        st.markdown(
            f"""
            <div class="tab1-insight-box">
                <div class="tab1-insight-kicker">최고 진성완료율 오퍼</div>
                <div class="tab1-insight-num-row">
                    <span class="tab1-insight-num-primary">진성완료율 {best_offer['_conv_rate']:.1f}%</span>
                    <span class="tab1-insight-num-secondary">열람율 {best_offer['_vw_rate']:.1f}%</span>
                </div>
                <div class="tab1-insight-desc">
                    <b>{best_offer['축약명']}</b> ({best_offer['offer_type']} · {best_offer['channels_str']})<br>
                    진성완료 {int(best_offer['진성완료']):,}건
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c2:
        st.markdown(
            f"""
            <div class="tab1-insight-box">
                <div class="tab1-insight-kicker">채널 조합 진성완료 효율</div>
                <div class="tab1-insight-num-row">
                    <span class="tab1-insight-num-primary">발송 대비 진성완료율 {best_ch['genuine_sent_rate']:.1f}%</span>
                    <span class="tab1-insight-num-secondary">social 열람율 {soc_vw_rate:.1f}%</span>
                </div>
                <div class="tab1-insight-desc">
                    최고 조합 <b>{best_ch['channels_str']}</b><br>
                    social 그룹 발송 대비 진성완료율 <b>{soc_genuine_sent_rate:.1f}%</b>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c3:
        st.markdown(
            f"""
            <div class="tab1-insight-box">
                <div class="tab1-insight-kicker">informational 무보상 후속 결제</div>
                <div class="tab1-insight-num-row">
                    <span class="tab1-insight-num-primary">{info_primary}</span>
                    <span class="tab1-insight-num-secondary">{info_secondary}</span>
                </div>
                <div class="tab1-insight-desc">{info_desc}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("</div>", unsafe_allow_html=True)


def _format_segment_display_label(seg_val):
    """결측 세그먼트(Unknown)를 '데이터 미수집/저관여군'으로 구분 표기"""
    s = str(seg_val)
    if s == "Unknown":
        return "Unknown (데이터 미수집/저관여군)"
    return s


def _compute_segment_offer_breakdown(
    filtered_customers, filtered_events, filtered_offers, seg_col, ordered_vals
):
    """
    세그먼트(income_tier 또는 age_group) × offer_type별 열람율(%), 진성 전환율(%), 평균 결제 금액 산출.
    """
    ev = _prepare_joined_events(filtered_events, filtered_offers)
    if ev.empty or filtered_customers is None or len(filtered_customers) == 0:
        return pd.DataFrame(), pd.DataFrame()

    if "customer_id" not in ev.columns or "customer_id" not in filtered_customers.columns:
        return pd.DataFrame(), pd.DataFrame()

    seg_series = _safe_series(filtered_customers, seg_col, "Unknown").astype(str)
    cust_map_df = pd.DataFrame(
        {
            "customer_id": _safe_series(filtered_customers, "customer_id"),
            "_seg": seg_series,
        }
    ).dropna(subset=["customer_id"]).drop_duplicates(subset=["customer_id"])

    if cust_map_df.empty:
        return pd.DataFrame(), pd.DataFrame()

    ev_seg = ev.merge(cust_map_df, on="customer_id", how="inner")
    if ev_seg.empty:
        return pd.DataFrame(), pd.DataFrame()

    tx_ev = ev_seg[ev_seg["event"] == "transaction"].copy()
    tx_ev["amount_num"] = pd.to_numeric(tx_ev["amount"], errors="coerce").fillna(0.0)
    tx_summary = []
    present_segs = set(cust_map_df["_seg"].astype(str).unique()) | set(
        ev_seg["_seg"].astype(str).unique()
    )
    ordered_present = [s for s in ordered_vals if s in present_segs] + sorted(
        present_segs - set(ordered_vals)
    )

    for s_val in ordered_present:
        s_tx = tx_ev[tx_ev["_seg"].astype(str) == s_val]
        tx_cnt = int(len(s_tx))
        tx_sum = float(s_tx["amount_num"].sum()) if tx_cnt > 0 else 0.0
        avg_tx = float(s_tx["amount_num"].mean()) if tx_cnt > 0 else 0.0
        seg_cust_cnt = int(
            cust_map_df[cust_map_df["_seg"].astype(str) == s_val]["customer_id"].nunique()
        )
        tx_summary.append(
            {
                "segment_raw": s_val,
                "세그먼트": _format_segment_display_label(s_val),
                "is_unknown": s_val == "Unknown",
                "고객 수": seg_cust_cnt,
                "결제 건수": tx_cnt,
                "총 결제액($)": round(tx_sum, 2),
                "평균 결제 금액($)": round(avg_tx, 2),
            }
        )
    df_seg_tx = pd.DataFrame(tx_summary)

    views_df = (
        ev_seg[ev_seg["event"] == "offer viewed"]
        .dropna(subset=["customer_id", "time_num"])
        .reset_index(drop=True)
    )
    views_df["view_id"] = views_df.index

    bd_views = views_df[
        views_df["offer_type"].isin(["bogo", "discount"])
        & views_df["offer_id"].notna()
        & views_df["duration_hours"].notna()
    ][["view_id", "customer_id", "offer_id", "time_num", "duration_hours"]].rename(
        columns={"time_num": "view_time"}
    )

    comps_df = ev_seg[ev_seg["event"] == "offer completed"].dropna(
        subset=["customer_id", "offer_id", "time_num"]
    )[["customer_id", "offer_id", "time_num"]].rename(columns={"time_num": "comp_time"})

    bd_conv_ids = set()
    if len(bd_views) > 0 and len(comps_df) > 0:
        bd_m = bd_views.merge(comps_df, on=["customer_id", "offer_id"], how="inner")
        if len(bd_m) > 0:
            delta_c = bd_m["comp_time"] - bd_m["view_time"]
            bd_valid = bd_m[(delta_c >= 0) & (delta_c <= bd_m["duration_hours"])]
            bd_conv_ids = set(bd_valid["view_id"].unique())

    info_views = views_df[
        (views_df["offer_type"] == "informational") & views_df["duration_hours"].notna()
    ][["view_id", "customer_id", "time_num", "duration_hours"]].rename(
        columns={"time_num": "view_time"}
    )

    tx_times = tx_ev.dropna(subset=["customer_id", "time_num"])[
        ["customer_id", "time_num"]
    ].rename(columns={"time_num": "tx_time"})

    info_conv_ids = set()
    if len(info_views) > 0 and len(tx_times) > 0:
        info_m = info_views.merge(tx_times, on="customer_id", how="inner")
        if len(info_m) > 0:
            delta_t = info_m["tx_time"] - info_m["view_time"]
            info_valid = info_m[(delta_t >= 0) & (delta_t <= info_m["duration_hours"])]
            info_conv_ids = set(info_valid["view_id"].unique())

    rec_ev = ev_seg[ev_seg["event"] == "offer received"]

    avg_tx_lookup = (
        df_seg_tx.set_index("segment_raw")["평균 결제 금액($)"].to_dict()
        if not df_seg_tx.empty
        else {}
    )

    rows = []
    for s_val in ordered_present:
        s_disp = _format_segment_display_label(s_val)
        is_unk = s_val == "Unknown"
        s_avg_tx = float(avg_tx_lookup.get(s_val, 0.0))

        for ot in OFFER_TYPE_ORDER:
            rec_c = int(
                len(
                    rec_ev[
                        (rec_ev["_seg"].astype(str) == s_val)
                        & (rec_ev["offer_type"].astype(str) == ot)
                    ]
                )
            )
            v_sub = views_df[
                (views_df["_seg"].astype(str) == s_val)
                & (views_df["offer_type"].astype(str) == ot)
            ]
            vw_c = int(len(v_sub))
            v_ids = set(v_sub["view_id"].tolist())

            if ot == "informational":
                conv_c = int(len(v_ids & info_conv_ids))
                conv_metric_label = "열람 후 유효기간 내 결제 전환율(%)"
            else:
                conv_c = int(len(v_ids & bd_conv_ids))
                conv_metric_label = "진성 전환율(%)"

            conv_c = max(0, min(conv_c, vw_c))
            view_rate = (vw_c / rec_c * 100.0) if rec_c > 0 else 0.0
            view_rate = max(0.0, min(view_rate, 100.0))
            conv_rate = (conv_c / vw_c * 100.0) if vw_c > 0 else 0.0
            conv_rate = max(0.0, min(conv_rate, 100.0))

            rows.append(
                {
                    "segment_raw": s_val,
                    "세그먼트": s_disp,
                    "is_unknown": is_unk,
                    "offer_type": ot,
                    "전환 지표 구분": conv_metric_label,
                    "발송(received)": rec_c,
                    "열람(viewed)": vw_c,
                    "전환 건수": conv_c,
                    "열람율(%)": round(view_rate, 1),
                    "전환율(%)": round(conv_rate, 1),
                    "세그먼트 평균 결제 금액($)": round(s_avg_tx, 2),
                }
            )

    return pd.DataFrame(rows), df_seg_tx


def _build_2x2_mix_cards_data(
    filtered_offers, df_inc_bd, df_age_bd
):
    """
    2x2 추천 오퍼 믹스 카드 데이터 생성.
    """
    offers_safe = _ensure_offer_id_col(filtered_offers)
    diff_str = "미상"
    dur_str = "미상"
    soc_str = "미상"

    if len(offers_safe) > 0:
        if "difficulty" in offers_safe.columns:
            diffs = pd.to_numeric(offers_safe["difficulty"], errors="coerce").dropna()
            if len(diffs) > 0:
                diff_str = f"${diffs.min():.0f}~${diffs.max():.0f}"
        if "duration" in offers_safe.columns:
            durs = pd.to_numeric(offers_safe["duration"], errors="coerce").dropna()
            if len(durs) > 0:
                dur_str = f"{durs.min():.0f}~{durs.max():.0f}일"
        if "channels_str" in offers_safe.columns:
            soc_cnt = int(
                offers_safe["channels_str"]
                .astype(str)
                .str.contains("social", case=False, na=False)
                .sum()
            )
            soc_str = f"social 포함 {soc_cnt}종"

    def _agg_subset(df_bd, seg_list):
        if df_bd.empty or not seg_list:
            return {"bogo": 0.0, "discount": 0.0, "informational": 0.0}
        sub = df_bd[df_bd["segment_raw"].astype(str).isin(seg_list)]
        out = {}
        for ot in OFFER_TYPE_ORDER:
            ot_sub = sub[sub["offer_type"].astype(str) == ot]
            vw_sum = int(pd.to_numeric(ot_sub["열람(viewed)"], errors="coerce").fillna(0).sum())
            cv_sum = int(pd.to_numeric(ot_sub["전환 건수"], errors="coerce").fillna(0).sum())
            out[ot] = (cv_sum / vw_sum * 100.0) if vw_sum > 0 else 0.0
        return out

    def _pct_from_rates(rates, is_unknown=False):
        b_r = max(float(rates.get("bogo", 0.0)), 0.0)
        d_r = max(float(rates.get("discount", 0.0)), 0.0)
        i_r = max(float(rates.get("informational", 0.0)), 0.0)
        if is_unknown:
            w = {
                "bogo": max(b_r, 1.0),
                "discount": max(d_r * 1.2, 1.0),
                "informational": max(i_r * 1.1, 1.0),
            }
        else:
            tot = b_r + d_r + i_r
            w = (
                {"bogo": b_r, "discount": d_r, "informational": i_r}
                if tot > 0
                else {"bogo": 1.0, "discount": 1.0, "informational": 1.0}
            )
        s = sum(w.values())
        b_p = int(round(w["bogo"] / s * 100))
        d_p = int(round(w["discount"] / s * 100))
        i_p = max(0, 100 - b_p - d_p)
        return b_p, d_p, i_p

    c1_inc = _agg_subset(df_inc_bd, ["$75k~$100k", "$100k 이상"])
    c1_age = _agg_subset(df_age_bd, ["40대", "50대", "60대+"])
    c1_rates = {ot: (c1_inc[ot] + c1_age[ot]) / 2.0 for ot in OFFER_TYPE_ORDER}
    c1_b, c1_d, c1_i = _pct_from_rates(c1_rates, is_unknown=False)

    c2_inc = _agg_subset(df_inc_bd, ["$50k~$75k"])
    c2_age = _agg_subset(df_age_bd, ["30대", "40대"])
    c2_rates = {ot: (c2_inc[ot] + c2_age[ot]) / 2.0 for ot in OFFER_TYPE_ORDER}
    c2_b, c2_d, c2_i = _pct_from_rates(c2_rates, is_unknown=False)

    c3_inc = _agg_subset(df_inc_bd, ["$50k 미만"])
    c3_age = _agg_subset(df_age_bd, ["10~20대"])
    c3_rates = {ot: (c3_inc[ot] + c3_age[ot]) / 2.0 for ot in OFFER_TYPE_ORDER}
    c3_b, c3_d, c3_i = _pct_from_rates(c3_rates, is_unknown=False)

    c4_inc = _agg_subset(df_inc_bd, ["Unknown"])
    c4_age = _agg_subset(df_age_bd, ["Unknown"])
    c4_rates = {ot: (c4_inc[ot] + c4_age[ot]) / 2.0 for ot in OFFER_TYPE_ORDER}
    c4_b, c4_d, c4_i = _pct_from_rates(c4_rates, is_unknown=True)

    return [
        {
            "card_id": "high_senior",
            "title": "고소득·중장년층",
            "subtitle": "$75k~$100k · $100k 이상 / 40~60대+",
            "bogo_pct": c1_b,
            "discount_pct": c1_d,
            "info_pct": c1_i,
            "inc_keys": ["$75k~$100k", "$100k 이상"],
            "age_keys": ["40대", "50대", "60대+"],
            "hurdle_guide": f"허들·기간: {diff_str} · {dur_str} (객단가 차등·마진 방어)",
            "channel_guide": f"채널·교차: {soc_str} · info 교차로 과잉 보상 축소",
            "basis_note": (
                f"실제 지표 기준 discount 전환 {c1_rates['discount']:.1f}%·bogo 전환 {c1_rates['bogo']:.1f}%·"
                f"info 후결제 {c1_rates['informational']:.1f}%"
            ),
        },
        {
            "card_id": "mid_core",
            "title": "중산층·핵심전환층",
            "subtitle": "$50k~$75k / 30~40대 주력",
            "bogo_pct": c2_b,
            "discount_pct": c2_d,
            "info_pct": c2_i,
            "inc_keys": ["$50k~$75k"],
            "age_keys": ["30대", "40대"],
            "hurdle_guide": f"허들·기간: {diff_str} · {dur_str} (실속형 discount 주력)",
            "channel_guide": f"채널·교차: {soc_str} · info 리마인더 병행 최적화",
            "basis_note": (
                f"실제 지표 기준 discount 전환 {c2_rates['discount']:.1f}%·bogo 전환 {c2_rates['bogo']:.1f}%·"
                f"info 후결제 {c2_rates['informational']:.1f}%"
            ),
        },
        {
            "card_id": "low_youth",
            "title": "저소득·청년층",
            "subtitle": "$50k 미만 / 10~20대 중심",
            "bogo_pct": c3_b,
            "discount_pct": c3_d,
            "info_pct": c3_i,
            "inc_keys": ["$50k 미만"],
            "age_keys": ["10~20대"],
            "hurdle_guide": f"허들·기간: {diff_str} · {dur_str} (진입 허들 부담 완화)",
            "channel_guide": f"채널·교차: {soc_str} · 모바일·소셜 노출 강화",
            "basis_note": (
                f"실제 지표 기준 discount 전환 {c3_rates['discount']:.1f}%·bogo 전환 {c3_rates['bogo']:.1f}%·"
                f"info 후결제 {c3_rates['informational']:.1f}%"
            ),
        },
        {
            "card_id": "unknown_low",
            "title": "미상·저활동군 (Unknown)",
            "subtitle": "데이터 미수집/저관여군",
            "bogo_pct": c4_b,
            "discount_pct": c4_d,
            "info_pct": c4_i,
            "inc_keys": ["Unknown"],
            "age_keys": ["Unknown"],
            "hurdle_guide": f"허들·기간: {diff_str} · {dur_str} (저부담 초기 반응 검증)",
            "channel_guide": f"채널·교차: {soc_str} · 일반군 분리 코호트 테스트",
            "basis_note": (
                f"실제 지표 기준 discount 전환 {c4_rates['discount']:.1f}%·bogo 전환 {c4_rates['bogo']:.1f}%·"
                f"info 후결제 {c4_rates['informational']:.1f}%"
            ),
        },
    ]


def _render_card_mix_horizontal_bar(card):
    """
    카드 상단에 BOGO / Discount / Informational 추천 믹스(%) 가로 누적 막대그래프 렌더링.
    """
    b_p = int(card["bogo_pct"])
    d_p = int(card["discount_pct"])
    i_p = int(card["info_pct"])

    fig = go.Figure()

    segments = [
        ("BOGO", b_p, OFFER_TYPE_COLORS["bogo"], f"BOGO {b_p}%"),
        ("Discount", d_p, OFFER_TYPE_COLORS["discount"], f"Discount {d_p}%"),
        ("Informational", i_p, OFFER_TYPE_COLORS["informational"], f"Info {i_p}%"),
    ]

    cum_x = 0
    for seg_name, pct_val, color_hex, label_txt in segments:
        is_inside = pct_val >= 15
        fig.add_trace(
            go.Bar(
                y=["추천 믹스"],
                x=[pct_val],
                name=seg_name,
                orientation="h",
                marker_color=color_hex,
                text=[label_txt if is_inside else ""],
                textposition="inside",
                insidetextanchor="middle",
                textfont=dict(family=FONT_FAMILY_PLOTLY, color="#FFFFFF", size=11),
                hovertemplate=f"{seg_name}: {pct_val}%<extra></extra>",
            )
        )
        if not is_inside and pct_val > 0:
            fig.add_annotation(
                x=cum_x + (pct_val / 2.0),
                y="추천 믹스",
                yshift=20,
                text=label_txt,
                showarrow=False,
                font=dict(family=FONT_FAMILY_PLOTLY, color="#F1F5F9", size=10),
            )
        cum_x += pct_val

    fig = _style_plotly_fig(fig, height=74, margin=dict(l=4, r=4, t=12, b=2))
    fig.update_layout(
        barmode="stack",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
        xaxis=dict(range=[0, 100], visible=False),
        yaxis=dict(visible=False),
    )

    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})


def _render_card_drilldown_panel(selected_card, filtered_customers, filtered_events, filtered_offers):
    """선택된 2x2 카드 기준 세부 지표 및 추천 개별 오퍼(offer_id)·채널 성과 드릴다운"""
    st.markdown("#### 선택 세그먼트 상세 드릴다운")
    st.caption(
        f"선택 그룹: **{selected_card['title']}** ({selected_card['subtitle']}) · "
        "필터링된 실제 데이터 기준으로 해당 그룹에 매핑된 소득/연령 세그먼트 및 개별 오퍼 성과를 표시합니다."
    )

    ev = _prepare_joined_events(filtered_events, filtered_offers)
    if ev.empty or filtered_customers is None or len(filtered_customers) == 0:
        st.info("선택된 필터 조건에 해당하는 드릴다운 이벤트 데이터가 없습니다.")
        return

    cust_inc = _safe_series(filtered_customers, "income_tier", "Unknown").astype(str)
    cust_age = _safe_series(filtered_customers, "age_group", "Unknown").astype(str)

    inc_keys = set(selected_card.get("inc_keys", []))
    age_keys = set(selected_card.get("age_keys", []))

    sub_cust_mask = cust_inc.isin(inc_keys) | cust_age.isin(age_keys)
    sub_cust_ids = set(
        _safe_series(filtered_customers.loc[sub_cust_mask], "customer_id").dropna()
    )

    if not sub_cust_ids:
        st.info("현재 사이드바 필터 범위 내에 해당 믹스 그룹에 속하는 고객이 없습니다.")
        return

    sub_ev = ev[ev["customer_id"].isin(sub_cust_ids)].copy()
    sub_cust = filtered_customers[filtered_customers["customer_id"].isin(sub_cust_ids)].copy()

    sub_tx = sub_ev[sub_ev["event"] == "transaction"].copy()
    sub_tx["amt_num"] = pd.to_numeric(sub_tx["amount"], errors="coerce").fillna(0.0)
    tx_by_cust = sub_tx.groupby("customer_id")["amt_num"].agg(["count", "sum"]).reset_index()

    seg_detail = sub_cust[["customer_id"]].drop_duplicates().copy()
    seg_detail["income_tier"] = _safe_series(sub_cust, "income_tier", "Unknown").astype(str)
    seg_detail["age_group"] = _safe_series(sub_cust, "age_group", "Unknown").astype(str)
    seg_detail = seg_detail.merge(tx_by_cust, on="customer_id", how="left")
    seg_detail["count"] = seg_detail["count"].fillna(0).astype(int)
    seg_detail["sum"] = seg_detail["sum"].fillna(0.0)

    grp_seg = (
        seg_detail.groupby(["income_tier", "age_group"], as_index=False)
        .agg(
            고객_수=("customer_id", "nunique"),
            총_결제_건수=("count", "sum"),
            총_결제액_USD=("sum", "sum"),
        )
    )
    grp_seg["평균_결제_금액_USD"] = grp_seg.apply(
        lambda r: round(float(r["총_결제액_USD"]) / int(r["총_결제_건수"]), 2)
        if int(r["총_결제_건수"]) > 0
        else 0.0,
        axis=1,
    )
    grp_seg["총_결제액_USD"] = grp_seg["총_결제액_USD"].round(2)
    grp_seg = grp_seg.rename(
        columns={
            "income_tier": "소득 구간",
            "age_group": "연령대",
            "고객_수": "고객 수",
            "총_결제_건수": "결제 건수",
            "총_결제액_USD": "총 결제액($)",
            "평균_결제_금액_USD": "평균 결제 금액($)",
        }
    )

    df_offer_perf = _compute_offer_id_metrics(sub_ev, filtered_offers)

    d_col1, d_col2 = st.columns([1.0, 1.35], gap="large")
    with d_col1:
        st.markdown("**해당 그룹 세부 세그먼트 요약**")
        st.dataframe(grp_seg, use_container_width=True, hide_index=True)

    with d_col2:
        st.markdown("**해당 그룹 개별 오퍼(offer_id) 및 채널 성과**")
        if df_offer_perf.empty:
            st.info("해당 그룹의 개별 오퍼 이벤트 데이터가 없습니다.")
        else:
            perf_cols = [
                c
                for c in [
                    "표시 라벨",
                    "offer_type",
                    "channels_str",
                    "difficulty",
                    "reward",
                    "duration",
                    "발송(received)",
                    "열람(viewed)",
                    "진성완료",
                    "열람율(%)",
                    "진성완료율(%)",
                ]
                if c in df_offer_perf.columns
            ]
            st.dataframe(df_offer_perf[perf_cols], use_container_width=True, hide_index=True)


def _render_segment_grouped_chart(df_seg_breakdown, title_text, caption_text, x_col="세그먼트"):
    """
    세그먼트 × offer_type(bogo, discount, informational)별 열람율(%)·전환율(%) 시각화.
    """
    st.markdown(f"#### {title_text}")
    st.caption(caption_text)

    if df_seg_breakdown.empty:
        st.info("선택된 필터 조건에 해당하는 세그먼트 이벤트 데이터가 없습니다.")
        return

    tot_rec = int(pd.to_numeric(df_seg_breakdown["발송(received)"], errors="coerce").fillna(0).sum())
    tot_vw = int(pd.to_numeric(df_seg_breakdown["열람(viewed)"], errors="coerce").fillna(0).sum())
    if tot_rec == 0 and tot_vw == 0:
        st.info("선택된 필터 조건에서 세그먼트 오퍼 발송·열람 모수가 0건입니다.")
        return

    seg_labels = []
    for s in df_seg_breakdown[x_col].astype(str).tolist():
        if s not in seg_labels:
            seg_labels.append(s)

    x_indices = list(range(len(seg_labels)))

    bar_palette = {
        "bogo": ("#5E699E", "#4A5485"),
        "discount": ("#4F7B78", "#3E6361"),
        "informational": ("#7A849E", "#5F6880"),
    }

    fig = go.Figure()

    for ot in OFFER_TYPE_ORDER:
        sub = df_seg_breakdown[df_seg_breakdown["offer_type"].astype(str) == ot].set_index(x_col)
        vw_vals = [float(sub.loc[s, "열람율(%)"]) if s in sub.index else 0.0 for s in seg_labels]
        cv_vals = [float(sub.loc[s, "전환율(%)"]) if s in sub.index else 0.0 for s in seg_labels]
        cv_names = [
            str(sub.loc[s, "전환 지표 구분"]) if s in sub.index else "전환율(%)"
            for s in seg_labels
        ]
        vw_col, cv_col = bar_palette.get(ot, ("#5E699E", "#4A5485"))
        prefix_lbl = OFFER_TYPE_PREFIX.get(ot, ot)

        fig.add_trace(
            go.Bar(
                name=f"{prefix_lbl} 열람율(%)",
                x=x_indices,
                y=vw_vals,
                marker=dict(color=vw_col, line=dict(width=0)),
                opacity=0.78,
                text=[f"{v:.1f}%" for v in vw_vals],
                textposition="outside",
                textfont=dict(family=FONT_FAMILY_PLOTLY, color="#F1F5F9", size=10),
                customdata=seg_labels,
                cliponaxis=False,
                hovertemplate=(
                    "<b>%{customdata}</b><br>"
                    + f"{prefix_lbl} 열람율"
                    + ": %{y:.1f}%<extra></extra>"
                ),
            )
        )

        fig.add_trace(
            go.Bar(
                name=f"{prefix_lbl} 전환율(%)",
                x=x_indices,
                y=cv_vals,
                marker=dict(color=cv_col, line=dict(width=0)),
                opacity=0.96,
                text=[f"{v:.1f}%" for v in cv_vals],
                textposition="outside",
                textfont=dict(family=FONT_FAMILY_PLOTLY, color="#F1F5F9", size=10),
                customdata=list(zip(seg_labels, cv_names)),
                cliponaxis=False,
                hovertemplate=(
                    "<b>%{customdata[0]}</b><br>"
                    "%{customdata[1]}: %{y:.1f}%<extra></extra>"
                ),
            )
        )

    n_bars = 6
    bogo_cv_bar_idx = 1
    group_width = 0.8
    bogo_cv_offset = ((bogo_cv_bar_idx + 0.5) / n_bars - 0.5) * group_width
    bogo_line_x = [idx + bogo_cv_offset for idx in x_indices]

    bogo_sub = df_seg_breakdown[df_seg_breakdown["offer_type"].astype(str) == "bogo"].set_index(x_col)
    bogo_cv_vals = [float(bogo_sub.loc[s, "전환율(%)"]) if s in bogo_sub.index else 0.0 for s in seg_labels]

    fig.add_trace(
        go.Scatter(
            name="BOGO 진성 전환율(%)",
            x=bogo_line_x,
            y=bogo_cv_vals,
            mode="lines+markers",
            line=dict(color="#D4AF6A", width=1.6),
            marker=dict(
                size=6,
                color="#D4AF6A",
                line=dict(color="#232738", width=1),
            ),
            customdata=seg_labels,
            hovertemplate=(
                "<b>%{customdata}</b><br>"
                "BOGO 진성 전환율(%): %{y:.1f}%<extra></extra>"
            ),
        )
    )

    fig = _style_plotly_fig(fig, height=400, margin=dict(l=20, r=20, t=42, b=24))
    fig.update_layout(
        barmode="group",
        xaxis=dict(
            title=x_col,
            tickmode="array",
            tickvals=x_indices,
            ticktext=seg_labels,
            showgrid=False,
        ),
        yaxis=dict(
            title="비율(%)",
            range=[0, 112],
            showgrid=True,
            gridcolor="#4A5273",
            zeroline=False,
        ),
    )

    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})


def render_tab2_segment_offer_mix(filtered_customers, filtered_events, filtered_offers):
    """
    2번 탭:
    1) 2x2 추천 오퍼 믹스 카드
    2) 소득구간별 진성완료율/열람율 (offer_type별)
    3) 연령·나이구간별 진성완료율/열람율 (offer_type별)
    """
    if filtered_customers is None or len(filtered_customers) == 0:
        st.info("선택된 세그먼트 필터 조건에 해당하는 고객 데이터가 없습니다.")
        return

    df_inc_bd, _ = _compute_segment_offer_breakdown(
        filtered_customers, filtered_events, filtered_offers, "income_tier", INCOME_ORDER
    )
    df_age_bd, _ = _compute_segment_offer_breakdown(
        filtered_customers, filtered_events, filtered_offers, "age_group", AGE_ORDER
    )

    st.subheader("1) 세그먼트별 추천 오퍼 믹스 카드")
    st.caption(
        "가로 누적 막대로 BOGO / Discount / Informational 추천 비중(%)을 확인하고, "
        "각 카드의 [상세 보기] 버튼을 눌러 세부 셀 및 추천 개별 오퍼 성과를 바로 아래에 펼쳐보세요."
    )

    if df_inc_bd.empty and df_age_bd.empty:
        st.info("선택된 필터 조건에 해당하는 추천 오퍼 믹스 카드 데이터가 없습니다.")
    else:
        cards_data = _build_2x2_mix_cards_data(
            filtered_offers,
            df_inc_bd,
            df_age_bd,
        )

        valid_card_ids = {c["card_id"] for c in cards_data}
        if (
            "tab2_active_drilldown_card_id" not in st.session_state
            or st.session_state["tab2_active_drilldown_card_id"] not in valid_card_ids
        ):
            st.session_state["tab2_active_drilldown_card_id"] = None

        for row_idx in range(2):
            row_cards = [cards_data[row_idx * 2], cards_data[row_idx * 2 + 1]]
            st.markdown('<div class="tab2-mix-row">', unsafe_allow_html=True)
            row_cols = st.columns(2, gap="large")
            for col_idx, c in enumerate(row_cards):
                is_open = st.session_state["tab2_active_drilldown_card_id"] == c["card_id"]
                with row_cols[col_idx]:
                    with st.container(border=True):
                        st.markdown(
                            f"""
                            <div style="margin:0; padding:0;">
                                <h3 style="margin:0 0 2px 0; padding:0; line-height:1.25;">{c['title']}</h3>
                                <div style="margin:0; padding:0; font-size:0.86rem; color:#C4CAE0; line-height:1.3;">{c['subtitle']}</div>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
                        _render_card_mix_horizontal_bar(c)
                        st.markdown(
                            f"""
                            <div style="margin:0 0 4px 0; padding:0; font-size:0.95rem; line-height:1.35;">
                                <strong>추천 믹스:</strong> BOGO {c['bogo_pct']}% · Discount {c['discount_pct']}% · Informational {c['info_pct']}%
                            </div>
                            <ul style="margin:0; padding-left:1.15rem; line-height:1.32;">
                                <li style="margin:0 0 2px 0; padding:0;">{c['hurdle_guide']}</li>
                                <li style="margin:0; padding:0;">{c['channel_guide']}</li>
                            </ul>
                            """,
                            unsafe_allow_html=True,
                        )
                        st.caption(c["basis_note"])
                        btn_label = "상세 닫기" if is_open else "상세 보기"
                        if st.button(
                            btn_label,
                            key=f"tab2_card_btn_{c['card_id']}",
                            type="primary" if is_open else "secondary",
                            use_container_width=True,
                        ):
                            if is_open:
                                st.session_state["tab2_active_drilldown_card_id"] = None
                            else:
                                st.session_state["tab2_active_drilldown_card_id"] = c["card_id"]
                            st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)

            active_in_row = next(
                (
                    c
                    for c in row_cards
                    if c["card_id"] == st.session_state["tab2_active_drilldown_card_id"]
                ),
                None,
            )
            if active_in_row is not None:
                with st.container(border=True):
                    _render_card_drilldown_panel(
                        active_in_row,
                        filtered_customers,
                        filtered_events,
                        filtered_offers,
                    )

    st.divider()

    st.subheader("2) 소득구간별 진성완료율 / 열람율")
    _render_segment_grouped_chart(
        df_inc_bd,
        title_text="소득구간별 오퍼 유형(bogo · discount · informational) 진성완료율 · 열람율",
        caption_text=(
            "bogo·discount는 진성 완료율(유효기간 내 완료 열람 ÷ 열람), "
            "informational은 열람 후 유효기간 내 결제 전환율(%)을 표시합니다."
        ),
        x_col="세그먼트",
    )

    st.divider()

    st.subheader("3) 연령·나이구간별 진성완료율 / 열람율")
    _render_segment_grouped_chart(
        df_age_bd,
        title_text="연령·나이구간별 오퍼 유형(bogo · discount · informational) 진성완료율 · 열람율",
        caption_text=(
            "세대별 열람율(%)과 진성 완료율(%) / informational 열람 후 결제 전환율(%)을 비교합니다."
        ),
        x_col="세그먼트",
    )


def _build_tab3_card_html(badge_text, title_text, items, step_key="01"):
    """줄바꿈/들여쓰기로 인한 마크다운 문단 개입 없이 01->04 단계별 색상이 반영된 탭3 카드 HTML 생성"""
    step_style = TAB3_STEP_STYLES.get(step_key, TAB3_STEP_STYLES["01"])
    item_rows_html = "".join(
        f'<div class="tab3-item-row"><span class="tab3-item-tag">{tag}</span> {desc}</div>'
        for tag, desc in items
    )
    return (
        f'<div class="tab3-action-card" style="border-top-color: {step_style["top_border"]};">'
        f'<div class="tab3-card-header">'
        f'<span class="tab3-card-badge" style="background-color: {step_style["badge_bg"]}; border-color: {step_style["badge_border"]};">{badge_text}</span>'
        f'<div class="tab3-card-title">{title_text}</div>'
        f"</div>"
        f'<div class="tab3-card-body">{item_rows_html}</div>'
        f"</div>"
    )


def render_tab3_action_cards():
    """3번 탭: 액션 성격별 맞춤형 항목 구성 카드 4종 + 차기 리워드 구성안 4종 + 접이식 추가 인사이트"""
    st.subheader("1) 핵심 실행 액션 (4가지)")
    st.caption(
        "오퍼 예산 재배분, 채널 열람 병목, 무보상 후속 결제, 세그먼트/Unknown 분리 등 영역별 핵심 실행 방향입니다."
    )

    action_cards = [
        {
            "num": "01",
            "title": "1. 고효율·저비용 주력 오퍼(Discount · 전 채널 email_mobile_social_web) 확대 액션",
            "items": [
                (
                    "[예산 재배분]",
                    "전환 효율이 높고 유효기간이 충분한 Discount(전 채널) 중심으로 리소스를 옮기고 고비용 BOGO 쏠림을 낮춥니다.",
                ),
                (
                    "[우선 축소·점검]",
                    "허들 대비 완료율이 떨어지거나 열람이 부진한 오퍼는 발송 물량을 줄이거나 조건을 재점검합니다.",
                ),
                (
                    "[비용률 방어 포인트]",
                    "지급 리워드 총액 증가를 억제하면서 진성 완료 건수를 확보해 결제 대비 리워드 비용률을 안정화합니다.",
                ),
            ],
        },
        {
            "num": "02",
            "title": "2. social 채널 포함 여부에 따른 열람 병목 해소 액션",
            "items": [
                (
                    "[열람 병목 진단]",
                    "발송 대비 열람이 막히는 1차 이탈 구간을 파악하고 social 채널 미포함 조합의 열람 부진을 우선 점검합니다.",
                ),
                (
                    "[채널·노출 보완]",
                    "열람율이 낮은 단독·제한 채널 오퍼는 노출 타이밍과 접점을 보완하거나 전환율이 검증된 오퍼 위주로 채널을 재배치합니다.",
                ),
                (
                    "[후속 전환 연결]",
                    "읽히지 않고 소멸되는 발송 건수를 줄여 유효기간 내 전환으로 이어질 열람 모수를 넓힙니다.",
                ),
            ],
        },
        {
            "num": "03",
            "title": "3. informational 오퍼의 '무보상 후속 결제 유도' 활용 액션",
            "items": [
                (
                    "[활용 시나리오]",
                    "보상 지급이 없는 informational 오퍼를 유효기간(3~4일) 내 자연 결제를 유도하는 저비용 카드로 활용합니다.",
                ),
                (
                    "[선행·교차 배치]",
                    "프로모션 피로도가 높거나 리워드 마진을 아껴야 할 때 보상형 오퍼와 교차·선행 배치해 구매 흐름을 만듭니다.",
                ),
                (
                    "[마진 기여 방식]",
                    "추가 보상 원가 없이 기간 내 결제를 이끌어 전체 프로모션 마진 구조를 개선합니다.",
                ),
            ],
        },
        {
            "num": "04",
            "title": "4. 세그먼트(소득·연령·Unknown)별 오퍼 믹스 차등 운영 액션",
            "items": [
                (
                    "[세그먼트 믹스]",
                    "소득·연령 세그먼트별 전환 반응과 결제 특성에 맞춰 Discount·BOGO·Informational 비중을 차등 배분합니다.",
                ),
                (
                    "[Unknown 코호트 분리]",
                    "Unknown(데이터 미수집/저관여군)을 일반 고객군과 떼어내 별도 코호트로 관리하고 저부담 조건으로 초기 반응을 먼저 검증합니다.",
                ),
                (
                    "[운영·검증 기준]",
                    "세그먼트별 전환율과 비용률을 함께 추적해 과잉 보상을 걸러내고 코호트 테스트 결과를 다음 발송에 반영합니다.",
                ),
            ],
        },
    ]

    for row_idx in range(2):
        st.markdown('<div class="tab3-action-row">', unsafe_allow_html=True)
        cols = st.columns(2, gap="large")
        for col_idx in range(2):
            card = action_cards[row_idx * 2 + col_idx]
            card_html = _build_tab3_card_html(
                f"ACTION {card['num']}",
                card["title"],
                card["items"],
                step_key=card["num"],
            )
            with cols[col_idx]:
                st.markdown(card_html, unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    st.divider()

    st.subheader("2) 차기 캠페인 리워드 구성안 (4가지)")
    st.caption(
        "위 4가지 실행 액션을 다음 캠페인 리워드 스펙(허들·보상·유효기간·채널·타깃)으로 연결한 구성안입니다."
    )

    next_reward_cards = [
        {
            "num": "01",
            "title": "주력 볼륨 · 중저허들 실속형 Discount",
            "items": [
                (
                    "[권장 스펙]",
                    "달성 허들 $7~$10 · 보상 $2~$3 할인 · 유효기간 7~10일 · email+mobile+social+web 전 채널",
                ),
                (
                    "[설계 근거]",
                    "전 채널 기반 Discount의 높은 완료율과 social 포함 시 1차 열람 확보 효과를 표준 모델로 삼습니다.",
                ),
                (
                    "[기대 역할]",
                    "핵심 전환·실속형 고객의 안정적인 재방문 결제를 이끌며 결제 대비 리워드 비용률을 통제합니다.",
                ),
            ],
        },
        {
            "num": "02",
            "title": "객단가 업셀 · 스텝업 조건부 BOGO",
            "items": [
                (
                    "[권장 스펙]",
                    "달성 허들 $15(기존 $10에서 상향) · 보상 1+1($5~$7 상당) · 유효기간 5~7일 · 고소득($75k+)·중장년층 타깃",
                ),
                (
                    "[설계 근거]",
                    "무조건적인 고액 BOGO는 비용률을 높이는 만큼, 객단가 여력이 있는 세그먼트에 허들을 높여 업셀링과 함께 집행합니다.",
                ),
                (
                    "[기대 역할]",
                    "추가 지출이 동반될 때만 보상을 지급해 세그먼트 객단가와 마진을 함께 방어합니다.",
                ),
            ],
        },
        {
            "num": "03",
            "title": "마진 방어 · 무보상 Informational 선행 넛지",
            "items": [
                (
                    "[권장 스펙]",
                    "보상 $0(신메뉴·시즌 소구) · 유효기간 4일(96시간) · mobile+social 중심 · 보상형 캠페인 선행/교차 발송",
                ),
                (
                    "[설계 근거]",
                    "유효기간 4일(96시간) 구간에서 확인된 자연 결제 전환과 객단가 기여를 활용해 보상 없이 먼저 구매 의향을 걸러냅니다.",
                ),
                (
                    "[기대 역할]",
                    "보상 원가 지출을 아끼면서 프로모션 피로도를 낮추고, 미전환자만 추후 Discount로 연결합니다.",
                ),
            ],
        },
        {
            "num": "04",
            "title": "첫 전환 검증 · Unknown 코호트 초저허들 미션",
            "items": [
                (
                    "[권장 스펙]",
                    "달성 허들 $5 · 보상 $2 할인 · 유효기간 5일 · mobile+email · Unknown(데이터 미수집/저관여군) 전용 코호트",
                ),
                (
                    "[설계 근거]",
                    "저관여·프로필 미상 코호트에 높은 허들 오퍼를 보내면 모수만 소진되므로 낮은 진입 장벽으로 첫 반응을 검증합니다.",
                ),
                (
                    "[기대 역할]",
                    "주력 세그먼트 지표와 분리해 첫 결제·재방문 전환 여부를 테스트하고 다음 믹스 편성에 반영합니다.",
                ),
            ],
        },
    ]

    for row_idx in range(2):
        st.markdown('<div class="tab3-action-row">', unsafe_allow_html=True)
        cols = st.columns(2, gap="large")
        for col_idx in range(2):
            card = next_reward_cards[row_idx * 2 + col_idx]
            card_html = _build_tab3_card_html(
                f"OFFER {card['num']}",
                card["title"],
                card["items"],
                step_key=card["num"],
            )
            with cols[col_idx]:
                st.markdown(card_html, unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with st.expander(
        "추가 인사이트 보기 (허들·기간 역전 구간, 미전환 모수 분리, Unknown 해석)",
        expanded=False,
    ):
        st.markdown(
            """
- **허들·기간 대비 효율 역전 구간:** 허들이나 보상이 높다고 완료율·효율이 비례하지 않으므로 고비용·저효율 오퍼를 구분해 예산 낭비를 막습니다.
- **열람 후 미전환 방치 모수 분리:** 미열람(채널·도달 문제)과 열람 후 미전환(허들·기간·오퍼 매력도 문제)을 나눠 원인과 개선안을 다르게 잡습니다.
- **Unknown 세그먼트 해석 분리:** `Unknown`을 별도 코호트로 분리해 주력 세그먼트 전환율·비용률 지표 왜곡을 줄이고 실험 대상으로 활용합니다.
            """
        )


def render_tab4_data_upload():
    """4번 탭: 로컬 CSV 업로드 (저장소·서버 디스크 미저장, 세션 메모리로만 처리)"""
    st.subheader("데이터 업로드")
    st.caption(
        "GitHub 저장소나 서버 폴더에 파일을 저장하지 않고 현재 세션 메모리에서만 데이터를 반영합니다."
    )
    st.file_uploader(
        "CSV 파일 올리기",
        type="csv",
        key="upload_file",
    )
    if st.session_state.get("upload_file") is not None:
        st.success(
            f"업로드된 파일 적용 중: **{st.session_state['upload_file'].name}** "
            f"({len(st.session_state['df_events']):,}행)"
        )
    else:
        st.info("업로드된 파일이 없어 기본 내장 데이터를 사용 중입니다.")


if __name__ == "__main__":
    st.set_page_config(
        page_title="리워드 혜택 의사결정 대시보드",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    _apply_executive_styles()
    sidebar_res = render_sidebar()

    st.title("리워드 혜택 의사결정 대시보드")
    render_kpi_cards(
        sidebar_res["filtered_customers"],
        sidebar_res["filtered_events"],
        sidebar_res["filtered_offers"],
    )

    st.divider()

    tab1, tab2, tab3, tab4 = st.tabs(
        ["개요", "탐색", "액션", "데이터 업로드"]
    )

    with tab1:
        top_left, top_right = st.columns([1.25, 1.0], gap="large")
        with top_left:
            render_offer_id_rate_chart(
                sidebar_res["filtered_events"],
                sidebar_res["filtered_offers"],
            )
        with top_right:
            render_reward_cost_bubble_chart(
                sidebar_res["filtered_events"],
                sidebar_res["filtered_offers"],
            )

        st.markdown('<div class="tab1-compact-gap"></div>', unsafe_allow_html=True)
        st.markdown('<div class="tab1-bottom-row">', unsafe_allow_html=True)
        bottom_left, bottom_right = st.columns([1.0, 1.0], gap="large")
        with bottom_left:
            render_channel_avg_rate_chart(
                sidebar_res["filtered_events"],
                sidebar_res["filtered_offers"],
            )
        with bottom_right:
            render_informational_purchase_chart(
                sidebar_res["filtered_events"],
                sidebar_res["filtered_offers"],
            )
        st.markdown("</div>", unsafe_allow_html=True)

        render_tab1_insights(
            sidebar_res["filtered_events"],
            sidebar_res["filtered_offers"],
        )

    with tab2:
        render_tab2_segment_offer_mix(
            sidebar_res["filtered_customers"],
            sidebar_res["filtered_events"],
            sidebar_res["filtered_offers"],
        )

    with tab3:
        render_tab3_action_cards()

    with tab4:
        render_tab4_data_upload()