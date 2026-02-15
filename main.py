import streamlit as st
import requests
import extra_streamlit_components as stx
from datetime import datetime, timedelta

# --- CONFIGURATION ---
# This matches the port in your main.py uvicorn.run call
BASE_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="TWT Media Uploader", layout="wide")

# --- COOKIE MANAGER SETUP ---
@st.cache_resource
def get_manager():
    return stx.CookieManager()

cookie_manager = get_manager()

def main():
    st.title("📸 TWT Media Uploader")

    # 1. Try to get the token from the browser's cookies
    saved_token = cookie_manager.get(name="access_token")
    
    # Sync cookie to session state
    if "token" not in st.session_state:
        st.session_state.token = saved_token

    # --- AUTHENTICATION CHECK ---
    if not st.session_state.token:
        st.subheader("Login")
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        
        if st.button("Login"):
            # FastAPI-Users /auth/jwt/login expects form data (username/password)
            login_data = {"username": email, "password": password}
            try:
                res = requests.post(f"{BASE_URL}/auth/jwt/login", data=login_data)
                if res.status_code == 200:
                    token = res.json().get("access_token")
                    
                    # Persist the token in the browser for page refreshes
                    cookie_manager.set(
                        "access_token", 
                        token, 
                        expires_at=datetime.now() + timedelta(days=1)
                    )
                    st.session_state.token = token
                    st.success("Welcome!")
                    st.rerun()
                else:
                    st.error("Login failed. Check your email/password.")
            except requests.exceptions.ConnectionError:
                st.error("Backend server (main.py) is not running!")

    else:
        # --- AUTHORIZED VIEW ---
        st.sidebar.success("Logged In")
        if st.sidebar.button("Logout"):
            cookie_manager.delete("access_token")
            st.session_state.token = None
            st.rerun()

        # Simple example of a protected request
        headers = {"Authorization": f"Bearer {st.session_state.token}"}
        if st.button("Fetch My Feed"):
            res = requests.get(f"{BASE_URL}/feed", headers=headers)
            if res.status_code == 200:
                st.json(res.json())
            else:
                st.error("Session expired. Please log in again.")
                cookie_manager.delete("access_token")
                st.session_state.token = None
                st.rerun()

if __name__ == "__main__":
    main()