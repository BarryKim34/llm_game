import streamlit as st
from src.views.common import render_silhouette_sidebar
from src.utils import User, Enemy
from src.model import get_response

def show_battle():
    user:   User  = st.session_state.user
    enemy:  Enemy = st.session_state.battle_enemy
    mode:   str   = st.session_state.mode
    node:   dict  = st.session_state.selected_node

    render_silhouette_sidebar(user)

    st.markdown(
        f'<h2 style="text-align:center;">⚔️ {enemy.species} <span style="color:#888;">vs</span> 나</h2>'
        f'<p style="text-align:center;color:#a0a0c0;">🚩 {node["region"]} &nbsp;|&nbsp; 🐾 {enemy.state}</p>',
        unsafe_allow_html=True
    )

    col_img, col_log = st.columns([4, 5])

    with col_img:
        st.markdown(
            f'<div style="background:#111122;border:1px solid #2a2a5a;border-radius:12px;'
            f'padding:16px;text-align:center;">'
            f'<p style="color:#f0c040;font-size:1.2rem;font-weight:bold;">{enemy.species}</p>'
            f'<div style="background:#222240;height:180px;border-radius:8px;'
            f'display:flex;align-items:center;justify-content:center;'
            f'font-size:4rem;">🐾</div>'
            f'<p style="margin-top:8px;color:#aaa;font-size:0.85rem;">{enemy.state}</p>'
            f'</div>',
            unsafe_allow_html=True
        )
        st.markdown(f'**{enemy.species} HP**')
        st.progress(max(0, enemy.hp) / 100)
        st.markdown(f'**나의 HP**')
        st.progress(max(0, user.hp) / 100)

    with col_log:
        log_html_parts = []
        for entry in st.session_state.battle_log:
            if entry['role'] == 'user':
                log_html_parts.append(
                    f'<div style="background:#1e3a2a;border-left:3px solid #2ecc71;'
                    f'border-radius:8px;padding:10px 14px;margin-bottom:8px;">'
                    f'<b style="color:#2ecc71;">👤 나의 행동</b><br>{entry["content"]}</div>'
                )
            else:
                log_html_parts.append(
                    f'<div style="background:#1e1e3a;border-left:3px solid #e74c3c;'
                    f'border-radius:8px;padding:10px 14px;margin-bottom:8px;">'
                    f'<b style="color:#e74c3c;">🤖 판정 결과</b><br>{entry["content"]}</div>'
                )

        if log_html_parts:
            st.markdown(
                f'<div style="height:300px;overflow-y:auto;padding-right:4px;">'
                + ''.join(log_html_parts) +
                f'</div>',
                unsafe_allow_html=True
            )
        else:
            st.markdown(
                '<div style="height:300px;display:flex;align-items:center;'
                'justify-content:center;color:#555;font-size:0.9rem;">'
                '전투 로그가 여기에 표시됩니다.</div>',
                unsafe_allow_html=True
            )

    st.markdown('---')
    
    if st.session_state.battle_end_status:
        _render_battle_end_screen()
    else:
        _render_input_area(user, enemy, mode)
        if not st.session_state.battle_log and not st.session_state.waiting_input:
            _process_turn(user, enemy, mode)


def _render_battle_end_screen():
    status = st.session_state.battle_end_status
    
    if status == 'VICTORY':
        st.success(f'🏆 전투 승리! {st.session_state.battle_enemy.species}을(를) 제압했습니다.')
        if st.button('🗺️ 다음 단계로 (지도 보기)', use_container_width=True, type='primary'):
            st.session_state.cleared_path.append((st.session_state.current_floor, st.session_state.last_chosen_idx))
            st.session_state.current_floor += 1
            if st.session_state.current_floor >= 3:
                st.session_state.game_phase = 'RESULT'
                st.session_state.result = 'VICTORY'
            else:
                st.session_state.game_phase = 'MAP'
            st.rerun()
    else:
        st.error('💀 전투 패배... 치명상을 입었습니다.')
        if st.button('📊 결과 보기', use_container_width=True, type='primary'):
            st.session_state.game_phase = 'RESULT'
            st.session_state.result = 'DEFEAT'
            st.rerun()


def _process_turn(user: User, enemy: Enemy, mode: str):
    chain         = st.session_state.chain
    user_action   = st.session_state.user_action
    turn_count    = st.session_state.turn_count
    current_state = st.session_state.current_state

    is_first_turn = (turn_count == 0)

    ai_input_action = user_action
    if is_first_turn:
        ai_input_action = "[시스템 지시] 전투가 막 시작되었습니다. 유저는 아직 아무 행동도 하지 않았습니다. referee_decision은 '전투가 시작되었습니다.', turn_summary는 '전투 시작', 모든 damage는 0으로 처리하고, 적의 첫 등장 반응만 생생하게 묘사하세요."

    with st.spinner('⚔️ 심판이 결과를 판정 중입니다...'):
        try:
            response = get_response(chain, user, enemy, ai_input_action, turn_count, current_state)
        except Exception as e:
            st.error(f'AI 판정 오류: {e}')
            return

    ud = response.user_damage
    user.update_hp(
        ud.head_damage, ud.body_damage,
        ud.right_arm_damage, ud.left_arm_damage,
        ud.right_leg_damage, ud.left_leg_damage
    )
    user.update_state(response.next_turn_state.user_state)
    enemy.update_hp(response.enemy_damage)
    enemy.update_state(response.next_turn_state.enemy_state)

    st.session_state.turn_count    += 1
    st.session_state.current_state  = {
        'user_state': response.next_turn_state.user_state,
        'enemy_state': response.next_turn_state.enemy_state,
        'history_summary': response.next_turn_state.history_summary,
    }

    if not is_first_turn:
        st.session_state.battle_log.append({'role': 'user', 'content': user_action})
        turn_summary = getattr(response, 'turn_summary', '')
        ai_text = (
            f'**{response.referee_decision}**\n\n'
            f'{response.enemy_action}\n\n'
            f'📊 *{turn_summary}*' if turn_summary else ''
        )
        st.session_state.battle_log.append({'role': 'ai', 'content': ai_text})
    else:
        ai_text = f'🚨 **야생의 {enemy.species}와(과) 마주쳤습니다!**\n\n{response.enemy_action}'
        st.session_state.battle_log.append({'role': 'ai', 'content': ai_text})

    if mode == 'Easy' and hasattr(response, 'next_turn_actions'):
        acts = response.next_turn_actions
        st.session_state.next_actions = [
            acts.selection_1, acts.selection_2,
            acts.selection_3, acts.selection_4
        ]

    st.session_state.waiting_input = True

    if user.hp <= 0:
        st.session_state.battle_end_status = 'DEFEAT'
    elif enemy.hp <= 0:
        st.session_state.battle_end_status = 'VICTORY'

    st.rerun()


def _render_input_area(user: User, enemy: Enemy, mode: str):
    if not st.session_state.waiting_input:
        return 

    if mode == 'Easy':
        actions = st.session_state.next_actions
        if actions:
            st.markdown('**다음 행동을 선택하세요:**')
            for i, action in enumerate(actions):
                if st.button(f'선택지 {i+1}: {action}', key=f'btn_{st.session_state.turn_count}_{i}', use_container_width=True):
                    st.session_state.user_action   = action
                    st.session_state.waiting_input = False
                    _process_turn(user, enemy, mode)
        else:
            if st.button('⚔️ 전투 계속하기', use_container_width=True, type='primary'):
                st.session_state.waiting_input = False
                _process_turn(user, enemy, mode)

    else: 
        with st.form(key=f'hard_input_{st.session_state.turn_count}', clear_on_submit=True):
            cols = st.columns([8, 1])
            with cols[0]:
                text = st.text_input('', placeholder='다음 행동을 구체적으로 묘사하세요...', label_visibility='collapsed')
            with cols[1]:
                submitted = st.form_submit_button('전송')
            if submitted and text.strip():
                st.session_state.user_action   = text.strip()
                st.session_state.waiting_input = False
                _process_turn(user, enemy, mode)