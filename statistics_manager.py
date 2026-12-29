
from collections import Counter
from datetime import datetime

from call_history import has_video


# Cagri tarih ve saatini datetime formatina donustur
def get_datetime(call):

    return datetime.strptime(
        f"{call[3]} {call[4]}",
        "%d.%m.%Y %H:%M:%S"
    )


# Genel sistem istatistikleri
def get_summary(calls):

    total = len(calls)

    waiting = sum(
        1 for call in calls
        if call[5] == "Bekliyor"
    )

    answered = sum(
        1 for call in calls
        if call[5] == "Yanıtlandı"
    )

    completed = sum(
        1 for call in calls
        if call[5] == "Tamamlandı"
    )

    video_count = sum(
        1 for call in calls
        if has_video(call[1])
    )

    completion_rate = (
        completed / total * 100
        if total > 0 else 0
    )

    video_rate = (
        video_count / total * 100
        if total > 0 else 0
    )

    return {
        "total": total,
        "waiting": waiting,
        "answered": answered,
        "completed": completed,
        "video_count": video_count,
        "completion_rate": round(completion_rate, 2),
        "video_rate": round(video_rate, 2)
    }


# Cagri durumlarinin dagilimi
def get_status_distribution(calls):

    distribution = {
        "Bekliyor": 0,
        "Yanıtlandı": 0,
        "Tamamlandı": 0
    }

    for call in calls:

        status = call[5]

        distribution[status] = (
            distribution.get(status, 0) + 1
        )

    return distribution


# Gunluk cagri sayilari
def get_daily_statistics(calls):

    daily = Counter()

    for call in calls:

        call_date = get_datetime(call).date()

        daily[call_date] += 1

    return {
        date.strftime("%d.%m.%Y"): count
        for date, count in sorted(daily.items())
    }


# Saatlik cagri sayilari
def get_hourly_statistics(calls):

    hourly = {
        hour: 0
        for hour in range(24)
    }

    for call in calls:

        hour = get_datetime(call).hour

        hourly[hour] += 1

    return {
        f"{hour:02d}:00": count
        for hour, count in hourly.items()
    }


# Oda bazli cagri sayilari
def get_room_statistics(calls):

    rooms = Counter(
        call[2] for call in calls
    )

    return dict(rooms.most_common())


# En yogun saat dilimleri
def get_peak_hours(calls):

    if not calls:
        return []

    hourly = get_hourly_statistics(calls)

    max_count = max(hourly.values())

    return [
        hour
        for hour, count in hourly.items()
        if count == max_count
    ]


# Video kayitlarinin dagilimi
def get_video_statistics(calls):

    with_video = sum(
        1 for call in calls
        if has_video(call[1])
    )

    return {
        "Video Mevcut": with_video,
        "Video Yok": len(calls) - with_video
    }
