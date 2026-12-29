
from datetime import datetime
from pathlib import Path
import csv
import io


RECORDINGS_PATH = (
    Path(__file__).resolve().parent / "recordings"
)


def has_video(call_id):

    video_path = RECORDINGS_PATH / f"{call_id}.mp4"

    return video_path.is_file()


def get_call_datetime(call):

    return datetime.strptime(
        f"{call[3]} {call[4]}",
        "%d.%m.%Y %H:%M:%S"
    )


def normalize_text(value):

    return str(value).replace(
        "I", "ı"
    ).replace(
        "İ", "i"
    ).casefold()


def filter_calls(
    calls,
    search="",
    status="Tümü",
    room="Tümü",
    start_date=None,
    end_date=None,
    only_video=False,
    newest_first=True
):

    if (
        start_date is not None
        and end_date is not None
        and start_date > end_date
    ):
        raise ValueError(
            "Baslangic tarihi bitis tarihinden buyuk olamaz."
        )

    filtered_calls = []

    search = normalize_text(search.strip())

    for call in calls:

        db_id, call_id, call_room, date, call_time, call_status = call

        call_date = get_call_datetime(call).date()

        searchable_text = normalize_text(
            f"{call_id} {call_room}"
        )

        # Cagri numarasi ve oda aramasi
        if search and search not in searchable_text:
            continue

        # Durum filtresi
        if status != "Tümü" and call_status != status:
            continue

        # Oda filtresi
        if room != "Tümü" and call_room != room:
            continue

        # Baslangic tarihi
        if start_date and call_date < start_date:
            continue

        # Bitis tarihi
        if end_date and call_date > end_date:
            continue

        # Video filtresi
        if only_video and not has_video(call_id):
            continue

        filtered_calls.append(call)

    # Tarihe ve saate gore siralama
    filtered_calls.sort(
        key=get_call_datetime,
        reverse=newest_first
    )

    return filtered_calls


def get_rooms(calls):

    return sorted({
        call[2] for call in calls
    })


def export_calls_to_csv(calls):

    output = io.StringIO()

    writer = csv.writer(
        output,
        delimiter=";"
    )

    writer.writerow([
        "Çağrı No",
        "Oda",
        "Tarih",
        "Saat",
        "Durum",
        "Video Kaydı"
    ])

    for call in calls:

        writer.writerow([
            call[1],
            call[2],
            call[3],
            call[4],
            call[5],
            "Var" if has_video(call[1]) else "Yok"
        ])

    return output.getvalue().encode("utf-8-sig")
