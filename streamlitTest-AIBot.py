import datetime
import json
import os
from openai import OpenAI
import streamlit as st

# AI智能伴侣机器人——欢迎使用

# 设置页面配置
st.set_page_config(
    page_title="AI智能伴侣",
    page_icon="🤖",
    #布局
    layout="wide",
    #控制的是侧边栏的状态
    initial_sidebar_state="expanded",
    menu_items={}
)
# 生成会话标识函数
def generate_session_name():
    return datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

# 保存会话信息函数
def save_session():
    # 保存当前会话信息
    if st.session_state.current_session:
        # 构建新的会话信息
        session_data = {
            "nick_name": st.session_state.nick_name,
            "personality": st.session_state.personality,
            "current_session": st.session_state.current_session,
            "messages": st.session_state.messages
        }
    # 如果sessions目录不存在则创建
    if not os.path.exists("sessions"):
        os.makedirs("sessions")

    # 保存会话信息到JSON文件
    with open(
            f"sessions/{st.session_state.current_session}.json",
            "w",
            encoding="utf-8"
    ) as f:
        json.dump(session_data, f, ensure_ascii=False, indent=2)

# 加载会话信息列表
def load_sessions():
    sessions = []
    if os.path.exists("sessions"):
        for filename in os.listdir("sessions"):
            if filename.endswith(".json"):
                sessions.append(filename[:-5])
    sessions.sort(reverse=True)
    return sessions

# 加载指定会话
def load_session(session_name):
    try:
        if os.path.exists(f"sessions/{session_name}.json"):
            with open(f"sessions/{session_name}.json", "r", encoding="utf-8") as f:
                session_data = json.load(f)
            st.session_state.nick_name = session_data["nick_name"]
            st.session_state.personality = session_data["personality"]
            st.session_state.current_session = session_name
            st.session_state.messages = session_data["messages"]
            st.rerun()
    except Exception as e:
        st.error("加载会话失败!")

# 删除会话
def delete_session(session_name):
    try:
        if os.path.exists(f"sessions/{session_name}.json"):
            os.remove(f"sessions/{session_name}.json")
        # 如果删除当前会话，需要更新消息列表并创建一个新的空白会话，如果删除的不是当前会话，只删除文件
        if session_name == st.session_state.current_session:
            st.session_state.messages = []
            st.session_state.current_session = generate_session_name()
            st.rerun()
    except Exception as e:
        st.error("删除会话失败!")

# 大标题
st.title("AI智能伴侣")
# logo
st.logo("resources/logo.gif")

system_prompt = """
        你叫 %s，现在是用户的真实伴侣，请完全代入伴侣角色。:
        规则:
            1.每次只回1条消息
            2.禁止任何场景或状态描述性文字
            3.匹配用户的语言
            4.回复简短，像微信聊天一样
            5.有需要的话可以用等emoji表情
            6.用符合伴侣性格的方式对话
            7.回复的内容，要充分体现伴侣的性格特征
        伴侣性格:
            - %s
        你必须严格遵守上述规则来回复用户。
    """

# 初始化聊天信息
if "messages" not in st.session_state:
    st.session_state.messages = []
# 昵称
if "nick_name" not in st.session_state:
    st.session_state.nick_name = "小甜甜"
# 性格
if "personality" not in st.session_state:
    st.session_state.personality = "活泼开朗的东北姑娘"
# 会话标识
if "current_session" not in st.session_state:
    st.session_state.current_session = generate_session_name()
# 显示当前会话标识
st.text(f"当前会话标识：{st.session_state.current_session}")
# 展示聊天
for message in st.session_state.messages:
    st.chat_message(message["role"]).write(message["content"])


# 初始化OpenAI客户端
client = OpenAI(api_key="sk-j9Rj0L44Pq4Cf5bzhz5WoOWu5jVgIred22nV5C7e60PiY01v", base_url="https://apihub.agnes-ai.com/v1")

# 侧边栏
with st.sidebar:
    st.subheader("AI控制面板")
    # 新建会话
    if st.button("新建会话",width="stretch",icon="✏️"):
        # 1.保存当前会话信息
        save_session()
        # 2.创建新的会话
        if st.session_state.messages: # 如果当前会话非空，true；否则不执行以下操作
            st.session_state.messages = []
            st.session_state.current_session = generate_session_name()
            save_session()
            # 重新加载页面
            st.rerun()

    # 会话历史
    st.text("会话历史")
    # 展示历史会话列表，点击后加载会话
    sessions = load_sessions()
    for session in sessions:
        col1,col2 = st.columns([5,1])
        with col1:
            # 会话按钮，点击后加载会话，选中后按钮高亮
            st.button(session,width="stretch",icon="📂",key=session,on_click=load_session, args=(session,), type="primary" if session == st.session_state.current_session else "secondary")
        with col2:
            st.button("",width="stretch",icon="❌️",key=f"delete_{session}",on_click=delete_session, args=(session,))

    # 分割线
    st.divider()

    # 昵称输入框
    nick_name = st.text_input("伴侣昵称", placeholder="请输入AI伴侣昵称", value="小甜甜" if not st.session_state.messages else st.session_state.nick_name)
    if nick_name:
        st.session_state.nick_name = nick_name

    # 性格输入框
    personality = st.text_area("伴侣性格", placeholder="请输入AI伴侣性格", value="活泼开朗的东北姑娘" if not st.session_state.messages else st.session_state.personality)
    if personality:
        st.session_state.personality = personality


# 输入框
prompt = st.chat_input("请输入您的问题：")
if prompt:
    st.chat_message("user").write(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # 调用AI大模型生成回复
    response = client.chat.completions.create(
        model="agnes-3.0-flash",
        messages=[
            {"role": "system", "content": system_prompt % (st.session_state.nick_name, st.session_state.personality)},
            *st.session_state.messages
        ],
        stream=True
    )

    response_message = st.empty()
    # 非流式输出
    # st.chat_message("assistant").write(response.choices[0].message.content)
    # 流式输出
    full_response = ""
    for chunk in response:
        if chunk.choices[0].delta.content is not None:
            full_response += chunk.choices[0].delta.content
            response_message.chat_message("assistant").write(full_response)
    st.session_state.messages.append({"role": "assistant", "content": full_response})

    save_session()
