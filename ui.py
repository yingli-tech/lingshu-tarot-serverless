import streamlit as st
import requests
from PIL import Image
import io
import time

# ========= 基础 =========
baseurl = "https://11uq5hgok5.execute-api.us-east-2.amazonaws.com/prod"

# 
S3_BASE = "https://yingli2026.s3.us-east-2.amazonaws.com/"

st.set_page_config(page_title="Tarot System", layout="wide")

# ========= 样式 =========
st.markdown("""
<style>
.stApp {
    background: linear-gradient(180deg, #0e1117, #1c1f26);
    color: #e5e5e5;
}
h1, h2, h3 {
    color: #d4af37;
}
.stButton>button {
    background-color: #1f2937;
    color: #d4af37;
    border-radius: 10px;
    border: 1px solid #d4af37;
}
</style>
""", unsafe_allow_html=True)

# ========= 页面切换 =========
# ========= 初始化页面 =========
if "page" not in st.session_state:
    st.session_state.page = "divination"

# ========= 顶部导航 =========
col1, col2, col3 = st.columns(3)

with col1:
    if st.button("🔮 Divination", use_container_width=True):
        st.session_state.page = "divination"

with col2:
    if st.button("📖 Retrieve", use_container_width=True):
        st.session_state.page = "retrieve"

with col3:
    if st.button("🔍 Search", use_container_width=True):
        st.session_state.page = "search"

st.markdown("---")

# ========= 工具函数 =========
def get_card_image(card_name, orientation):
    # 拼接URL（你可以根据命名规则调整）
    filename = card_name.lower().replace(" ", "_") + ".jpg"
    url = S3_BASE + filename

    try:
        r = requests.get(url)
        img = Image.open(io.BytesIO(r.content))

        # 👉 如果是逆位 → 旋转
        if orientation.lower() == "reversed":
            img = img.rotate(180)

        return img

    except:
        return None



def show_cards(cards):

    st.markdown("### 🖼 Cards")

    # 👉 创建一个三列布局：左右留白，中间放卡牌
    left, center, right = st.columns([1, 2, 1])

    with center:
        # 👉 固定最多3列（保证大小一致）
        cols = st.columns(3)

        for i, c in enumerate(cards):

            col = cols[i]

            with col:

                name = c.get("name", c.get("card_name"))
                orientation = c["orientation"]

                img = get_card_image(name, orientation)

                if img:
                    st.image(img, width=140)  # 👈 固定宽度（核心）

                st.markdown(
                    f"<div style='text-align:center'>{name}</div>",
                    unsafe_allow_html=True
                )

                st.caption(orientation)


# =========================
# 1️⃣ 主页面：Divination
# =========================
if st.session_state.page == "divination":

    st.title("🔮 Tarot Divination System")

    col1, col2 = st.columns(2)

    with col1:
        user_id = st.text_input("User ID")

    with col2:
        question = st.text_input("Your Question")

    if st.button("✨ Start Divination"):

        data = {
            "user_id": user_id,
            "question": question,
            "draw_mode": "auto",
            "spread_type": "three_card",
            "interpretation_mode": "guide",
            "num_cards": 3
        }

        try:
            with st.status("Reading in progress...", expanded=True) as status:

                st.write("Your personal reader <Lingshu> is interpreting...")
                time.sleep(2)

                st.write("<Lingshu> is analyzing your energy...")
                time.sleep(3)

                r = requests.post(baseurl + "/divination", json=data)

                if r.status_code != 200:
                    st.error(r.text)
                else:
                    body = r.json()

                    st.write("<Lingshu> has completed the reading.")
                    status.update(label="Complete", state="complete")

            # ===== 展示结果 =====
            st.subheader(f"Reading ID: {body['reading_id']}")

            st.markdown("### 🃏 Cards")
            show_cards(body["cards"])

            st.markdown("### ✨ Interpretation")
            st.write(body["interpretation"])

        except Exception as e:
            st.error(str(e))


# =========================
# 2️⃣ Retrieve Reading
# =========================
elif st.session_state.page == "retrieve":

    st.title("📖 Retrieve Reading")

    reading_id = st.text_input("Enter Reading ID")

    if st.button("Get Reading"):

        try:
            r = requests.get(baseurl + "/reading/" + reading_id)

            if r.status_code != 200:
                st.error(r.text)
            else:
                body = r.json()

                st.markdown("### Question")
                st.write(body["question"])

                st.markdown("### 🃏 Cards")
                show_cards(body["cards"])

                st.markdown("### ✨ Interpretation")
                st.write(body["interpretation"])

        except Exception as e:
            st.error(str(e))


# =========================
# 3️⃣ Search
# =========================
elif st.session_state.page == "search":

    st.title("🔍 Search Readings")

    col1, col2 = st.columns(2)

    with col1:
        user_id = st.text_input("User ID")

    with col2:
        tag = st.text_input("Tag")

    if st.button("Search"):

        try:
            r = requests.get(
                baseurl + f"/search?user_id={user_id}&tag={tag}"
            )

            if r.status_code != 200:
                st.error(r.text)
            else:
                results = r.json()

                if len(results) == 0:
                    st.info("No results found")
                else:
                    for r in results:
                        st.write(
                            f"ID {r['reading_id']} | {r['question']} | {r['created_at']}"
                        )

        except Exception as e:
            st.error(str(e))



st.markdown("""
<style>
div.stButton > button {
    height: 60px;
    font-size: 18px;
    border-radius: 12px;
    border: 1px solid #d4af37;
    background-color: #1f2937;
    color: #d4af37;
    transition: all 0.3s ease;
}

div.stButton > button:hover {
    background-color: #d4af37;
    color: black;
    transform: scale(1.05);
}
</style>
""", unsafe_allow_html=True)            