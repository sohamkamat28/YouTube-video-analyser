"""Streamlit interface for the YouTube Video Analyser."""

import logging
import os

import streamlit as st

from youtube_analyzer import (
    DirectVideoAnalysisError,
    analyse_video_directly,
    build_analysis_prompt,
    build_youtube_agent,
    canonical_youtube_url,
    enforce_report_guardrails,
    extract_youtube_video_id,
    get_video_evidence,
)


logging.basicConfig(level=logging.INFO)
LOGGER = logging.getLogger(__name__)

st.set_page_config(
    page_title="YouTube Video Analyser",
    page_icon="▶️",
    layout="wide",
    initial_sidebar_state="collapsed",
)


def inject_styles() -> None:
    """Add a small design system on top of Streamlit's standard components."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Outfit:wght@400;500;600;700&display=swap');

        :root {
            --ink: #1f1d1a;
            --muted: #6e6962;
            --paper: #f7f3ec;
            --surface: rgba(255, 253, 249, 0.88);
            --line: rgba(55, 49, 42, 0.13);
            --accent: #c94f4f;
            --accent-dark: #a83d3d;
            --soft-red: #f4dfdb;
            --warm: #e9b872;
        }

        html { scroll-behavior: smooth; }

        .stApp {
            color: var(--ink);
            background:
                radial-gradient(circle at 88% 8%, rgba(201, 79, 79, 0.12), transparent 26rem),
                radial-gradient(circle at 5% 42%, rgba(233, 184, 114, 0.13), transparent 24rem),
                var(--paper);
            font-family: 'Outfit', sans-serif;
        }

        .stApp::before {
            content: '';
            position: fixed;
            inset: 0;
            pointer-events: none;
            opacity: 0.025;
            z-index: 0;
            background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 160 160' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.8' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)' opacity='.6'/%3E%3C/svg%3E");
        }

        header[data-testid='stHeader'] { background: transparent; }
        footer[data-testid='stFooter'] { visibility: hidden; }

        .skip-link {
            position: fixed;
            top: .75rem;
            left: .75rem;
            z-index: 10;
            padding: .65rem .9rem;
            border-radius: 8px;
            background: var(--ink);
            color: white !important;
            text-decoration: none;
            transform: translateY(-160%);
            transition: transform .2s ease;
        }

        .skip-link:focus { transform: translateY(0); }

        .block-container {
            max-width: 1120px;
            padding-top: 4.6rem;
            padding-bottom: 3.5rem;
        }

        h1, h2, h3, p, label, button, input, [data-testid='stMarkdownContainer'] {
            font-family: 'Outfit', sans-serif;
        }

        .hero-grid {
            display: grid;
            grid-template-columns: minmax(0, 1.65fr) minmax(15rem, .65fr);
            gap: clamp(2rem, 7vw, 6rem);
            align-items: end;
            padding: 2.8rem 0 3.6rem;
        }

        .hero-kicker, .section-kicker, .mini-label {
            margin: 0 0 1rem;
            color: var(--accent-dark);
            font-family: 'DM Mono', monospace;
            font-size: .75rem;
            font-weight: 500;
            letter-spacing: .12em;
            text-transform: uppercase;
        }

        .hero-title {
            max-width: 780px;
            margin: 0;
            color: var(--ink);
            font-size: clamp(3.25rem, 7vw, 6.4rem);
            font-weight: 600;
            letter-spacing: -.065em;
            line-height: .92;
            text-wrap: balance;
        }

        .hero-title em {
            color: var(--accent);
            font-style: normal;
        }

        .hero-copy {
            max-width: 570px;
            margin: 1.6rem 0 0;
            color: var(--muted);
            font-size: clamp(1.05rem, 1.7vw, 1.25rem);
            line-height: 1.55;
            text-wrap: pretty;
        }

        .hero-note {
            padding: 1.3rem 0 1.1rem 1.4rem;
            border-left: 2px solid var(--accent);
        }

        .hero-note strong {
            display: block;
            margin-bottom: .55rem;
            color: var(--ink);
            font-size: 1rem;
            font-weight: 600;
        }

        .hero-note span {
            display: block;
            color: var(--muted);
            font-size: .94rem;
            line-height: 1.55;
        }

        [data-testid='stForm'] {
            padding: clamp(1.35rem, 3vw, 2.2rem);
            border: 1px solid var(--line);
            border-radius: 22px;
            background: var(--surface);
            box-shadow: 0 24px 70px rgba(74, 58, 43, 0.09), inset 0 1px 0 rgba(255,255,255,.8);
            backdrop-filter: blur(14px);
        }

        [data-testid='stWidgetLabel'] p {
            color: var(--ink);
            font-size: .92rem;
            font-weight: 600;
        }

        [data-testid='stTextInput'] input {
            min-height: 3.25rem;
            border: 1px solid var(--line);
            border-radius: 11px;
            background: #fffdf9;
            color: var(--ink);
            font-size: 1rem;
            transition: border-color .2s ease, box-shadow .2s ease;
        }

        [data-testid='stTextInput'] input:focus {
            border-color: var(--accent);
            box-shadow: 0 0 0 3px rgba(201, 79, 79, .14);
        }

        [data-baseweb='select'] > div {
            min-height: 3.25rem;
            border-color: var(--line);
            border-radius: 11px;
            background: #fffdf9;
        }

        .stFormSubmitButton button,
        .stButton button,
        .stDownloadButton button,
        .stLinkButton a {
            min-height: 3.15rem;
            border-radius: 11px;
            font-weight: 600;
            transition: transform .2s ease, box-shadow .2s ease, background .2s ease;
        }

        .stFormSubmitButton button {
            border: 1px solid var(--accent);
            background: var(--accent);
            color: #fffaf6;
            box-shadow: 0 10px 24px rgba(168, 61, 61, .18);
        }

        .stFormSubmitButton button:hover {
            border-color: var(--accent-dark);
            background: var(--accent-dark);
            color: white;
            transform: translateY(-2px);
            box-shadow: 0 14px 30px rgba(168, 61, 61, .24);
        }

        .stFormSubmitButton button:active,
        .stButton button:active,
        .stDownloadButton button:active,
        .stLinkButton a:active { transform: translateY(1px) scale(.99); }

        button:focus-visible, a:focus-visible, input:focus-visible {
            outline: 3px solid rgba(201, 79, 79, .28) !important;
            outline-offset: 2px;
        }

        .form-helper {
            display: flex;
            flex-wrap: wrap;
            gap: .55rem 1.2rem;
            margin-top: .9rem;
            color: var(--muted);
            font-size: .86rem;
        }

        .form-helper span::before {
            content: '✓';
            margin-right: .4rem;
            color: var(--accent-dark);
            font-weight: 700;
        }

        .section-heading {
            margin: 4.7rem 0 1.7rem;
        }

        .section-heading h2 {
            max-width: 690px;
            margin: 0;
            color: var(--ink);
            font-size: clamp(2rem, 4vw, 3.2rem);
            font-weight: 600;
            letter-spacing: -.045em;
            line-height: 1.02;
            text-wrap: balance;
        }

        .feature-strip {
            display: grid;
            grid-template-columns: .8fr 1.15fr .9fr;
            overflow: hidden;
            border-top: 1px solid var(--line);
            border-bottom: 1px solid var(--line);
        }

        .feature-item {
            min-height: 170px;
            padding: 1.6rem 1.5rem 1.8rem 0;
        }

        .feature-item + .feature-item {
            padding-left: 1.5rem;
            border-left: 1px solid var(--line);
        }

        .feature-number {
            display: block;
            margin-bottom: 2.2rem;
            color: var(--accent-dark);
            font-family: 'DM Mono', monospace;
            font-size: .8rem;
        }

        .feature-item strong {
            display: block;
            margin-bottom: .45rem;
            color: var(--ink);
            font-size: 1.08rem;
            font-weight: 600;
        }

        .feature-item p {
            max-width: 31ch;
            margin: 0;
            color: var(--muted);
            font-size: .92rem;
            line-height: 1.55;
        }

        [data-testid='stAlert'], [data-testid='stStatusWidget'] {
            border-radius: 14px;
        }

        [data-testid='stVideo'] {
            overflow: hidden;
            border-radius: 16px;
            box-shadow: 0 18px 45px rgba(74, 58, 43, .12);
        }

        .result-heading {
            margin: 4.8rem 0 1.5rem;
            padding-top: 1.8rem;
            border-top: 1px solid var(--line);
        }

        .result-heading h2 {
            margin: .2rem 0 .5rem;
            color: var(--ink);
            font-size: clamp(2rem, 4vw, 3.35rem);
            font-weight: 600;
            letter-spacing: -.045em;
            line-height: 1;
        }

        .result-heading p {
            margin: 0;
            color: var(--muted);
        }

        [data-testid='stVerticalBlockBorderWrapper'] {
            border-color: var(--line);
            border-radius: 18px;
            background: rgba(255, 253, 249, .78);
            box-shadow: inset 0 1px 0 rgba(255,255,255,.8);
        }

        .source-note {
            margin: .9rem 0 0;
            color: var(--muted);
            font-size: .84rem;
            line-height: 1.5;
        }

        .privacy-note {
            margin-top: 2.2rem;
            color: var(--muted);
            font-size: .86rem;
            line-height: 1.55;
        }

        .site-footer {
            display: flex;
            justify-content: space-between;
            gap: 1rem;
            margin-top: 5.2rem;
            padding-top: 1.5rem;
            border-top: 1px solid var(--line);
            color: var(--muted);
            font-size: .83rem;
        }

        .site-footer a {
            color: var(--ink);
            text-decoration: none;
            border-bottom: 1px solid rgba(31, 29, 26, .35);
        }

        .site-footer a:hover { color: var(--accent-dark); }

        @media (max-width: 760px) {
            .block-container { padding: 2.5rem 1.05rem 2.5rem; }
            .hero-grid { grid-template-columns: 1fr; gap: 1.8rem; padding: 2rem 0 2.6rem; }
            .hero-title { font-size: clamp(3rem, 15vw, 4.4rem); }
            .hero-note { max-width: 28rem; }
            .feature-strip { grid-template-columns: 1fr; }
            .feature-item { min-height: auto; padding: 1.35rem 0; }
            .feature-item + .feature-item { padding-left: 0; border-left: 0; border-top: 1px solid var(--line); }
            .feature-number { margin-bottom: .8rem; }
            .site-footer { flex-direction: column; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


@st.cache_resource
def get_agent():
    """Create the agent once instead of rebuilding it after every click."""
    return build_youtube_agent()


def friendly_error(error: Exception) -> tuple[str, str]:
    """Turn technical service failures into calm, actionable guidance."""
    message = str(error).lower()
    if "direct video engine" in message and "not configured" in message:
        return (
            "The app's direct-video engine has not been connected yet.",
            "The app owner needs to add GEMINI_API_KEY to Streamlit Secrets. That lets the app analyse public videos even when captions are missing.",
        )
    if "direct video engine" in message:
        return (
            "The direct-video engine could not read this video.",
            "Check that the video is public and try again. If the caption backup is connected, the app will try that too.",
        )
    if "transcript" in message or "caption" in message:
        return (
            "YouTube did not provide readable captions for this video.",
            "Add GEMINI_API_KEY to Streamlit Secrets to use the direct-video engine, which does not need captions.",
        )
    if "private" in message or "unavailable" in message or "not found" in message:
        return (
            "YouTube would not let the app open this video.",
            "Check that the video is public, available in your country, and not age-restricted.",
        )
    if "429" in message or "rate limit" in message or "quota" in message:
        return (
            "The AI service is busy right now.",
            "Wait a minute and try again. Your link is still in the box above.",
        )
    if "timeout" in message or "timed out" in message:
        return (
            "The video took too long to read.",
            "Try again, or test with a shorter video that has captions.",
        )
    if "too long" in message:
        return (
            "This video's transcript is too large for one safe report.",
            "Try a shorter video so the app does not skip important sections.",
        )
    if "api key" in message or "authentication" in message:
        return (
            "The app cannot reach its AI service.",
            "The app owner needs to check GEMINI_API_KEY or GROQ_API_KEY in Streamlit Secrets.",
        )
    return (
        "We could not analyse this video.",
        "Please try once more. If it still fails, use a different public video with captions.",
    )


def initialise_state() -> None:
    """Give Streamlit a few small boxes for remembering the current result."""
    defaults = {
        "analysis": None,
        "analysed_url": None,
        "analysed_video_id": None,
        "analysis_error": None,
        "analysis_error_help": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def render_hero() -> None:
    st.markdown(
        """
        <a class="skip-link" href="#main-content">Skip to main content</a>
        <section class="hero-grid" id="main-content">
            <section>
                <p class="hero-kicker">YouTube, made useful</p>
                <h1 class="hero-title">Watch less.<br><em>Understand more.</em></h1>
                <p class="hero-copy">
                    Paste a public YouTube link and turn it into clear notes, reliable
                    timestamps, and useful takeaways.
                </p>
            </section>
            <aside class="hero-note">
                <strong>No complicated setup</strong>
                <span>One link goes in. A clean, downloadable report comes out.</span>
            </aside>
        </section>
        """,
        unsafe_allow_html=True,
    )


def render_empty_state() -> None:
    st.markdown(
        """
        <section class="section-heading">
            <p class="section-kicker">What comes back</p>
            <h2>A useful map of the video—not just a giant paragraph.</h2>
        </section>
        <section class="feature-strip">
            <article class="feature-item">
                <span class="feature-number">01 / ORIENT</span>
                <strong>A quick overview</strong>
                <p>Understand the topic, audience, and purpose before reading the details.</p>
            </article>
            <article class="feature-item">
                <span class="feature-number">02 / NAVIGATE</span>
                <strong>A timestamped timeline</strong>
                <p>Jump to important sections without scrubbing through the whole video.</p>
            </article>
            <article class="feature-item">
                <span class="feature-number">03 / USE</span>
                <strong>Practical takeaways</strong>
                <p>Keep the ideas, actions, and review points that matter after the video ends.</p>
            </article>
        </section>
        """,
        unsafe_allow_html=True,
    )


def render_result() -> None:
    report = st.session_state.analysis
    video_url = st.session_state.analysed_url
    video_id = st.session_state.analysed_video_id
    if not report or not video_url or not video_id:
        return

    st.markdown(
        """
        <section class="result-heading" id="report">
            <p class="section-kicker">Analysis complete</p>
            <h2>Your video, clearly mapped.</h2>
            <p>Read it here, revisit the source, or save the notes for later.</p>
        </section>
        """,
        unsafe_allow_html=True,
    )

    preview_column, action_column = st.columns([1.35, 0.65], gap="large")
    with preview_column:
        st.video(video_url)
    with action_column:
        st.markdown('<p class="mini-label">Report actions</p>', unsafe_allow_html=True)
        st.download_button(
            "Download notes",
            data=f"Source: {video_url}\n\n{report}",
            file_name=f"youtube-analysis-{video_id}.md",
            mime="text/markdown",
            use_container_width=True,
        )
        st.link_button("Open on YouTube", video_url, use_container_width=True)
        st.markdown(
            '<p class="source-note">Tip: the downloaded file is simple text with formatting, so it opens in most note apps.</p>',
            unsafe_allow_html=True,
        )

    st.markdown("### Analysis report")
    with st.container(border=True):
        st.markdown(report)


inject_styles()
initialise_state()
render_hero()

with st.form("analysis_form", clear_on_submit=False):
    st.markdown('<p class="mini-label">Start here</p>', unsafe_allow_html=True)
    input_column, style_column = st.columns([1.55, 0.65], gap="medium")
    with input_column:
        video_url_input = st.text_input(
            "YouTube video link",
            placeholder="https://www.youtube.com/watch?v=...",
        )
    with style_column:
        report_style = st.selectbox(
            "Report style",
            options=("Quick summary", "Detailed notes", "Study guide"),
            index=1,
        )
    submitted = st.form_submit_button("Analyse video  →", use_container_width=True)
    st.markdown(
        """
        <div class="form-helper">
            <span>Public videos</span>
            <span>Shorts and youtu.be links</span>
            <span>Captions optional with direct-video mode</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

if submitted:
    video_id = extract_youtube_video_id(video_url_input)
    if video_id is None:
        st.session_state.analysis_error = (
            "That does not look like a complete YouTube video link."
        )
        st.session_state.analysis_error_help = "Copy the link from YouTube's Share button. The app supports regular videos, Shorts, and youtu.be links."
    elif not os.getenv("GEMINI_API_KEY") and not os.getenv("GROQ_API_KEY"):
        st.session_state.analysis_error = (
            "The app's AI keys have not been connected yet."
        )
        st.session_state.analysis_error_help = "Add GEMINI_API_KEY to Streamlit Secrets for direct video analysis, then refresh this page. The README shows the exact steps."
    else:
        clean_url = canonical_youtube_url(video_id)
        st.session_state.analysis_error = None
        st.session_state.analysis_error_help = None

        progress_preview, progress_details = st.columns([1, 1], gap="large")
        with progress_preview:
            st.video(clean_url)
        with progress_details:
            try:
                with st.status("Reading the video…", expanded=True) as status:
                    st.write("✓ The YouTube link is valid")
                    if os.getenv("GEMINI_API_KEY"):
                        st.write(
                            "Reading the public video directly — captions are optional"
                        )
                        try:
                            content = analyse_video_directly(clean_url, report_style)
                        except DirectVideoAnalysisError:
                            if not os.getenv("GROQ_API_KEY"):
                                raise
                            st.write(
                                "Direct video reading was unavailable — trying captions"
                            )
                            try:
                                source_evidence = get_video_evidence(clean_url)
                                response = get_agent().run(
                                    build_analysis_prompt(
                                        clean_url, report_style, source_evidence
                                    )
                                )
                                content = getattr(response, "content", "")
                            except Exception as caption_error:
                                raise DirectVideoAnalysisError(
                                    "The direct video engine and caption backup could not read this video"
                                ) from caption_error
                    else:
                        st.write("Reading the available captions and video details")
                        source_evidence = get_video_evidence(clean_url)
                        response = get_agent().run(
                            build_analysis_prompt(
                                clean_url, report_style, source_evidence
                            )
                        )
                        content = getattr(response, "content", "")
                    st.write("Turning the important parts into clean notes")
                    if not isinstance(content, str) or not content.strip():
                        raise RuntimeError("The AI service returned an empty report")
                    status.update(
                        label="Your report is ready", state="complete", expanded=False
                    )

                st.session_state.analysis = enforce_report_guardrails(content)
                st.session_state.analysed_url = clean_url
                st.session_state.analysed_video_id = video_id
                st.rerun()
            except (
                Exception
            ) as error:  # The UI should recover from third-party service failures.
                LOGGER.exception("Video analysis failed")
                title, help_text = friendly_error(error)
                st.session_state.analysis_error = title
                st.session_state.analysis_error_help = help_text

if st.session_state.analysis_error:
    st.error(st.session_state.analysis_error)
    st.caption(st.session_state.analysis_error_help)

if st.session_state.analysis:
    render_result()
else:
    render_empty_state()

st.markdown(
    """
    <p class="privacy-note">
        <strong>Small privacy note:</strong> use public video links only. The app sends the video's
        available text to its AI service to create the report. Do not use private or sensitive videos.
    </p>
    <footer class="site-footer">
        <span>Built by Soham Kamat with Streamlit, Agno, and Groq.</span>
        <span><a href="https://github.com/sohamkamat28/YouTube-video-analyser" target="_blank">View the source on GitHub ↗</a></span>
    </footer>
    """,
    unsafe_allow_html=True,
)
