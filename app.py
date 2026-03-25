import streamlit as st

st.set_page_config(page_title="최강의 동물", layout="wide", initial_sidebar_state="expanded")

from src.views.common import load_global_css, init_state
from src.views.lobby import show_lobby
from src.views.map_view import show_map
from src.views.battle import show_battle
from src.views.result import show_result

load_global_css()
init_state()

phase = st.session_state.game_phase

if phase == "LOBBY":
    show_lobby()
elif phase == "MAP":
    show_map()
elif phase == "BATTLE":
    show_battle()
elif phase == "RESULT":
    show_result()