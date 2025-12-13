import streamlit as st
import requests
import uuid
import json
import os

API_URL = os.getenv("API_URL", "http://localhost:8000/chat")


#API_URL = "http://localhost:8000/chat"
st.set_page_config(page_title="Chanakya Dashboard", page_icon="🐘", layout="wide")
if "messages" not in st.session_state:
    st.session_state.messages = []
if "session_id" not in st.session_state:
    st.session_state.session_id = f"web_user_{str(uuid.uuid4())[:8]}"
if "profile" not in st.session_state:
    st.session_state.profile = None

with st.sidebar:
    st.title("🐘 Chanakya Agent")
    st.caption(f"Session: {st.session_state.session_id}")
    with st.expander("📋 Interviewer Guide", expanded=True):
        st.markdown("""
        **1. Start:**
        Type: `Start interview for app_001`
        *(Available IDs: app_001, app_002)*
        
        **2. Process:**
        * **Diagnostic:** Discuss essay.
        * **Teach-Back:** Ask for explanation (Rate 1-10).
        * **Challenge:** Agent picks topic (Rate 1-10).
        * **Decision:** Type `Approve` or `Reject`.
        
        **3. Reset:**
        Click 'New Interview' below.
        """)
    
    st.divider()
    st.subheader("📂 Candidate File")
    
    if st.session_state.profile:
        data = st.session_state.profile
        st.markdown(f"**Name:** {data.get('name', 'Unknown')}")
        st.markdown(f"**Degree:** {data.get('degree', 'N/A')}")
        st.markdown(f"**GPA:** {data.get('gpa', 'N/A')}")
        
        with st.expander("View Simplicity Essay"):
            st.info(data.get("simplicity_essay", "No essay loaded."))
            
        with st.expander("Raw Data"):
            st.json(data)
    else:
        st.info("⚠️ No candidate loaded.\nType 'Start interview for...' to begin.")

    st.divider()
    if st.button("New Interview", type="primary"):
        st.session_state.messages = []
        st.session_state.profile = None
        st.session_state.session_id = f"web_user_{str(uuid.uuid4())[:8]}"
        st.rerun()

st.title("Technical Interview Console")

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if "decision" in message:
            decision = message["decision"]
            if "Approve" in decision:
                st.success("✅ **AGENT RECOMMENDATION: HIRE**")
            else:
                st.error("❌ **AGENT RECOMMENDATION: REJECT**")

if prompt := st.chat_input("Type your command or answer here..."):
    with st.chat_message("user"):
        st.markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    payload = {"session_id": st.session_state.session_id, "message": prompt}
    
    try:
        with st.spinner("Analyzing..."):
            response = requests.post(API_URL, json=payload)
            
            if response.status_code == 200:
                data = response.json()
                ai_text = data.get("response", "")
                
                if data.get("applicant_data"):
                    st.session_state.profile = data["applicant_data"]
                
                with st.chat_message("assistant"):
                    st.markdown(ai_text)
                    
                    final_dec = data.get("final_decision")
                    if final_dec:
                        if "Approve" in final_dec:
                            st.success(f"✅ **AGENT SUGGESTION: {final_dec.upper()}**")
                            st.balloons()
                        else:
                            st.error(f"❌ **AGENT SUGGESTION: {final_dec.upper()}**")
                
                msg_data = {"role": "assistant", "content": ai_text}
                if data.get("final_decision"):
                    msg_data["decision"] = data.get("final_decision")
                
                st.session_state.messages.append(msg_data)
                
                if data.get("applicant_data"):
                    st.rerun()
            else:
                st.error(f"Error {response.status_code}")
                
    except Exception as e:
        st.error(f"Connection Error: {e}")