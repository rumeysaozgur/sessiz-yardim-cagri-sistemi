
import streamlit as st
import pandas as pd
import plotly.express as px

from datetime import datetime, timedelta

from database_manager import get_all_calls

from statistics_manager import (
    get_summary,
    get_status_distribution,
    get_daily_statistics,
    get_hourly_statistics,
    get_room_statistics,
    get_peak_hours,
    get_video_statistics
)


STATUS_COLORS = {
    "Bekliyor": "#EF4444",
    "Yanıtlandı": "#F59E0B",
    "Tamamlandı": "#22C55E"
}


# Grafiklerin ortak tasarimi
def style_chart(fig):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Arial",
            size=13
        ),
        margin=dict(
            l=20,
            r=20,
            t=30,
            b=20
        ),
        height=330,
        legend_title_text=""
    )

    return fig


# Tarih araligina gore filtreleme
def filter_period(calls, period):

    if period == "Tüm zamanlar":
        return calls

    days = 7 if period == "Son 7 gün" else 30

    start_date = (
        datetime.now().date()
        - timedelta(days=days - 1)
    )

    today = datetime.now().date()

    return [
        call for call in calls
        if start_date <= datetime.strptime(
            call[3], "%d.%m.%Y"
        ).date() <= today
    ]


# Ana istatistik ekrani
def show_statistics():

    st.title("Sistem İstatistikleri")

    st.caption(
        "Yardım çağrılarının analizi ve "
        "performans göstergeleri"
    )

    st.divider()

    try:
        all_calls = get_all_calls()

    except Exception as error:
        st.error(f"Veritabanı hatası: {error}")
        return

    period = st.selectbox(
        "Analiz Dönemi",
        [
            "Tüm zamanlar",
            "Son 7 gün",
            "Son 30 gün"
        ],
        key="statistics_period"
    )

    calls = filter_period(
        all_calls,
        period
    )

    summary = get_summary(calls)

    # Genel istatistik kartlari
    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Toplam Çağrı",
        summary["total"]
    )

    col2.metric(
        "Bekleyen Çağrı",
        summary["waiting"]
    )

    col3.metric(
        "Yanıtlanan",
        summary["answered"]
    )

    col4.metric(
        "Tamamlanan",
        summary["completed"]
    )

    st.divider()

    if not calls:

        st.info(
            "Seçilen döneme ait çağrı kaydı bulunmuyor."
        )

        return

    # Durum dagilimi ve gunluk analiz
    left, right = st.columns(2)

    with left:

        with st.container(border=True):

            st.subheader(
                "Çağrı Durum Dağılımı"
            )

            statuses = get_status_distribution(calls)

            status_df = pd.DataFrame({
                "Durum": list(statuses.keys()),
                "Çağrı Sayısı": list(statuses.values())
            })

            fig = px.pie(
                status_df,
                names="Durum",
                values="Çağrı Sayısı",
                color="Durum",
                color_discrete_map=STATUS_COLORS,
                hole=0.65
            )

            fig.update_traces(
                textposition="inside",
                textinfo="percent"
            )

            fig.add_annotation(
                text=str(summary["total"]),
                x=0.5,
                y=0.5,
                font_size=28,
                showarrow=False
            )

            st.plotly_chart(
                style_chart(fig),
                use_container_width=True,
                key="status_chart"
            )

    with right:

        with st.container(border=True):

            st.subheader(
                "Günlük Çağrı Yoğunluğu"
            )

            daily = get_daily_statistics(calls)

            daily_df = pd.DataFrame({
                "Tarih": list(daily.keys()),
                "Çağrı Sayısı": list(daily.values())
            })

            daily_df["Tarih"] = pd.to_datetime(
                daily_df["Tarih"],
                format="%d.%m.%Y"
            )

            daily_df = daily_df.sort_values(
                "Tarih"
            )

            fig = px.bar(
                daily_df,
                x="Tarih",
                y="Çağrı Sayısı",
                text="Çağrı Sayısı",
                color_discrete_sequence=[
                    "#818CF8"
                ]
            )

            fig.update_xaxes(
                tickformat="%d.%m.%Y"
            )

            fig.update_yaxes(
                rangemode="tozero",
                dtick=1
            )

            st.plotly_chart(
                style_chart(fig),
                use_container_width=True,
                key="daily_chart"
            )

    # Saatlik cagri analizi
    with st.container(border=True):

        st.subheader(
            "Saatlik Çağrı Yoğunluğu"
        )

        hourly = get_hourly_statistics(calls)

        hourly_df = pd.DataFrame({
            "Saat": list(hourly.keys()),
            "Çağrı Sayısı": list(hourly.values())
        })

        fig = px.area(
            hourly_df,
            x="Saat",
            y="Çağrı Sayısı",
            markers=True,
            color_discrete_sequence=[
                "#22D3EE"
            ]
        )

        fig.update_yaxes(
            rangemode="tozero",
            dtick=1
        )

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True,
            key="hourly_chart"
        )

    # Oda analizi ve video istatistikleri
    left, right = st.columns(2)

    with left:

        with st.container(border=True):

            st.subheader(
                "Oda Bazlı Çağrı Analizi"
            )

            rooms = get_room_statistics(calls)

            room_df = pd.DataFrame({
                "Oda": list(rooms.keys()),
                "Çağrı Sayısı": list(rooms.values())
            })

            fig = px.bar(
                room_df,
                x="Çağrı Sayısı",
                y="Oda",
                orientation="h",
                text="Çağrı Sayısı",
                color_discrete_sequence=[
                    "#A78BFA"
                ]
            )

            fig.update_xaxes(
                rangemode="tozero",
                dtick=1
            )

            st.plotly_chart(
                style_chart(fig),
                use_container_width=True,
                key="room_chart"
            )

    with right:

        with st.container(border=True):

            st.subheader(
                "Video Kayıt Dağılımı"
            )

            videos = get_video_statistics(calls)

            video_df = pd.DataFrame({
                "Durum": list(videos.keys()),
                "Sayı": list(videos.values())
            })

            fig = px.pie(
                video_df,
                names="Durum",
                values="Sayı",
                hole=0.60,
                color="Durum",
                color_discrete_map={
                    "Video Mevcut": "#38BDF8",
                    "Video Yok": "#64748B"
                }
            )

            fig.update_traces(
                textinfo="percent+value"
            )

            st.plotly_chart(
                style_chart(fig),
                use_container_width=True,
                key="video_chart"
            )

    st.divider()

    # Performans gostergeleri
    st.subheader(
        "Performans Göstergeleri"
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        with st.container(border=True):

            st.metric(
                "Çağrı Tamamlama Oranı",
                f"%{summary['completion_rate']:.1f}"
            )

            st.progress(
                summary["completion_rate"] / 100
            )

    with col2:

        with st.container(border=True):

            st.metric(
                "Video Kayıt Oranı",
                f"%{summary['video_rate']:.1f}"
            )

            st.progress(
                summary["video_rate"] / 100
            )

    with col3:

        with st.container(border=True):

            peak_hours = get_peak_hours(calls)

            st.metric(
                "En Yoğun Saat",
                peak_hours[0] if peak_hours else "-"
            )

            if len(peak_hours) > 1:

                st.caption(
                    "Eşit yoğunluktaki saatler: "
                    + ", ".join(peak_hours)
                )

            else:

                st.caption(
                    "En fazla çağrı alınan saat dilimi"
                )

    st.divider()

    # Otomatik veri yorumlama
    st.subheader(
        "İstatistiksel Değerlendirme"
    )

    st.info(
        f"Seçilen dönemde toplam "
        f"{summary['total']} yardım çağrısı "
        f"oluşturulmuştur. Bu çağrıların "
        f"%{summary['completion_rate']:.1f} "
        f"oranındaki bölümü tamamlanmıştır. "
        f"{summary['video_count']} çağrıya ait "
        f"video dosyası bulunmaktadır."
    )

    if summary["waiting"] > 0:

        st.warning(
            f"Yanıtlanmayı bekleyen "
            f"{summary['waiting']} yardım çağrısı "
            f"bulunmaktadır."
        )
