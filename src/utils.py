class User():
    def __init__(self):
        self.hp = 100
        self.head = 20
        self.body = 40
        self.right_arm = 10
        self.left_arm = 10
        self.right_leg = 10
        self.left_leg = 10
        self.state = '온몸이 온전한 상태입니다. 기분 좋은 긴장감이 온 몸에 흐릅니다.'
    
    def update_state(self, next_state):
        self.state = next_state

    def update_hp(self, h_d, b_d, ra_d, la_d, rl_d, ll_d):
        self.head = max(0, self.head - h_d)
        self.body = max(0, self.body - b_d)
        self.right_arm = max(0, self.right_arm - ra_d)
        self.left_arm = max(0, self.left_arm - la_d)
        self.right_leg = max(0, self.right_leg - rl_d)
        self.left_leg = max(0, self.left_leg - ll_d)
        self.hp = sum([self.head, self.body, self.right_arm, self.left_arm, self.right_leg, self.left_leg])
        
        if self.head == 0:
            self.hp = 0
        if self.body == 0:
            self.hp = 0


class Enemy():
    def __init__(self, enemy, enemy_feature, region):
        self.species = enemy
        self.state = enemy_feature
        self.region = region
        self.hp = 100
    
    def update_state(self, next_state):
        self.state = next_state

    def update_hp(self, damage):
        self.hp -= damage