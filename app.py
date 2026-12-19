import io
import random
import string
from PIL import Image
import streamlit as st
import UnityPy

# Page Layout (Mobile-friendly design)
st.set_page_config(page_title="Unity Asset Portal", page_icon="📦", layout="centered")

# --- DEFAULT ADMIN CONFIGURATION ---
# Yahan aap apna secret Admin password set karein:
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin@password123"

# --- SESSION STATES (Memory Management) ---
if "role" not in st.session_state:
    st.session_state.role = None  # None, "admin", ya "user"

if "valid_keys" not in st.session_state:
    # Shuruati keys jo aap users ko de sakte hain
    st.session_state.valid_keys = ["KEY-DEMO123", "FREE-ACCESS"]

# Function: Random User Key Generator
def generate_key():
    chars = string.ascii_uppercase + string.digits
    return "KEY-" + "".join(random.choices(chars, k=6))

# Function: Logout
def logout():
    st.session_state.role = None
    st.rerun()

# --- TOP NAVIGATION BAR ---
if st.session_state.role is not None:
    c1, c2 = st.columns([3, 1])
    with c1:
        st.write(f"Logged in as: **{st.session_state.role.upper()}**")
    with c2:
        if st.button("Logout"):
            logout()
    st.markdown("---")

# ==========================================
# SCREEN 1: LOGIN SCREEN (Agar Login Na Ho)
# ==========================================
if st.session_state.role is None:
    st.title("📦 Unity Asset Extractor")
    st.write("Portal access karne ke liye apna role chunein:")

    tab_user, tab_admin = st.tabs(["🔑 User Access Key", "🔐 Admin Login"])

    # --- USER LOGIN TAB ---
    with tab_user:
        st.subheader("User Login")
        user_key_input = st.text_input("Apni Access Key enter karein:", type="password")
        if st.button("Unlock Tool", key="user_btn"):
            if user_key_input.strip() in st.session_state.valid_keys:
                st.session_state.role = "user"
                st.success("Access Key Verified! Tool open ho raha hai...")
                st.rerun()
            else:
                st.error("Ghalat ya expired Access Key! Admin se contact karein.")

    # --- ADMIN LOGIN TAB ---
    with tab_admin:
        st.subheader("Admin Login Panel")
        admin_user = st.text_input("Admin Username")
        admin_pass = st.text_input("Admin Password", type="password")
        if st.button("Admin Login", key="admin_btn"):
            if admin_user == ADMIN_USERNAME and admin_pass == ADMIN_PASSWORD:
                st.session_state.role = "admin"
                st.success("Admin access granted!")
                st.rerun()
            else:
                st.error("Ghalat Admin Username ya Password!")

# ==========================================
# SCREEN 2: ADMIN PANEL (Sirf Admin Dekhega)
# ==========================================
elif st.session_state.role == "admin":
    st.title("🛡️ Admin Dashboard")
    
    with st.expander("🔑 User Keys Management (New Key Banayein)", expanded=True):
        st.write("Mojooda Active Keys:")
        for k in st.session_state.valid_keys:
            st.code(k, language="")

        if st.button("➕ Generate New User Key"):
            new_key = generate_key()
            st.session_state.valid_keys.append(new_key)
            st.success(f"Nayi Key create ho gayi: **{new_key}**")
            st.rerun()

    st.markdown("---")
    st.subheader("📦 Open Unity Asset Tool (Admin View)")

    # File Uploader for Admin
    uploaded_file = st.file_uploader("Upload Unity Bundle / Asset File", type=None, key="admin_file")

    if uploaded_file is not None:
        process_unity_file(uploaded_file)

# ==========================================
# SCREEN 3: USER TOOL (Normal User View)
# ==========================================
elif st.session_state.role == "user":
    st.title("📦 Unity Asset Extractor (User Portal)")
    st.write("Apni Unity bundle ya .assets file upload karke assets extract karein.")

    uploaded_file = st.file_uploader("Upload Unity File", type=None, key="user_file")

    if uploaded_file is not None:
        process_unity_file(uploaded_file)


# ==========================================
# CORE FUNCTION: UNITY FILE PROCESSING
# ==========================================
def process_unity_file(uploaded_file):
    st.info("File process ho rahi hai, intezar karein...")
    try:
        env = UnityPy.load(uploaded_file)
        total_objects = len(env.objects)
        st.success(f"File open ho gayi! Total {total_objects} objects read hue.")

        # Ek ek object ko scan karke display karna
        for obj in env.objects:
            # 1. Texture2D / Sprite (Images)
            if obj.type.name in ["Texture2D", "Sprite"]:
                try:
                    data = obj.read()
                    st.write(f"🖼️ **Image:** `{data.m_Name}` ({obj.type.name})")
                    
                    image = data.image
                    st.image(image, width=220)

                    img_byte_arr = io.BytesIO()
                    image.save(img_byte_arr, format='PNG')
                    st.download_button(
                        label=f"Download {data.m_Name}.png",
                        data=img_byte_arr.getvalue(),
                        file_name=f"{data.m_Name}.png",
                        mime="image/png",
                        key=f"img_{obj.path_id}"
                    )
                    st.markdown("---")
                except Exception:
                    pass

            # 2. TextAsset / Configuration / Scripts
            elif obj.type.name == "TextAsset":
                try:
                    data = obj.read()
                    st.write(f"📄 **Text File:** `{data.m_Name}`")
                    st.text_area("Content", value=str(data.text)[:300], height=100, key=f"txt_box_{obj.path_id}")
                    
                    st.download_button(
                        label=f"Download {data.m_Name}.txt",
                        data=data.text,
                        file_name=f"{data.m_Name}.txt",
                        mime="text/plain",
                        key=f"txt_dl_{obj.path_id}"
                    )
                    st.markdown("---")
                except Exception:
                    pass

    except Exception as e:
        st.error(f"File open karne mein issue aaya: {e}")
