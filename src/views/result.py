import streamlit as st

def show_result():
    result = st.session_state.get('result', 'DEFEAT')
    if result == 'VICTORY':
        st.balloons()
        st.markdown('''
        <div style='text-align:center;padding:60px 0;'>
            <h1 style='font-size:3rem;color:#f0c040;'>🏆 승리!</h1>
            <p style='font-size:1.3rem;color:#aaa;'>당신은 최강의 동물임을 증명했습니다.</p>
        </div>
        ''', unsafe_allow_html=True)
    else:
        st.markdown('''
        <div style='text-align:center;padding:60px 0;'>
            <h1 style='font-size:3rem;color:#e74c3c;'>💀 패배...</h1>
            <p style='font-size:1.3rem;color:#aaa;'>야생은 당신을 받아들이지 않았습니다.</p>
        </div>
        ''', unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button('🔄 처음으로 돌아가기', use_container_width=True, type='primary'):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()