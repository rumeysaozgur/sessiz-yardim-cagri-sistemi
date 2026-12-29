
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


calls = get_all_calls()


print("\n" + "=" * 50)
print("SILENTCARE AI - ISTATISTIK TESTLERI")
print("=" * 50)


print("\nTEST 1 - Genel istatistikler")

summary = get_summary(calls)

for key, value in summary.items():
    print(f"{key}: {value}")


print("\nTEST 2 - Cagri durum dagilimi")

statuses = get_status_distribution(calls)

for status, count in statuses.items():
    print(f"{status}: {count}")


print("\nTEST 3 - Gunluk cagri istatistikleri")

daily = get_daily_statistics(calls)

for date, count in daily.items():
    print(f"{date}: {count}")


print("\nTEST 4 - Saatlik cagri istatistikleri")

hourly = get_hourly_statistics(calls)

for hour, count in hourly.items():
    print(f"{hour}: {count}")


print("\nTEST 5 - Oda bazli istatistikler")

rooms = get_room_statistics(calls)

for room, count in rooms.items():
    print(f"{room}: {count}")


print("\nTEST 6 - En yogun saatler")

print(get_peak_hours(calls))


print("\nTEST 7 - Video kayit istatistikleri")

videos = get_video_statistics(calls)

for status, count in videos.items():
    print(f"{status}: {count}")


print("\nTEST 8 - Sonuc dogrulama")

assert sum(statuses.values()) == len(calls)
assert sum(daily.values()) == len(calls)
assert sum(hourly.values()) == len(calls)
assert sum(rooms.values()) == len(calls)
assert sum(videos.values()) == len(calls)

assert 0 <= summary["completion_rate"] <= 100
assert 0 <= summary["video_rate"] <= 100


print("\nTEST 9 - Bos veri kontrolu")

empty = get_summary([])

assert empty["total"] == 0
assert empty["completion_rate"] == 0
assert empty["video_rate"] == 0
assert get_peak_hours([]) == []


print("\n" + "=" * 50)
print("TUM ISTATISTIK TESTLERI BASARILI")
print("=" * 50)
