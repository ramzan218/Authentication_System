import streamlit as st
import requests
import json
import time

# --- CONFIGURATION ---
BASE_URL = "https://localhost:8000/api"

# Configure Page
st.set_page_config(
    page_title="AI Adventure",
    page_icon="⚔️",
    layout="centered",
    initial_sidebar_state="expanded"
)

# --- CSS CUSTOM STYLING ---
# --- CSS CUSTOM STYLING (HIGH CONTRAST) ---
st.markdown("""
<style>
    /* Main Background - Ancient Aesthetic */
    .stApp {
        background-image: linear-gradient(rgba(0, 0, 0, 0.7), rgba(0, 0, 0, 0.7)), url('https://images.unsplash.com/photo-1519074069444-1ba4fff66d16?q=80&w=2544&auto=format&fit=crop');
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }
    
    /* ALL Text Elements - Force Bright White with Shadow for Contrast */
    h1, h2, h3, h4, h5, h6, p, div, label, span {
        color: #FFFFFF !important;
        text-shadow: 2px 2px 4px #000000;
    }
    
    /* Input Fields - Semi-Transparent White */
    .stTextInput>div>div>input {
        background-color: rgba(255, 255, 255, 0.9) !important;
        color: #000000 !important;
        border: 2px solid #C5A000; /* Gold Border */
        font-weight: bold;
    }
    .stTextInput>div>div>input:focus {
        border-color: #FFD700; 
        box-shadow: 0 0 15px rgba(255, 215, 0, 0.6);
    }
    
    /* Buttons - Premium Gold Gradient */
    .stButton>button {
        background: linear-gradient(45deg, #FFD700, #FFC107) !important;
        color: #3e2723 !important; /* Dark Brown Text */
        font-weight: 900;
        border: 2px solid #FFF;
        padding: 0.6rem 1.2rem;
        transition: all 0.3s;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    .stButton>button:hover {
        transform: scale(1.05);
        box-shadow: 0 0 20px #FFD700;
    }

    /* Success/Error/Warning Messages */
    .stAlert {
        background-color: rgba(255, 255, 255, 0.95);
        color: #000000 !important;
        border-radius: 10px;
    }
</style>

""", unsafe_allow_html=True)

# --- SESSION STATE MANAGEMENT ---
if "token" not in st.session_state:
    st.session_state.token = None
if "current_view" not in st.session_state:
    st.session_state.current_view = "login"
if "story_id" not in st.session_state:
    st.session_state.story_id = None
if "story_data" not in st.session_state:
    st.session_state.story_data = None
if "current_node" not in st.session_state:
    st.session_state.current_node = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# --- API HELPER FUNCTIONS ---
def api_request(method, endpoint, data=None):
    """
    Make requests to backend ignoring SSL cert errors (safe for localhost self-signed)
    This BYPASSES the 'Network Error' issues you faced in React!
    """
    url = f"{BASE_URL}{endpoint}"
    headers = {"Content-Type": "application/json"}
    
    if st.session_state.token:
        headers["Authorization"] = f"Bearer {st.session_state.token}"
    
    try:
        if method == "POST":
            response = requests.post(url, json=data, headers=headers, verify=False)
        else:
            response = requests.get(url, headers=headers, verify=False)
        return response
    except requests.exceptions.ConnectionError:
        st.error("❌ Cannot connect to backend server. Is it running?")
        return None

# --- VIEWS ---

def login_view():
    st.markdown("<h1 style='text-align: center; color: #FFD700 !important;'>⚔️ Into the Unknown</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; font-size: 1.2rem;'>A Choose Your Own Adventure AI Experience</p>", unsafe_allow_html=True)
    
    # Debug Connection status
    try:
        requests.get(BASE_URL, verify=False, timeout=2)
    except Exception as e:
        st.error(f"⚠️ Cannot connect to Backend at {BASE_URL}")
        st.code(str(e))
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        tab1, tab2 = st.tabs(["🔐 Login", "📝 Register"])
        
        # --- LOGIN TAB ---
        with tab1:
            st.markdown("### Log In")

            with st.form("login_form"):
                email = st.text_input("📧 Email", placeholder="user@example.com")
                password = st.text_input("🔑 Password", type="password")
                submit = st.form_submit_button("Enter the Realm")
                
                if submit:
                    if not email or not password:
                        st.warning("Please fill in all fields")
                    else:
                        with st.spinner("Authenticating..."):
                            payload = {"email": email, "password": password}
                            try:
                                res = api_request("POST", "/auth/login", payload)
                                
                                if res.status_code == 200:
                                    data = res.json()
                                    st.session_state.token = data.get("access_token")
                                    st.session_state.current_view = "create_story"
                                    st.success("Login Successful!")
                                    time.sleep(1)
                                    st.rerun()
                                else:
                                    try:
                                        err_msg = res.json().get('detail', res.text)
                                    except:
                                        err_msg = res.text
                                    st.error(f"❌ Login Failed: {err_msg}")
                            except Exception as e:
                                st.error(f"Connection Error: {e}")

        # --- REGISTER TAB ---
        with tab2:
            st.markdown("### Create Account")
            st.info("ℹ️ Password Requirements: 12+ chars, Uppercase, Lowercase, Number, Special Char (@$!%*?&)")
            
            with st.form("register_form"):
                new_email = st.text_input("📧 Email", key="reg_email")
                new_pass = st.text_input("🔑 Password", type="password", help="Must be strong! e.g., 'AdventureKey2025!'", key="reg_pass")
                confirm_pass = st.text_input("🔐 Confirm Password", type="password", key="reg_confirm")
                register = st.form_submit_button("Create Account")
                
                if register:
                    # Frontend Validation
                    if not new_email:
                        st.error("❌ Email is required")
                    elif len(new_pass) < 12:
                        st.error("❌ Password is too short (min 12 chars)")
                    elif new_pass != confirm_pass:
                        st.error("❌ Passwords do not match!")
                    else:
                        with st.spinner("Creating your destiny..."):
                            payload = {"email": new_email, "password": new_pass}
                            try:
                                res = api_request("POST", "/auth/register", payload)
                                
                                if res.status_code == 200 or res.status_code == 201:
                                    st.success("✅ Registration Successful! Please switch to Login tab.")
                                    st.balloons()
                                else:
                                    # PARSE ERROR RESPONSE
                                    try:
                                        err_data = res.json()
                                        detail = err_data.get("detail", str(err_data))
                                        if isinstance(detail, list): # Pydantic error list
                                            error_text = "\n".join([f"- {d['msg']}" for d in detail])
                                            st.error(f"❌ Validation Error:\n{error_text}")
                                        else:
                                            st.error(f"❌ Registration Failed: {detail}")
                                    except:
                                        st.error(f"❌ Server Error ({res.status_code}): {res.text}")
                            except Exception as e:
                                st.error(f"Connection Error: {e}")

def create_story_view():
    st.sidebar.title("Navigation")
    if st.sidebar.button("Logout"):
        st.session_state.token = None
        st.session_state.current_view = "login"
        st.rerun()

    st.title("🧙‍♂️ Fabricate Your Reality")
    st.markdown("Describe the world you want to explore. The AI will generate a unique adventure just for you.")
    
    theme = st.text_area("What is your adventure about?", height=100, 
                        placeholder="E.g., A cyberpunk detective hunting a ghost in Neo-Tokyo... OR A squirrel trying to steal the golden nut from a dragon.")
    
    col1, col2 = st.columns([1, 4])
    with col1:
        start_btn = st.button("Generate Adventure", type="primary")

    if start_btn and theme:
        with st.status("🔮 Casting magic...", expanded=True) as status:
            st.write("✨ Initiating ritual...")
            
            # 1. Create Story Job
            payload = {"theme": theme}
            res = api_request("POST", "/stories/create", payload)
            
            if res and res.status_code == 200:
                job_data = res.json()
                job_id = job_data["job_id"]
                st.write("📜 Writing the ancient scrolls...")
                
                # 2. Poll for completion
                max_retries = 30
                for _ in range(max_retries):
                    status_res = api_request("GET", f"/jobs/{job_id}")
                    if status_res and status_res.status_code == 200:
                        s_data = status_res.json()
                        state = s_data["status"]
                        
                        if state == "completed":
                            st.session_state.story_id = s_data["story_id"]
                            status.update(label="Adventure Ready!", state="complete", expanded=False)
                            st.session_state.current_view = "game"
                            st.rerun()
                            break
                        elif state == "failed":
                            status.update(label="Spell Failed!", state="error")
                            st.error(f"Generation failed: {s_data.get('error')}")
                            break
                    time.sleep(2)
            else:
                st.error("Failed to start generation.")

def game_view():
    # Fetch Story Data
    if not st.session_state.get("story_data"):
        res = api_request("GET", f"/stories/{st.session_state.story_id}/complete")
        if res and res.status_code == 200:
            st.session_state.story_data = res.json()
            # Initialize with root node DIRECTLY from response
            st.session_state.current_node = st.session_state.story_data["root_node"]
    
    story = st.session_state.story_data
    node = st.session_state.current_node
    
    # Sidebar
    st.sidebar.title("🎒 Inventory")
    st.sidebar.info("Coming soon...")
    if st.sidebar.button("Quit Adventure"):
        st.session_state.current_view = "create_story"
        st.session_state.story_id = None
        st.session_state.story_data = None
        st.rerun()

    # Main Content
    st.title(story["title"])
    
    # Display Title Card if available
    if story.get("title_image_url"):
        # Convert relative path to full URL
        image_url = f"https://localhost:8000{story['title_image_url']}"
        try:
            st.image(image_url, use_container_width=True, caption="Story Title Card")
        except:
            pass  # Silently fail if image not loaded
    
    # Display Scene Image if available
    if node.get("image_url"):
        scene_image_url = f"https://localhost:8000{node['image_url']}"
        try:
            st.image(scene_image_url, use_container_width=True, caption="Current Scene")
        except:
            pass
    
    # Text Body
    st.markdown(f"""
    <div class="chat-message bot-message">
        <h3>📍 Location: Current Scene</h3>
        <p>{node['content']}</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("### 👉 What do you do?")
    
    # Choices
    if "options" in node and node["options"]:
        for choice in node["options"]:
            # 'node_id' is the target in options schema
            target_id = choice.get("node_id")
            if st.button(choice["text"], key=f"btn_{target_id}"):
                # Navigate using all_nodes dictionary lookup
                # JSON keys are strings, so cast ID to str
                all_nodes = story.get("all_nodes", {})
                next_node = all_nodes.get(str(target_id))
                
                # Check int key fallback just in case
                if not next_node:
                    next_node = all_nodes.get(target_id)

                if next_node:
                    st.session_state.current_node = next_node
                    st.rerun()
                else:
                    st.error(f"Cannot find next node {target_id}")
    else:
        # Ending or missing options
        if node.get("is_winning_ending"):
            st.success("🎉 VICTORY! You have completed the adventure.")
        elif node.get("is_ending"):
            st.warning("💀 GAME OVER. The adventure ends here.")
        else:
            st.info("The path ends abruptly...")
            
        if st.button("Return to Menu"):
            st.session_state.current_view = "create_story"
            st.rerun()

# --- MAIN ROUTER ---

if st.session_state.current_view == "login":
    login_view()
elif st.session_state.current_view == "create_story":
    create_story_view()
elif st.session_state.current_view == "game":
    try:
        game_view()
    except Exception as e:
        st.error(f"Game Error: {e}")
        if st.button("Reset Game State"):
            st.session_state.clear()
            st.rerun()

# Suppress SSL Warnings in terminal
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
