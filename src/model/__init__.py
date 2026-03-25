from src.utils import User, Enemy

def get_response(chain, USER: User, ENEMY: Enemy, user_action, turn_count, current_state):
    response = chain.invoke({
        "enemy": ENEMY.species,
        'region': ENEMY.region,
        "turn_count": turn_count,
        "battle_history": current_state["history_summary"],
        "user_status": USER.state,
        "user_hp": USER.hp,
        'head': USER.head, 
        'body': USER.body, 
        'right_arm': USER.right_arm, 
        'left_arm': USER.left_arm, 
        'right_leg': USER.right_leg, 
        'left_leg': USER.left_leg,
        "enemy_state": ENEMY.state,
        "enemy_hp": ENEMY.hp,
        "user_action": user_action
    })
    return response