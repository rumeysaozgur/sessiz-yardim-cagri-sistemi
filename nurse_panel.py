
from call_history import (
    filter_calls,
    get_rooms,
    has_video,
    export_calls_to_csv
)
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

# GELISMIS CAGRI GECMISI VE FILTRELEME
elif page == "Çağrı Geçmişi":

    st.title("Çağrı Geçmişi")

    st.caption(
        "Geçmiş yardım çağrılarını inceleyin, "
        "filtreleyin ve raporlayın."
    )

    # Filtreleri sifirlama fonksiyonu
    def reset_history_filters():

        st.session_state["history_search"] = ""
        st.session_state["history_status"] = "Tümü"
        st.session_state["history_room"] = "Tümü"
        st.session_state["history_start"] = None
        st.session_state["history_end"] = None
        st.session_state["history_video"] = False
        st.session_state["history_sort"] = "En yeni"

    # Oda listesi
    room_options = ["Tümü"] + get_rooms(calls)

    st.divider()

    # FILTRELEME ALANI
    with st.container(border=True):

        st.subheader("🔎 Gelişmiş Filtreleme")

        search = st.text_input(
            "Çağrı numarası veya oda ara",
            placeholder="Aramak istediğiniz bilgiyi yazın...",
            key="history_search"
        )

        filter_col1, filter_col2 = st.columns(2)

        with filter_col1:

            selected_status = st.selectbox(
                "Çağrı Durumu",
                [
                    "Tümü",
                    "Bekliyor",
                    "Yanıtlandı",
                    "Tamamlandı"
                ],
                key="history_status"
            )

        with filter_col2:

            selected_room = st.selectbox(
                "Oda Seçimi",
                room_options,
                key="history_room"
            )

        date_col1, date_col2 = st.columns(2)

        with date_col1:

            start_date = st.date_input(
                "Başlangıç Tarihi",
                value=None,
                format="DD.MM.YYYY",
                key="history_start"
            )

        with date_col2:

            end_date = st.date_input(
                "Bitiş Tarihi",
                value=None,
                format="DD.MM.YYYY",
                key="history_end"
            )

        sort_col, video_col = st.columns(2)

        with sort_col:

            sort_option = st.selectbox(
                "Sıralama",
                ["En yeni", "En eski"],
                key="history_sort"
            )

        with video_col:

            only_video = st.checkbox(
                "Yalnızca video kaydı bulunan çağrılar",
                key="history_video"
            )

        st.button(
            "🔄 Filtreleri Temizle",
            on_click=reset_history_filters,
            use_container_width=True
        )

    # FILTRELEME ISLEMI
    filter_error = False

    try:

        filtered_calls = filter_calls(
            calls=calls,
            search=search,
            status=selected_status,
            room=selected_room,
            start_date=start_date,
            end_date=end_date,
            only_video=only_video,
            newest_first=(sort_option == "En yeni")
        )

    except ValueError as error:

        st.warning(str(error))

        filtered_calls = []
        filter_error = True

    # FILTRELENEN KAYIT ISTATISTIKLERI
    st.divider()

    video_count = sum(
        1 for call in filtered_calls
        if has_video(call[1])
    )

    metric1, metric2, metric3 = st.columns(3)

    metric1.metric(
        "Toplam Kayıt",
        len(calls)
    )

    metric2.metric(
        "Filtrelenen Kayıt",
        len(filtered_calls)
    )

    metric3.metric(
        "Videolu Kayıt",
        video_count
    )

    st.divider()

    # CAGRI TABLOSU
    st.subheader("Çağrı Kayıtları")

    if filter_error:

        st.info("Lütfen tarih aralığını düzeltin.")

    elif not filtered_calls:

        st.info(
            "Seçilen filtrelere uygun çağrı bulunamadı."
        )

    else:

        st.caption(
            f"{len(filtered_calls)} adet çağrı listeleniyor."
        )

        history = []

        for call in filtered_calls:

            history.append({
                "Çağrı No": call[1],
                "Oda": call[2],
                "Tarih": call[3],
                "Saat": call[4],
                "Durum": call[5],
                "Video Kaydı": (
                    "Mevcut"
                    if has_video(call[1])
                    else "Yok"
                )
            })

        st.dataframe(
            history,
            use_container_width=True,
            hide_index=True
        )

        # CSV DISA AKTARMA
        csv_data = export_calls_to_csv(
            filtered_calls
        )

        st.download_button(
            label="📥 Çağrı Kayıtlarını CSV İndir",
            data=csv_data,
            file_name="SilentCare_AI_Cagri_Gecmisi.csv",
            mime="text/csv",
            use_container_width=True
        )

        st.divider()

        # CAGRI DETAYLARI VE VIDEOLAR
        st.subheader(
            "Çağrı Detayları ve Video Kayıtları"
        )

        for call in filtered_calls:

            if call[5] == "Bekliyor":
                status_icon = "🔴"

            elif call[5] == "Yanıtlandı":
                status_icon = "🟠"

            elif call[5] == "Tamamlandı":
                status_icon = "🟢"

            else:
                status_icon = "⚪"

            video_icon = (
                "🎥"
                if has_video(call[1])
                else ""
            )

            with st.expander(
                f"{status_icon} {call[1]} | "
                f"{call[2]} | "
                f"{call[3]} {call[4]} "
                f"{video_icon}"
            ):

                show_call(call)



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
