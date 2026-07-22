import streamlit as st
from youtube_analyzer import build_youtube_agent


st.set_page_config(
    page_title="YouTube Video Analyzer",
    layout="centered"
)

st.title("AI YouTube Video Analyzer")

@st.cache_resource
def get_agent():
    return build_youtube_agent()

agent = get_agent()

video_url = st.text_input("Enter YouTube video Link")
button = st.button("Analyse Video") #true/false

if video_url and button:
    with st.spinner("Analyzing video..."):
        response = agent.run(
            f"Analyse this video: {video_url}"
        )
    st.markdown("Analysis report of video: ")
    st.markdown(response.content)