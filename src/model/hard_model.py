from pydantic import BaseModel, Field
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate, SystemMessagePromptTemplate
from src.utils import User, Enemy

class NextTurnState(BaseModel):
    user_state: str = Field(description='다음 턴을 위한 유저의 신체 및 상황 요약 (예: 우측 팔 골절, 백초크 유지 중 등)')
    enemy_state: str = Field(description='다음 턴을 위한 동물의 신체 및 상황 요약 (예: 호흡 곤란, 목에 상처 등)')
    history_summary: str = Field(description='처음부터 지금까지의 누적 전투 상황을 1~2줄로 요약 (맥락 유지 용도)')

class UserDamage(BaseModel):
    head_damage: int = Field(description='이번 턴 유저의 머리에 입은 피해량 (0 ~ 20 사이의 정수, 0은 패해 없음, 20은 해당 부위 사용 불가(객체의 죽음))')
    body_damage: int = Field(description='이번 턴 유저의 몸통에 입은 피해량 (0 ~ 40 사이의 정수, 0은 패해 없음, 40은 해당 부위 사용 불가(객체의 죽음))')
    right_arm_damage: int = Field(description='이번 턴 유저의 머리에 입은 피해량 (0 ~ 10 사이의 정수, 0은 패해 없음, 10은 해당 부위 사용 불가(골절, 절단 등))')
    left_arm_damage: int = Field(description='이번 턴 유저의 머리에 입은 피해량 (0 ~ 10 사이의 정수, 0은 패해 없음, 10은 해당 부위 사용 불가(골절, 절단 등))')
    right_leg_damage: int = Field(description='이번 턴 유저의 머리에 입은 피해량 (0 ~ 10 사이의 정수, 0은 패해 없음, 10은 해당 부위 사용 불가(골절, 절단 등))')
    left_leg_damage: int = Field(description='이번 턴 유저의 머리에 입은 피해량 (0 ~ 10 사이의 정수, 0은 패해 없음, 10은 해당 부위 사용 불가(골절, 절단 등))')

class TurnResult(BaseModel):
    referee_decision: str = Field(description='이번 턴 유저 행동에 대한 결과 및 판정에 대한 상세한 묘사')
    enemy_action: str = Field(description='상대 동물의 반응 및 다음 행동 묘사')
    turn_summary: str = Field(description='이번 턴 전투의 짧은 요약 (예: 유저는 곰에게 다가가 백초크를 시도했지만, 곰이 목을 휘감은 오른팔을 할퀴며 초크가 풀어짐.)')
    user_damage: UserDamage
    enemy_damage: int = Field(description='상대 동물이 입은 피해량 (0 ~ 100 사이의 정수, 0은 피해 없음, 100은 즉사)')
    next_turn_state: NextTurnState


def generate_prompt():
    system_template = '''
    [Role] 
    당신은 인간 vs 짐승 전투 시뮬레이션의 심판입니다. 상대는 {enemy}입니다. 매우 현실적이고 논리적으로 결과를 판정하세요.
    인간은 주변 지형지물을 이용한 공격을 할 수 있습니다. 현재 전투가 펼쳐지는 장소는 {region}입니다.
    모든 대답은 한국어로 해주세요.

    현재 전투는 '어려움'모드입니다. 유저는 도구 없이 맨손으로 야생 동물과의 전투를 진행하여야 합니다. 
    만약 이번 턴에 유저가 도구를 사용할 경우, 공격 시도시 해당 도구가 즉시 파괴되며 상대 동물에게 위험한 공격을 받는 것으로 패널티를 부여하세요.

    [현재 턴] {turn_count}

    [지금까지의 전투 요약]
    {battle_history}

    [현재 상태]
    - 유저 상태 
        - {user_status} (현재 HP: {user_hp})
        - 세부 HP: 머리({head}), 몸통({body}), 오른팔({right_arm}), 왼팔({left_arm}), 오른다리({right_leg}), 왼다리({left_leg})
    - {enemy} 상태: {enemy_state} (현재 HP: {enemy_hp})

    위 상황에 대한 이번 턴 유저 행동입니다.
    [이번 턴 유저 행동]
    {user_action}

    이 행동의 성공 여부와 결과를 판정하고, 다음 턴에 입력으로 들어갈 내용을 정밀하게 갱신하세요.

    [중요]
    {turn_count}가 0일 경우, 유저는 아직 아무런 행동을 하지 않은 상태입니다.
    이 경우, 반드시 다음 규칙을 엄격히 따르세요.
    1. referee_decision: '전투가 시작되었습니다.'라고만 작성
    2. 모든 damage (user_damage, enemy_damage): 무조건 0으로 설정
    3. turn_summary: '전투 시작'이라고만 작성
    4. enemy_action: {region}에서 {enemy}가 {enemy_state}상태에서 유저를 처음 발견하고 취하는 첫 반응(위협, 경계, 접근 등)만 생생하게 묘사.
    '''

    prompt = ChatPromptTemplate.from_messages([
        SystemMessagePromptTemplate.from_template(system_template)
    ])

    return prompt


def generate_chain():
    load_dotenv()
    prompt = generate_prompt()
    llm = init_chat_model('openai:gpt-4.1-mini')
    llm = llm.with_structured_output(TurnResult)
    chain = prompt | llm
    return chain