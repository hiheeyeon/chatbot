import streamlit as st
from openai import OpenAI

# Show title and description.
st.title("💬 Chatbot")
st.write(
    "This is a simple chatbot that uses OpenAI's GPT-3.5 model to generate responses. "
    "To use this app, you need to provide an OpenAI API key, which you can get [here](https://platform.openai.com/account/api-keys). "
    "You can also learn how to build this app step by step by [following our tutorial](https://docs.streamlit.io/develop/tutorials/llms/build-conversational-apps)."
)

# Ask user for their OpenAI API key via `st.text_input`.
# Alternatively, you can store the API key in `./.streamlit/secrets.toml` and access it
# via `st.secrets`, see https://docs.streamlit.io/develop/concepts/connections/secrets-management
openai_api_key = st.text_input("OpenAI API Key", type="password")
if not openai_api_key:
    st.info("Please add your OpenAI API key to continue.", icon="🗝️")
else:

    # Create an OpenAI client.
    client = OpenAI(api_key=openai_api_key)

    # Create a session state variable to store the chat messages. This ensures that the
    # messages persist across reruns.
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Display the existing chat messages via `st.chat_message`.
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Create a chat input field to allow the user to enter a message. This will display
    # automatically at the bottom of the page.
    if prompt := st.chat_input("What is up?"):

        # Store and display the current prompt.
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # Generate a response using the OpenAI API.
        stream = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": m["role"], "content": m["content"]}
                for m in st.session_state.messages
            ],
            stream=True,
        )

        # Stream the response to the chat using `st.write_stream`, then store it in 
        # session state.
        with st.chat_message("assistant"):
            response = st.write_stream(stream)
        st.session_state.messages.append({"role": "assistant", "content": response})

import streamlit as st

# 1. MBTI별 여행지+맛집 데이터
mbti_destinations = {
    "ISTJ": {
        "location": "경주",
        "style": "역사 유적 산책",
        "food": "황남빵, 경주 한정식",
        "reason": "계획적이고 차분한 여행을 선호하는 ISTJ에겐 신라 유적의 경주가 잘 어울려요."
    },
    "ENFP": {
        "location": "강릉·양양",
        "style": "바다·카페·활동 여행",
        "food": "초당순두부, 강릉 커피거리 디저트",
        "reason": "새로운 경험을 즐기는 ENFP는 바다와 다양한 카페가 많은 강릉·양양이 어울려요."
    },
    "INFP": {
        "location": "통영",
        "style": "조용한 항구·섬 힐링",
        "food": "충무김밥, 통영 물회",
        "reason": "감성 충전과 평화를 사랑하는 INFP라면 조용한 통영과 맛있는 해산물이 잘 맞아요."
    },
    "ESTJ": {
        "location": "서울 도심",
        "style": "효율적인 도시 여행",
        "food": "광장시장 빈대떡, 육회비빔밥",
        "reason": "계획적으로 움직이는 ESTJ에겐 맛집과 즐길거리가 촘촘한 서울 중심 추천!"
    }
    # 원하면 MBTI 16종 전체로 계속 추가해도 됩니다!
}

# 2. MBTI 질문지(12문항)
mbti_questions = [
    # E/I
    ("여럿이 노는 게 편하다", "E", "혼자가 편하다", "I"),
    ("모임 가면 에너지가 쌓인다", "E", "모임 뒤엔 휴식이 필요하다", "I"),
    ("낯선 사람과 대화가 쉽다", "E", "불편하거나 어렵다", "I"),
    # S/N
    ("설명은 구체적일수록 좋다", "S", "대강 전체만 알아도 좋다", "N"),
    ("과거 경험에 비중을 둔다", "S", "미래 상상/아이디어를 더 많이 생각", "N"),
    ("정보는 팩트 중심이 좋다", "S", "컨셉·아이디어 중심이 좋다", "N"),
    # T/F
    ("논쟁에서 결과/효율이 더 중요", "T", "분위기·관계가 더 중요", "F"),
    ("친구 고민 듣고 해결책 제시", "T", "위로·공감을 먼저 한다", "F"),
    ("결정 내릴 때 논리적 분석 위주", "T", "상대방 감정 고려 위주", "F"),
    # J/P
    ("여행 준비, 미리 철저히", "J", "필요할 때 챙김", "P"),
    ("계획대로 움직이는 게 편함", "J", "즉흥적으로 결정도 즐거움", "P"),
    ("불확실한 변화 싫음", "J", "계획이 바뀌어도 오히려 좋음", "P"),
]

# 3. Streamlit UI 및 로직
st.set_page_config(page_title="MBTI 여행&맛집 챗봇", page_icon="🧳", layout="centered")
st.title("🧳 MBTI 기반 국내 여행지·맛집 추천 챗봇")

st.markdown(
"""
- **MBTI를 모르면 'MBTI 검사하기' 버튼을 눌러 테스트(12문항)를 하세요.**
- 이미 MBTI를 알고 있다면 바로 4글자를 입력하세요!
""")

if "test_answers" not in st.session_state:
    st.session_state.test_answers = []
if "test_step" not in st.session_state:
    st.session_state.test_step = 0
if "mbti_result" not in st.session_state:
    st.session_state.mbti_result = ""

tab1, tab2 = st.tabs(["MBTI 검사하기", "바로 추천받기(알고 있을 때)"])

with tab1:
    if st.session_state.test_step < len(mbti_questions):
        q, a1, a2, _ = mbti_questions[st.session_state.test_step]
        choice = st.radio(f"Q{st.session_state.test_step+1}. {q}", [f"A. {a1}", f"B. {a2}"], key=f"test_q_{st.session_state.test_step}")
        if st.button("다음", key=f"next_{st.session_state.test_step}"):
            st.session_state.test_answers.append(0 if choice.startswith("A") else 1)
            st.session_state.test_step += 1
            st.experimental_rerun()
    elif st.session_state.test_step == len(mbti_questions):
        # 점수 집계 후 MBTI 결정
        scores = {"E": 0,"I": 0,"S": 0,"N": 0,"T": 0,"F": 0,"J": 0,"P": 0}
        for i, ans in enumerate(st.session_state.test_answers):
            yes = mbti_questions[i][1]
            no = mbti_questions[i][3]
            if ans == 0:
                scores[yes] += 1
            else:
                scores[no] += 1
        mbti = ""
        mbti += "E" if scores["E"] >= scores["I"] else "I"
        mbti += "S" if scores["S"] >= scores["N"] else "N"
        mbti += "T" if scores["T"] >= scores["F"] else "F"
        mbti += "J" if scores["J"] >= scores["P"] else "P"
        st.session_state.mbti_result = mbti
        st.success(f"당신의 MBTI는 **{mbti}** 입니다!")
        if mbti in mbti_destinations:
            info = mbti_destinations[mbti]
            st.subheader(f"• [{mbti}] 추천 여행")
            st.write(f"- **여행지:** {info['location']}")
            st.write(f"- **여행 스타일:** {info['style']}")
            st.write(f"- **대표 음식/맛집:** {info['food']}")
            st.write(f"- **추천 이유:** {info['reason']}")
        else:
            st.warning("이 MBTI에 대한 추천이 아직 없습니다. 코드에 추가해서 확장할 수 있습니다!")
        if st.button("처음부터 다시 검사하기"):
            st.session_state.test_answers = []
            st.session_state.test_step = 0
            st.session_state.mbti_result = ""
            st.experimental_rerun()

with tab2:
    mbti_input = st.text_input("MBTI 4글자(예: ENFP)").upper()
    if st.button("추천 받기"):
        if mbti_input and len(mbti_input) == 4 and mbti_input.isalpha():
            if mbti_input in mbti_destinations:
                info = mbti_destinations[mbti_input]
                st.success(f"• [{mbti_input}] 추천 여행")
                st.write(f"- **여행지:** {info['location']}")
                st.write(f"- **여행 스타일:** {info['style']}")
                st.write(f"- **대표 음식/맛집:** {info['food']}")
                st.write(f"- **추천 이유:** {info['reason']}")
            else:
                st.warning("이 MBTI에 대한 추천이 아직 없습니다. 코드에 추가하세요!")
        else:
            st.error("정확히 네 글자 영문 MBTI를 입력하세요. 예) ENFP, ISTJ 등")

