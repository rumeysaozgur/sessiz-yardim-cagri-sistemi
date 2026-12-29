
import time

from alarm_manager import AlarmManager


alarm = AlarmManager()

try:

    print("\nALARM SISTEMI TESTI")

    print("\nTEST 1: Yeni yardim cagrisi")

    for i in range(23):

        alarm.update(waiting_calls=1)

        time.sleep(1)

    print("\nTEST 2: Cagri yanitlandi")

    for i in range(12):

        alarm.update(waiting_calls=0)

        time.sleep(1)

    print("\nTEST 3: Sesli bildirim kapatildi")

    alarm.set_enabled(False)

    alarm.update(waiting_calls=1)

    time.sleep(3)

    print("\nTEST 4: Sesli bildirim acildi")

    alarm.set_enabled(True)

    alarm.update(waiting_calls=1)

    time.sleep(3)

    print("\nAlarm testleri tamamlandi.")

finally:

    alarm.stop_alarm()
