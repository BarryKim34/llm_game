import streamlit as st
from src.game import init_level
import src.model.easy_model as easy
import src.model.hard_model as hard
from src.utils import User

def _start_game(mode: str):
    st.session_state.mode = mode
    st.session_state.user = User()
    st.session_state.game_map = init_level()
    st.session_state.chain = easy.generate_chain() if mode == 'Easy' else hard.generate_chain()
    st.session_state.current_floor = 0
    st.session_state.last_chosen_idx = None
    st.session_state.game_phase = 'MAP'
    st.rerun()


def show_lobby():
    st.markdown('''
    <div style='text-align:center;padding:40px 0 20px;'>
        <h1 style='font-size:2.5rem;'>🔥 그대가 &quot;최강의 동물&quot;임을 증명하라</h1>
        <p style='color:#a0a0c0;font-size:1.1rem;'>야생의 포식자들과 맞서 살아남아라</p>
    </div>
    ''', unsafe_allow_html=True)

    st.markdown('---')
    st.subheader('📜 생존 규칙')
    st.write('1. 당신은 야생의 포식자들과 맞서 살아남아야 합니다.')
    st.write('2. 각 부위별 체력이 0이 되면 즉시 사망하거나 치명적인 페널티를 입습니다.')
    st.write('3. 지형지물을 활용하여 지능적으로 대처하세요.')
    st.markdown('---')

    col1, col2 = st.columns(2)
    with col1:
        st.markdown('''
        <div style='background:#1e3a1e;border:1px solid #2ecc71;border-radius:12px;padding:20px;margin-bottom:12px;'>
            <h3 style='color:#2ecc71;'>🟢 Easy Mode</h3>
            <p>• <b>도구 사용 가능</b>: AI가 4가지 선택지를 제시합니다.</p>
            <p>• <b>전략적 선택</b>: 상황에 맞는 최선의 수를 고르세요.</p>
        </div>
        ''', unsafe_allow_html=True)
        if st.button('Easy 모드 시작', use_container_width=True, type='primary'):
            _start_game('Easy')

    with col2:
        st.markdown('''
        <div style='background:#3a1e1e;border:1px solid #e74c3c;border-radius:12px;padding:20px;margin-bottom:12px;'>
            <h3 style='color:#e74c3c;'>🔴 Hard Mode</h3>
            <p>• <b>맨손 격투</b>: 도구 없이 오직 신체로만 싸웁니다.</p>
            <p>• <b>자유 입력</b>: 행동을 직접 텍스트로 묘사하세요.</p>
        </div>
        ''', unsafe_allow_html=True)
        if st.button('Hard 모드 시작', use_container_width=True, type='primary'):
            _start_game('Hard')