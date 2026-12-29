
from auto_refresh import (
    monitor_system,
    get_system_snapshot
)
import streamlit as st
from pathlib import Path

from database_manager import (
    get_all_calls,
    update_call_status
)


# Video klasorunun konumu
RECORDINGS_PATH = (
    Path(__file__).resolve().parent
    / "recordings"
)


# Sayfa ayarlari
st.set_page_config(
    page_title="SilentCare AI",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)


# Veritabanindan cagrilari al
try:

    calls = get_all_calls()
    st.session_state["system_snapshot"] = (
       get_system_snapshot(calls)
    )

except Exception as error:

    st.error(f"Veritabani baglanti hatasi: {error}")
    st.stop()


# Cagri istatistikleri
total_calls = len(calls)

waiting_calls = sum(
    1 for call in calls
    if call[5] == "Bekliyor"
)

answered_calls = sum(
    1 for call in calls
    if call[5] == "Yanıtlandı"
)

completed_calls = sum(
    1 for call in calls
    if call[5] == "Tamamlandı"
)


# Sol menu
with st.sidebar:

    st.title("🏥 SilentCare AI")

    st.caption("Akıllı Hasta Yardım Çağrı Sistemi")

    st.divider()

    page = st.radio(
        "Menü",
        [
            "Kontrol Paneli",
            "Çağrı Geçmişi",
            "İstatistikler"
        ]
    )

    st.divider()

    st.toggle(
    "🔊 Sesli bildirimler",
    value=True,
    key="sound_enabled"
)
    monitor_system()

    st.info("Demo Modu")

    if st.button(
        "🔄 Verileri Yenile",
        use_container_width=True
    ):
        st.rerun()


# Cagri durumunu degistirme
def change_status(call_id, new_status):

    try:

        updated = update_call_status(
            call_id,
            new_status
        )

        if updated:

            st.session_state["call_message"] = (
                f"{call_id} numaralı çağrı: "
                f"{new_status}"
            )

        else:

            st.session_state["call_warning"] = (
                "Çağrı durumu değiştirilemedi. "
                "Güncel kayıtları kontrol edin."
            )

        st.rerun()

    except Exception as error:

        st.error(
            f"Çağrı güncelleme hatası: {error}"
        )


# Islem bildirimleri
if "call_message" in st.session_state:

    st.success(
        st.session_state.pop("call_message")
    )

if "call_warning" in st.session_state:

    st.warning(
        st.session_state.pop("call_warning")
    )


# Cagri karti olusturma fonksiyonu
def show_call(call, allow_actions=False):

    db_id, call_id, room, date, call_time, status = call

    with st.container(border=True):

        header1, header2 = st.columns([3, 1])

        with header1:

            st.subheader(f"🏥 {room}")
            st.caption(f"Çağrı No: {call_id}")

        with header2:

            if status == "Bekliyor":

                st.error("🔴 Bekliyor")

            elif status == "Yanıtlandı":

                st.warning("🟠 Yanıtlandı")

            elif status == "Tamamlandı":

                st.success("🟢 Tamamlandı")

            else:

                st.info(status)

        st.divider()

        video_col, info_col = st.columns([2, 1])

        with video_col:

            st.markdown("**Çağrı Anı Video Kaydı**")

            video_path = (
                RECORDINGS_PATH / f"{call_id}.mp4"
            )

            if video_path.is_file():

                st.video(str(video_path))

                st.caption(
                    "Çağrı öncesi ve sonrası "
                    "kısa süreli kayıt"
                )

            else:

                st.info(
                    "Bu çağrıya ait video kaydı "
                    "henüz bulunmuyor."
                )

        with info_col:

            st.markdown("**Çağrı Bilgileri**")

            st.write(f"**Çağrı No:** {call_id}")
            st.write(f"**Oda:** {room}")
            st.write(f"**Tarih:** {date}")
            st.write(f"**Saat:** {call_time}")
            st.write(f"**Durum:** {status}")
            st.write("**Çağrı Türü:** El hareketi")

        # Cagri yonetim butonlari
        if allow_actions:

            st.divider()

            st.markdown("### Çağrı Yönetimi")

            button1, button2 = st.columns(2)

            with button1:

                if st.button(
                    "🙋 Çağrıyı Yanıtla",
                    key=f"answer_{call_id}",
                    disabled=(status != "Bekliyor"),
                    type="primary",
                    use_container_width=True
                ):

                    change_status(
                        call_id,
                        "Yanıtlandı"
                    )

            with button2:

                if st.button(
                    "✅ Çağrıyı Tamamla",
                    key=f"complete_{call_id}",
                    disabled=(status != "Yanıtlandı"),
                    use_container_width=True
                ):

                    change_status(
                        call_id,
                        "Tamamlandı"
                    )

            if status == "Bekliyor":

                st.caption(
                    "Hasta yardım bekliyor."
                )

            elif status == "Yanıtlandı":

                st.info(
                    "Çağrı kabul edildi. Yardım işlemi "
                    "bittiğinde çağrıyı tamamlayın."
                )


# Kontrol paneli
if page == "Kontrol Paneli":

    st.title("Hemşire Kontrol Paneli")

    st.caption(
        "Yapay zekâ destekli hasta yardım çağrı sistemi"
    )

    st.divider()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Toplam Çağrı", total_calls)
    col2.metric("Bekleyen Çağrı", waiting_calls)
    col3.metric("Yanıtlanan", answered_calls)
    col4.metric("Tamamlanan", completed_calls)

    st.divider()

    if waiting_calls > 0:

        st.error(
            f"⚠️ {waiting_calls} adet "
            "bekleyen yardım çağrısı var!"
        )

    else:

        st.success(
            "Bekleyen yardım çağrısı bulunmuyor."
        )

    st.subheader("Aktif Yardım Çağrıları")

    active_calls = [
        call for call in calls
        if call[5] != "Tamamlandı"
    ]

    if not active_calls:

        st.info(
            "Aktif yardım çağrısı bulunmuyor."
        )

    else:

        for call in active_calls:

            show_call(
                call,
                allow_actions=True
            )


# Cagri gecmisi
elif page == "Çağrı Geçmişi":

    st.title("Çağrı Geçmişi")

    st.caption(
        "Veritabanındaki tüm yardım çağrıları"
    )

    if not calls:

        st.info(
            "Henüz çağrı kaydı bulunmuyor."
        )

    else:

        history = []

        for call in calls:

            history.append({
                "Çağrı No": call[1],
                "Oda": call[2],
                "Tarih": call[3],
                "Saat": call[4],
                "Durum": call[5]
            })

        st.dataframe(
            history,
            use_container_width=True,
            hide_index=True
        )

        st.subheader(
            "Çağrı Detayları ve Video Kayıtları"
        )

        for call in calls:

            with st.expander(
                f"{call[1]} | {call[2]} | "
                f"{call[3]} {call[4]}"
            ):

                show_call(
                    call,
                    allow_actions=False
                )


# Istatistikler
elif page == "İstatistikler":

    st.title("Sistem İstatistikleri")

    col1, col2 = st.columns(2)

    col1.metric("Toplam Çağrı", total_calls)
    col2.metric("Bekleyen Çağrı", waiting_calls)

    col3, col4 = st.columns(2)

    col3.metric("Yanıtlanan", answered_calls)
    col4.metric("Tamamlanan", completed_calls)

    st.divider()

    st.info(
        "Ayrıntılı grafikler sonraki aşamada eklenecek."
    )


st.divider()

st.caption(
    "SilentCare AI | Bilgisayar Mühendisliği Bitirme Projesi"
)
