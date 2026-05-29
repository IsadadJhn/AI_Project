import re
import base64
import streamlit as st
from ollama import chat
st.set_page_config(page_title="Ollama Stremaing Chat",layout="centered")

def format_thinking_reasons(thinking_content):
    """Format response to delete <think> tags so the assistant response would be clean """
    return (
        thinking_content.replace("<think>\n\n</think>","")
        .replace("<think>","")
        .replace("</think>","")
        
    )

def display_assistant_message(content):
    pattern = r"<think>(.*?) </think>"
    think_match = re.search(pattern, content,re.DOTALL)
    if think_match:
        think_content = think_match.group(0)
        response_content = content.replace(think_content,"")
        think_content = format_thinking_reasons(think_content)
        with st.expander("Thinking Completed"):
            st.markdown(think_content)
        st.markdown(response_content)
    else:
        st.markdown(content)
def display_message(message): # display message either assitant or role
    role = "user" if message["role"] == "user" else "assistant"
    with st.chat_message(role):
        if role == "assistant":
            display_assistant_message(message["content"])
        else:
            st.markdown(message["content"])

def display_chat_history(): 
    # this function is to display all previous chat and skip the hidden system prompt
    for message in st.session_state["messages"]:
        if message["role"] != "system":
            display_message(message)

def process_thinking(stream):
    thinking_content = ""
    with st.status("Thinking...",expanded=True) as status:
        think_placeholder = st.empty()
        for chunk in stream:
            content = chunk["message"]["content"] or ""
            thinking_content+= content

            if "<think>" in content:
                continue
            if "</think>" in content:
                content = content.replace("</think>","")
                status.update(label="Thinking is completed",state="complete" ,expanded=False)
                break
            think_placeholder.markdown(format_thinking_reasons(thinking_content))

    return thinking_content
def process_response_phase(stream): 
    response_placeholder = st.empty()
    response_content = ""
    for chunk in stream:
        content = chunk["message"]["content"] or ""
        response_content+= content
        response_placeholder.markdown(response_content)
    return response_content

@st.cache_resource
def get_chat_model():
    return lambda messages:chat(
        model="qwen3:4b",
        messages = messages,
        stream=True
    )

def handle_user_imput():
    """Handle new user input and generate assistant response."""
    if user_input := st.chat_input("Type your message here..."):
        st.session_state["messages"].append({"role": "user", "content": user_input})

        with st.chat_message("user"):
            st.markdown(user_input)

        with st.chat_message("assistant"):
            chat_model = get_chat_model()
            stream = chat_model(st.session_state["messages"])

            thinking_content = process_thinking(stream)
            response_content = process_response_phase(stream)

            # Save the complete response
            st.session_state["messages"].append(
                {"role": "assistant", "content": thinking_content + response_content}
            )

def main():
    """Main function to handle the chat interface and streaming responses."""
    st.markdown("""
    # Mini ChatGPT powered by <img src="data:image/png;base64,{}" width="170" style="vertical-align: -20px;">
""".format(base64.b64encode(open("assets/qwen3.png", "rb").read()).decode()), unsafe_allow_html=True)
    st.markdown("<h4 style='text-align: center;'>With thinking UI! 💡</h4>", unsafe_allow_html=True)
    display_chat_history()
    handle_user_imput()
if __name__ == "__main__":
    if "messages" not in st.session_state:
        st.session_state["messages"] = [
            {"role":"system", "content":"You are helpful assistant with humorous personality."}
        ]
    main()