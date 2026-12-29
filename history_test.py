
from database_manager import get_all_calls

from call_history import (
    filter_calls,
    get_rooms,
    has_video,
    export_calls_to_csv
)


calls = get_all_calls()

print("\n" + "=" * 50)
print("CAGRI GECMISI TEST SISTEMI")
print("=" * 50)


print("\nTEST 1 - Tum cagrilar")
print(f"Toplam cagri: {len(calls)}")


print("\nTEST 2 - Bekleyen cagrilar")

waiting = filter_calls(
    calls,
    status="Bekliyor"
)

print(f"Bekleyen cagri: {len(waiting)}")

for call in waiting:
    print(call)


print("\nTEST 3 - Yanitlanan cagrilar")

answered = filter_calls(
    calls,
    status="Yanıtlandı"
)

print(f"Yanitlanan cagri: {len(answered)}")


print("\nTEST 4 - Tamamlanan cagrilar")

completed = filter_calls(
    calls,
    status="Tamamlandı"
)

print(f"Tamamlanan cagri: {len(completed)}")


print("\nTEST 5 - Video kaydi bulunan cagrilar")

video_calls = filter_calls(
    calls,
    only_video=True
)

print(f"Videolu cagri: {len(video_calls)}")

for call in video_calls:
    print(call[1], "-", call[2])


print("\nTEST 6 - Oda listesi")

print(get_rooms(calls))


print("\nTEST 7 - Cagri numarasina gore arama")

if calls:

    first_call_id = calls[0][1]

    result = filter_calls(
        calls,
        search=first_call_id
    )

    print(result)


print("\nTEST 8 - CSV olusturma")

csv_data = export_calls_to_csv(calls)

print(csv_data.decode("utf-8-sig"))


print("\n" + "=" * 50)
print("TESTLER TAMAMLANDI")
print("=" * 50)
