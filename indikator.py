import urllib.request
import json
from datetime import datetime, timezone, timedelta

BASE = "https://xaus.com/api/v1/chart?symbol=xau&range=5d&interval="
BATAS_DATA_DETIK = 900

def ambil_data(tf):
    req = urllib.request.Request(
        BASE + tf,
        headers={"User-Agent": "Mozilla/5.0"}
    )
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.loads(response.read().decode())

def hitung_ema(harga, periode):
    ema = sum(harga[:periode]) / periode
    faktor = 2 / (periode + 1)
    for nilai in harga[periode:]:
        ema = nilai * faktor + ema * (1 - faktor)
    return ema

def hitung_rsi(harga, periode=14):
    perubahan = [harga[i] - harga[i-1] for i in range(1, len(harga))]
    naik = [max(x, 0) for x in perubahan]
    turun = [max(-x, 0) for x in perubahan]
    avg_up = sum(naik[:periode]) / periode
    avg_down = sum(turun[:periode]) / periode

    for i in range(periode, len(perubahan)):
        avg_up = (avg_up * 13 + naik[i]) / 14
        avg_down = (avg_down * 13 + turun[i]) / 14

    if avg_down == 0:
        return 100.0
    rs = avg_up / avg_down
    return 100 - (100 / (1 + rs))

def hitung_atr(candle, periode=14):
    tr = []
    for i in range(1, len(candle)):
        high = float(candle[i]["h"])
        low = float(candle[i]["l"])
        prev_close = float(candle[i-1]["c"])
        tr.append(max(
            high - low,
            abs(high - prev_close),
            abs(low - prev_close)
        ))

    if len(tr) < periode:
        raise ValueError("Data ATR tidak cukup")

    atr = sum(tr[:periode]) / periode
    for nilai in tr[periode:]:
        atr = (atr * 13 + nilai) / 14
    return atr

def analisis(tf):
    data = ambil_data(tf)
    candle = data["points"]

    if len(candle) < 60:
        raise ValueError("Candle tidak cukup untuk " + tf)

    harga = [float(x["c"]) for x in candle]
    ema20 = hitung_ema(harga, 20)
    ema50 = hitung_ema(harga, 50)
    rsi = hitung_rsi(harga)
    atr = hitung_atr(candle)

    # Support dan resistance dari 20 candle sebelumnya
    candle_sr = candle[-21:-1]
    support = min(float(x["l"]) for x in candle_sr)
    resistance = max(float(x["h"]) for x in candle_sr)

    jarak_support = harga[-1] - support
    jarak_resistance = resistance - harga[-1]

    jarak_ema = abs(ema20 - ema50)
    rasio_tren = jarak_ema / atr if atr > 0 else 0

    if rasio_tren >= 0.5:
        kekuatan_tren = "KUAT"
    elif rasio_tren >= 0.2:
        kekuatan_tren = "SEDANG"
    else:
        kekuatan_tren = "LEMAH"

    if rsi >= 70:
        kondisi_rsi = "OVERBOUGHT"
    elif rsi <= 30:
        kondisi_rsi = "OVERSOLD"
    else:
        kondisi_rsi = "NORMAL"

    if ema20 > ema50:
        tren = "NAIK"
    elif ema20 < ema50:
        tren = "TURUN"
    else:
        tren = "SIDEWAYS"

    terakhir = candle[-1]
    sebelumnya = candle[-2]

    waktu = datetime.fromtimestamp(
        terakhir["t"], timezone.utc
    ).astimezone(timezone(timedelta(hours=7)))

    return {
        "timeframe": tf.upper(),
        "jumlah": len(candle),
        "harga": harga[-1],
        "ema20": ema20,
        "ema50": ema50,
        "support": support,
        "resistance": resistance,
        "jarak_support": jarak_support,
        "jarak_resistance": jarak_resistance,
        "rsi": rsi,
        "atr": atr,
        "tren": tren,
        "kekuatan_tren": kekuatan_tren,
        "kondisi_rsi": kondisi_rsi,
        "volume": terakhir["v"],
        "open": float(terakhir["o"]),
        "close": float(terakhir["c"]),
        "high": float(terakhir["h"]),
        "low": float(terakhir["l"]),
        "close_sebelumnya": float(sebelumnya["c"]),
        "waktu": waktu.strftime("%Y-%m-%d %H:%M WIB"),
        "timestamp": int(terakhir["t"]),
        "data_state": data.get("data_state", {})
    }

def buat_sinyal(m1, m5):
    sekarang = datetime.now(timezone.utc).timestamp()

    umur1 = sekarang - m1["timestamp"]
    umur5 = sekarang - m5["timestamp"]

    if umur1 < 0 or umur5 < 0 or umur1 > BATAS_DATA_DETIK or umur5 > BATAS_DATA_DETIK:
        return {
            "sinyal": "NO TRADE",
            "alasan": "Data candle sudah lama atau pasar sedang tutup.",
            "entry": None, "sl": None,
            "tp1": None, "tp2": None, "tp3": None
        }

    bullish = m1["close"] > m1["open"] and m1["close"] > m1["close_sebelumnya"]
    bearish = m1["close"] < m1["open"] and m1["close"] < m1["close_sebelumnya"]

    arah = None
    alasan = ""

    if m1["tren"] == "NAIK" and m5["tren"] == "NAIK" and 50 < m1["rsi"] < 70 and bullish:
        arah = "BUY"
    elif m1["tren"] == "TURUN" and m5["tren"] == "TURUN" and 30 < m1["rsi"] < 50 and bearish:
        arah = "SELL"
    else:
        alasan = "Tren, RSI, atau konfirmasi candle belum memenuhi syarat."

    if arah is None:
        return {
            "sinyal": "NO TRADE",
            "alasan": alasan,
            "entry": None, "sl": None,
            "tp1": None, "tp2": None, "tp3": None
        }

    entry = m1["close"]
    risiko = 1.5 * m1["atr"]

    if arah == "BUY":
        sl = entry - risiko
        tp1 = entry + risiko
        tp2 = entry + 2 * risiko
        tp3 = entry + 3 * risiko
    else:
        sl = entry + risiko
        tp1 = entry - risiko
        tp2 = entry - 2 * risiko
        tp3 = entry - 3 * risiko

    return {
        "sinyal": arah,
        "alasan": "Tren M1 dan M5 searah, RSI sesuai, candle terkonfirmasi.",
        "entry": round(entry, 2),
        "sl": round(sl, 2),
        "tp1": round(tp1, 2),
        "tp2": round(tp2, 2),
        "tp3": round(tp3, 2)
    }

def main():
    m1 = analisis("1m")
    m5 = analisis("5m")
    sinyal = buat_sinyal(m1, m5)

    print("\n===== AI GOLD DELTA SIGNAL =====")
    for x in [m1, m5]:
        print("\nTIMEFRAME", x["timeframe"])
        print("Harga :", x["harga"])
        print("EMA20 :", round(x["ema20"], 2))
        print("EMA50 :", round(x["ema50"], 2))
        print("RSI   :", round(x["rsi"], 2))
        print("ATR14 :", round(x["atr"], 2))
        print("Tren  :", x["tren"])
        print("Waktu :", x["waktu"])

    print("\nSINYAL:", sinyal["sinyal"])
    print("Alasan:", sinyal["alasan"])
    for k in ["entry", "sl", "tp1", "tp2", "tp3"]:
        print(k.upper(), ":", sinyal[k])

    print("\nSumber XAUS.com, bukan harga eksekusi broker Headway.")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("GAGAL:", e)


def deteksi_breakout(candle, tf):
    sekarang = datetime.now(timezone.utc).timestamp()
    interval = 60 if tf == "1m" else 300

    if len(candle) < 22:
        return {"status": "NO TRADE", "alasan": "Candle tidak cukup"}

    waktu_terakhir = int(candle[-1]["t"])
    umur = sekarang - waktu_terakhir

    if umur < 0 or umur > BATAS_DATA_DETIK:
        return {
            "status": "NO TRADE",
            "alasan": "Data candle sudah lama atau tidak valid"
        }

    idx = None

    for i in range(len(candle) - 1, -1, -1):
        if int(candle[i]["t"]) + interval <= sekarang:
            idx = i
            break

    if idx is None or idx < 20:
        return {
            "status": "NO TRADE",
            "alasan": "Candle selesai belum cukup"
        }

    selesai = candle[idx]
    referensi = candle[idx-20:idx]

    support = min(float(x["l"]) for x in referensi)
    resistance = max(float(x["h"]) for x in referensi)
    close = float(selesai["c"])

    if close > resistance:
        status = "BREAKOUT"
        alasan = "Candle ditutup di atas resistance"

    elif close < support:
        status = "BREAKDOWN"
        alasan = "Candle ditutup di bawah support"

    else:
        status = "TIDAK ADA BREAKOUT"
        alasan = "Belum ada penembusan terkonfirmasi"

    return {
        "status": status,
        "alasan": alasan,
        "support": round(support, 2),
        "resistance": round(resistance, 2),
        "close_terkonfirmasi": round(close, 2)
    }
