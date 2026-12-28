
import streamlit as st
from pathlib import Path

from database_manager import get_all_calls


RECORDINGS_PATH = (
    Path(__file__).resolve().parent / "recordings"
)

REFRESH_INTERVAL = 3


def get_system_snapshot(calls=None):

    if calls is None:
        calls = get_all_calls()

    call_snapshot = tuple(
        tuple(call) for call in calls
    )

    video_snapshot = tuple(
        (
            call[1],
            (RECORDINGS_PATH / f"{call[1]}.mp4").is_file()
        )
        for call in calls
    )

    return call_snapshot, video_snapshot


@st.fragment(run_every=REFRESH_INTERVAL)
def monitor_system():

    try:

        current_snapshot = get_system_snapshot()

    except Exception:

        st.error("● Bağlantı hatası")
        return

    previous_snapshot = st.session_state.get(
        "system_snapshot"
    )

    if previous_snapshot is None:

        st.session_state["system_snapshot"] = (
            current_snapshot
        )

    elif current_snapshot != previous_snapshot:

        st.session_state["system_snapshot"] = (
            current_snapshot
        )

        st.rerun()

    st.markdown(
        """
        <div style="
            display: flex;
            align-items: center;
            gap: 8px;
            font-size: 14px;
            color: #22c55e;
            padding: 8px 0;
        ">
            <span style="
                width: 8px;
                height: 8px;
                background-color: #22c55e;
                border-radius: 50%;
                display: inline-block;
            "></span>
            Sistem Aktif
        </div>
        """,
        unsafe_allow_html=True
    )
