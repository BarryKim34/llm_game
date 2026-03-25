import streamlit as st
import base64, os
from src.utils import User

def load_global_css():
    """전역 CSS 스타일을 로드하는 함수"""
    st.markdown('''
    <style>
    /* ── 기본 다크 테마 ── */
    html, body, [data-testid='stAppViewContainer'] {
        background-color: #1a1a2e !important;
        color: #e0e0e0;
        font-family: 'Segoe UI', sans-serif;
    }
    [data-testid='stSidebar'] {
        background-color: #16213e !important;
        border-right: 1px solid #0f3460;
    }
    [data-testid='stSidebar'] * { color: #e0e0e0 !important; }

    /* ── 맵 노드 버튼 공통 ── */
    div[data-testid='stButton'] > button {
        border-radius: 20px !important;
        font-size: 0.75rem !important;
        line-height: 1.4 !important;
        white-space: pre-wrap !important;
        height: auto !important;
        min-height: 70px !important;
        padding: 8px 12px !important;
        transition: transform 0.15s ease, box-shadow 0.15s ease !important;
    }
    div[data-testid='stButton'] > button:hover:not(:disabled) {
        transform: translateY(-3px) !important;
        box-shadow: 0 6px 20px rgba(0,0,0,0.4) !important;
    }
    div[data-testid='stButton'] > button:disabled {
        opacity: 0.45 !important;
    }

    /* ── HP 게이지 ── */
    [data-testid='stProgress'] > div > div {
        background: linear-gradient(90deg, #e74c3c, #c0392b) !important;
        border-radius: 4px !important;
    }

    /* ── 층 구분선 ── */
    hr { border-color: #2a2a4a !important; margin: 8px 0 !important; }

    /* ── 채팅 메시지 ── */
    [data-testid='stChatMessage'] {
        background-color: #1e1e3a !important;
        border-radius: 10px !important;
        border: 1px solid #2a2a5a !important;
        margin-bottom: 6px !important;
    }

    /* ── 제목 텍스트 ── */
    h1 { color: #f0c040 !important; text-shadow: 0 0 20px rgba(240,192,64,0.3); }
    h2 { color: #c0a030 !important; }
    h3 { color: #e0d0a0 !important; }

    /* ── 메트릭 ── */
    [data-testid='stMetric'] { color: #e0e0e0 !important; }
    [data-testid='stMetricValue'] { font-size: 1.8rem !important; color: #f0c040 !important; }
    </style>
    ''', unsafe_allow_html=True)


def init_state():
    """세션 상태 초기화 함수"""
    defaults = {
        'game_phase': 'LOBBY',   # LOBBY | MAP | BATTLE | RESULT
        'user': None,
        'game_map': None,
        'current_floor': 0,      # 0=Lv1, 1=Lv2, 2=Lv3
        'mode': None,
        'chain': None,
        'selected_node': None,
        'last_chosen_idx': None,
        'cleared_path': [],      
        'battle_end_status': None, 
        'battle_enemy': None,
        'battle_log': [],        
        'current_state': None,
        'user_action': None,
        'turn_count': 0,
        'next_actions': [],      
        'waiting_input': False,  
        'result': None
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def img_to_b64(path: str) -> str:
    '''로컬 이미지를 base64 문자열로 변환'''
    if os.path.exists(path):
        with open(path, 'rb') as f:
            return base64.b64encode(f.read()).decode()
    return ''


SILHOUETTE_PATH = 'src/img/user_silhouette.png'


def render_silhouette_sidebar(user: User):
    '''사이드바: 실루엣 + HP 표시'''
    with st.sidebar:
        st.header('👤 생존자 상태')
        b64 = img_to_b64(SILHOUETTE_PATH)
        if b64:
            st.markdown(
                f'<img src="data:image/png;base64,{b64}" '
                f'style="width:100%;max-width:200px;display:block;margin:auto;filter:invert(0.85);">',
                unsafe_allow_html=True
            )
        else:
            st.markdown('''
            <div style='text-align:center;padding:20px 0;'>
            <svg width='100' height='180' viewBox='0 0 100 180' xmlns='http://www.w3.org/2000/svg'>
              <circle cx='50' cy='25' r='20' fill='#888'/>
              <rect x='25' y='50' width='50' height='70' rx='8' fill='#888'/>
              <rect x='10' y='52' width='18' height='55' rx='6' fill='#888'/>
              <rect x='72' y='52' width='18' height='55' rx='6' fill='#888'/>
              <rect x='27' y='122' width='18' height='55' rx='6' fill='#888'/>
              <rect x='55' y='122' width='18' height='55' rx='6' fill='#888'/>
            </svg>
            </div>
            ''', unsafe_allow_html=True)

        st.markdown(f'**Total HP**')
        st.metric('', f'{user.hp}%')
        st.progress(max(0, user.hp) / 100)

        st.markdown('---')
        st.markdown('**부위별 HP**')
        parts = [
            ('🧠 머리', user.head, 20),
            ('🫀 몸통', user.body, 40),
            ('💪 오른팔', user.right_arm, 10),
            ('💪 왼팔', user.left_arm, 10),
            ('🦵 오른다리', user.right_leg, 10),
            ('🦵 왼다리', user.left_leg, 10),
        ]
        for label, hp, max_hp in parts:
            ratio = max(0, hp) / max_hp
            color = '#e74c3c' if ratio < 0.4 else '#f39c12' if ratio < 0.7 else '#2ecc71'
            st.markdown(
                f'<div style="display:flex;justify-content:space-between;font-size:0.8rem;'
                f'margin-bottom:2px;"><span>{label}</span><span style="color:{color};">'
                f'{hp}/{max_hp}</span></div>',
                unsafe_allow_html=True
            )
            st.progress(ratio)