import streamlit as st
from src.views.common import render_silhouette_sidebar, img_to_b64
from src.utils import Enemy

_LEVEL_COLORS = {
    'level_3': '#8b2020',
    'level_2': '#1a5276',
    'level_1': '#145a32',
}

_LEVEL_LABELS = {
    'level_3': 'Level 3  (Boss)',
    'level_2': 'Level 2',
    'level_1': 'Level 1  (Start)',
}

_PATHS = {
    0: {0: [0], 1: [0, 1], 2: [1, 2], 3: [2]},
    1: {0: [0], 1: [0, 1], 2: [1]}
}

def show_map():
    render_silhouette_sidebar(st.session_state.user)

    st.markdown(
        f'<h1 style="text-align:center;">📍 현재 진행도: Level {st.session_state.current_floor + 1}</h1>',
        unsafe_allow_html=True
    )

    game_map = st.session_state.game_map
    display_levels = [('level_3', 2), ('level_2', 1), ('level_1', 0)]

    for i, (level_key, floor_num) in enumerate(display_levels):
        nodes = game_map[level_key]
        color = _LEVEL_COLORS[level_key]
        label = _LEVEL_LABELS[level_key]

        st.markdown('---')

        st.markdown(
            f'<p style="text-align:center;color:#888;font-size:0.9rem;margin-bottom:10px;">'
            f'<b>{label}</b></p>',
            unsafe_allow_html=True
        )

        cols = st.columns(len(nodes))
        for idx, node in enumerate(nodes):
            is_cleared    = floor_num < st.session_state.current_floor
            is_accessible = _is_accessible(floor_num, idx)

            with cols[idx]:
                if is_cleared:
                    if (floor_num, idx) in st.session_state.cleared_path:
                        b64_clear = img_to_b64('./src/image/clear.png')
                        img_html = f'<img src="data:image/png;base64,{b64_clear}" style="position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);opacity:0.2;width:50%;" />' if b64_clear else ''
                        st.markdown(
                            f'<div style="position:relative;background:#2e4a2e;border:2px solid #2ecc71;'
                            f'border-radius:20px;padding:10px;text-align:center;'
                            f'color:#fff;font-size:0.75rem;min-height:70px;'
                            f'display:flex;align-items:center;justify-content:center;overflow:hidden;box-shadow: 0 0 10px rgba(46, 204, 113, 0.4);">'
                            f'{img_html}'
                            f'<div style="z-index:1;">✅ {node['enemy']}<br><span style="font-size:0.65rem;color:#ccc;">{node['region']}</span></div>'
                            f'</div>',
                            unsafe_allow_html=True
                        )
                    else:
                        st.markdown(
                            f'<div style="background:#151515;border:2px solid #333;'
                            f'border-radius:20px;padding:10px;text-align:center;'
                            f'color:#555;font-size:0.75rem;min-height:70px;'
                            f'display:flex;align-items:center;justify-content:center;">'
                            f'🔒 {node['enemy']}<br><span style="font-size:0.65rem;">{node['region']}</span>'
                            f'</div>',
                            unsafe_allow_html=True
                        )
                else:
                    btn_label = (
                        f'{"🐾" if is_accessible else '🔒'} {node['enemy']}\n'
                        f'({node['region']})\n'
                        f'[{node['enemy_feature']}]'
                    )
                    btn_key = f'node_{floor_num}_{idx}'
                    
                    if is_accessible:
                        st.markdown(
                            f'<style>div[data-testid="stButton"] button[kind="primary"]'
                            f'{{background-color:{color} !important;border-color:{color} !important;}}</style>',
                            unsafe_allow_html=True
                        )
                        
                    clicked = st.button(
                        btn_label,
                        key=btn_key,
                        disabled=not is_accessible,
                        type='primary' if is_accessible else 'secondary',
                        use_container_width=True
                    )
                    if clicked:
                        _enter_battle(node, idx)

        st.markdown('---')

        if level_key != 'level_1':
            child_key = display_levels[i+1][0]
            _draw_connection_lines(floor_num, len(nodes), len(game_map[child_key]))


def _draw_connection_lines(upper_floor_num: int, n_upper: int, n_lower: int):
    h = 60
    lower_floor_num = upper_floor_num - 1
    mapping = _PATHS.get(lower_floor_num, {})
    
    current_f = st.session_state.current_floor
    last_idx = st.session_state.last_chosen_idx

    lines = []
    for src_idx, tgt_list in mapping.items():
        for tgt_idx in tgt_list:
            px = f'{(tgt_idx + 0.5) / n_upper * 100}%'
            cx = f'{(src_idx + 0.5) / n_lower * 100}%'
            is_active = (current_f == upper_floor_num and last_idx == src_idx)
            color = '#f0c040' if is_active else '#3a3a4a'
            stroke_w = '3' if is_active else '1.5'
            dash = '' if is_active else 'stroke-dasharray="6,4"'
            
            lines.append(
                f'<line x1="{px}" y1="0" x2="{cx}" y2="{h}" '
                f'stroke="{color}" stroke-width="{stroke_w}" {dash}/>'
            )
            
    svg = (f'<svg width="100%" height="{h}" style="display:block; margin: 0 auto;">'
           f'{"".join(lines)}</svg>')
    st.markdown(svg, unsafe_allow_html=True)


def _is_accessible(floor_num: int, idx: int) -> bool:
    current = st.session_state.current_floor
    if floor_num != current: return False 
    if current == 0: return True 
    last = st.session_state.last_chosen_idx
    if last is None: return True
    return idx in _PATHS[current - 1].get(last, [])


def _enter_battle(node: dict, idx: int):
    enemy = Enemy(
        enemy=node['enemy'],
        enemy_feature=node['enemy_feature'],
        region=node['region']
    )
    st.session_state.battle_enemy   = enemy
    st.session_state.selected_node  = node
    st.session_state.last_chosen_idx = idx
    st.session_state.battle_log     = []
    st.session_state.turn_count     = 0
    st.session_state.next_actions   = []
    st.session_state.waiting_input  = False
    st.session_state.battle_end_status = None
    st.session_state.current_state  = {
        'user_state': st.session_state.user.state,
        'enemy_state': enemy.state,
        'history_summary': f'유저와 {enemy.species}가 서로를 발견했고, 지금 막 전투를 시작하였습니다.'
    }
    st.session_state.user_action = '첫 조우'
    st.session_state.game_phase  = 'BATTLE'
    st.rerun()
