
from datetime import datetime
import uuid
from database_manager import save_call


def create_help_call(room="Demo Odası"):

    call_id = str(uuid.uuid4())[:8].upper()
    now = datetime.now()

    call_info = {
        "call_id": call_id,
        "room": room,
        "date": now.strftime("%d.%m.%Y"),
        "time": now.strftime("%H:%M:%S"),
        "status": "Bekliyor"
    }

    # Yardim cagrisini veritabanina kaydet
    save_call(call_info)

    print("\n" + "=" * 40)
    print("       YENİ YARDIM ÇAĞRISI")
    print("=" * 40)
    print(f"Çağrı No  : {call_info['call_id']}")
    print(f"Oda       : {call_info['room']}")
    print(f"Tarih     : {call_info['date']}")
    print(f"Saat      : {call_info['time']}")
    print(f"Durum     : {call_info['status']}")
    print("=" * 40 + "\n")

    return call_info
