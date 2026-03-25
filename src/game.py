import pandas as pd
import random
from src.model import get_response
from src.utils import User, Enemy

selections = {
    'level_1': {
        'animals' : ['들개(중형견)', '고라니', '수탉', '삵', '원숭이', '고슴도치', '토끼'],
        'k': 4
        },
    'level_2':{
        'animals' : ['멧돼지', '침팬지', '표범', '말레이곰(유아기)', '하이에나', '늑대', '치타'],
        'k': 3
        },
    'level_3': {
        'animals' : ['호랑이', '코끼리', '고릴라', '사자', '불곰', '기린', '악어'],
        'k': 2
        },
    'features': [
        '온순함 (공격 의사 낮음)',
        '경계심이 강함 (가까이 가면 공격할 수도 있음)',
        '허기짐 (먹이를 탐색 중임)',
        '매우 흉포함 (피 냄새를 맡고 흥분함)',
        '폭주 상태 (아드레날린 수치가 정점임)',
        '부상 중 (뒷다리가 불편해 보임)',
        '영역 수호 중 (자신의 구역을 침범당해 극도로 예민함)',
        '영양실조 (오랜 굶주림으로 탈진 상태임)',
        '새끼를 보호 중 (평소보다 파괴력이 2배 강함)',
        '은신 중 (주변 환경과 동화되어 기습을 노림)'
    ],
    'regions': ['놀이터', '울창한 숲', '밀림', '늪지대', '해변가', '사막', '사바나', '광활한 초원']
}


def init_level(selections=selections):
    level_info = {'level_1': {}, 'level_2': {}, 'level_3': {}}

    for level in ['level_1', 'level_2', 'level_3']:
        info_list = []
        k = selections[level]['k']
        enemy_list = random.sample(selections[level]['animals'], k=k)
        enemy_feature_list = random.choices(selections['features'], k=k)
        region_list = random.choices(selections['regions'], k=k)

        for i in range(k):
            info = {
                'enemy': enemy_list[i],
                'enemy_feature': enemy_feature_list[i],
                'region': region_list[i]
            }
            info_list.append(info)
        level_info[level] = info_list

    return level_info


def cal_turn(mode, USER:User, ENEMY:Enemy, response, turn_count):
    user_d = response.user_damage
    USER.update_hp(user_d.head_damage, user_d.body_damage, user_d.right_arm_damage, user_d.left_arm_damage, user_d.right_leg_damage, user_d.left_leg_damage)
    USER.update_state(response.next_turn_state.user_state)
    
    ENEMY.update_hp(response.enemy_damage)
    ENEMY.update_state(response.next_turn_state.enemy_state)

    turn_count += 1

    current_state = {
        "user_state": USER.state,
        "enemy_state": ENEMY.state,
        "history_summary": response.next_turn_state.history_summary
    }

    if mode == 'Easy': 
        next_turn_actions = response.next_turn_actions
        next_actions = [
            next_turn_actions.selection_1,
            next_turn_actions.selection_2,
            next_turn_actions.selection_3,
            next_turn_actions.selection_4
        ]
        print('[다음 선택지 중 당신의 행동을 선택하세요.]')
        for i, next_action in enumerate(next_actions):
            print(f'{i+1}) {next_action}')
        user_input = int(input('선택하세요. (숫자만 입력)')) - 1
        user_action = next_actions[user_input]

    else:
        user_action = None
    
    return USER, ENEMY, turn_count, current_state, user_action


def play_turn(mode, chain, USER:User, ENEMY:Enemy, user_action, turn_count, current_state):
    response = get_response(chain, USER, ENEMY, user_action, turn_count, current_state)
    return cal_turn(mode, USER, ENEMY, response, turn_count)


def play_level(mode, chain, USER:User, level_info, level, selection_num):
    enemy_info = level_info[level][selection_num]
    ENEMY = Enemy(
        enemy=enemy_info['enemy'],
        enemy_feature=enemy_info['enemy_feature'],
        region=enemy_info['region']
    )

    current_state = {
        'user_state': USER.state,
        'enemy_state': ENEMY.state,
        'history_summary': f'유저와 {ENEMY.species}가 서로를 발견했고, 지금 막 전투를 시작하였습니다.'
    }

    user_action = '아직 행동하기 이전입니다.'

    turn_count = 0

    while True:
        if USER.hp == 0:
            print('당신은 패배하였습니다.')
            return '패배'

        elif ENEMY.hp == 0:
            print('당신은 승리하였습니다.')
            return '승리'

        else:
            if mode == 'Hard':
                user_action = input('다음 행동을 입력해주세요.')
                USER, ENEMY, turn_count, current_state, _ = play_turn(mode, chain, USER, ENEMY, user_action, turn_count, current_state)

            else:
                USER, ENEMY, turn_count, current_state, user_action = play_turn(mode, chain, USER, ENEMY, user_action, turn_count, current_state)