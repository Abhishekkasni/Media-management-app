import streamlit as st
import requests
import base64
import urllib.parse

st.set_page_config(page_title="Simple Social", layout="wide")

# 1. PERSISTENCE LOGIC: Read token from URL if present
query_params = st.query_params
if "token" in query_params and st.session_state.get("token") is None:
    st.session_state.token = query_params["token"]

# Initialize session state
if 'token' not in st.session_state:
    st.session_state.token = None
if 'user' not in st.session_state:
    st.session_state.user = None

# 2. RESTORE USER: If we have a token but no user object, fetch it
if st.session_state.token and st.session_state.user is None:
    try:
        user_response = requests.get(
            "http://localhost:8000/users/me", 
            headers={"Authorization": f"Bearer {st.session_state.token}"}
        )
        if user_response.status_code == 200:
            st.session_state.user = user_response.json()
        else:
            # Token expired or invalid
            st.session_state.token = None
            st.query_params.clear()
    except:
        pass

def get_headers():
    if st.session_state.token:
        return {"Authorization": f"Bearer {st.session_state.token}"}
    return {}

def login_page():
    st.title("🚀 Welcome to Simple Social")
    email = st.text_input("Email:")
    password = st.text_input("Password:", type="password")

    if email and password:
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Login", type="primary", use_container_width=True):
                login_data = {"username": email, "password": password}
                response = requests.post("http://localhost:8000/auth/jwt/login", data=login_data)

                if response.status_code == 200:
                    token_data = response.json()
                    token = token_data["access_token"]
                    
                    # 3. PERSISTENCE: Save token to URL
                    st.query_params.token = token
                    st.session_state.token = token

                    user_response = requests.get("http://localhost:8000/users/me", headers=get_headers())
                    if user_response.status_code == 200:
                        st.session_state.user = user_response.json()
                        st.rerun()
                else:
                    st.error("Invalid email or password!")
        # ... (Sign up logic remains same as your original)
        with col2:
            if st.button("Sign Up", type="secondary", use_container_width=True):
                signup_data = {"email": email, "password": password}
                response = requests.post("http://localhost:8000/auth/register", json=signup_data)
                if response.status_code == 201:
                    st.success("Account created! Click Login now.")
                else:
                    st.error("Registration failed")

# ... (upload_page, feed_page, and transformation functions stay EXACTLY as your original)

def upload_page():
    st.title("📸 Share Something")
    uploaded_file = st.file_uploader("Choose media", type=['png', 'jpg', 'jpeg', 'mp4'])
    caption = st.text_area("Caption:")
    if uploaded_file and st.button("Share", type="primary"):
        files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
        response = requests.post("http://localhost:8000/upload", files=files, data={"caption": caption}, headers=get_headers())
        if response.status_code == 200:
            st.success("Posted!")
            st.rerun()

def feed_page():
    st.title("🏠 Feed")
    response = requests.get("http://localhost:8000/feed", headers=get_headers())
    if response.status_code == 200:
        posts = response.json()["posts"]
        for post in posts:
            st.markdown(f"**{post['email']}**")
            st.image(post['url'], width=300)

# Main app logic
if st.session_state.user is None:
    login_page()
else:
    st.sidebar.title(f"👋 Hi {st.session_state.user['email']}!")
    if st.sidebar.button("Logout"):
        # 4. PERSISTENCE: Clear URL on logout
        st.query_params.clear()
        st.session_state.user = None
        st.session_state.token = None
        st.rerun()

    st.sidebar.markdown("---")
    page = st.sidebar.radio("Navigate:", ["🏠 Feed", "📸 Upload"])
    if page == "🏠 Feed":
        feed_page()
    else:
        upload_page()