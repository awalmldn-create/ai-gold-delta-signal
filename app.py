import os
from flask import Flask, jsonify, render_template_string
import urllib.request
import json
from indikator import analisis, buat_sinyal

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AI GOLD DELTA SIGNAL</title>
<style>
body {
    background: #101827;
    color: white;
    font-family: Arial, sans-serif;
    padding: 15px;
}
.card {
    background: #1d293b;
    padding: 18px;
    border-radius: 14px;
    margin: 15px 0;
}
h1 {
    color: #f5c542;
    text-align: center;
}
h2 {
    color: #f5c542;
    margin-top: 0;
}
.value {
    font-size: 26px;
    font-weight: bold;
}
#signal.buy {
    color: #00e676;
}
#signal.sell {
    color: #ff5252;
}
#signal.no-trade {
    color: #ffca28;
}
.muted {
    color: #aab7c8;
    font-size: 13px;
}
.grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
}
.item {
    background: #26364c;
    padding: 10px;
    border-radius: 9px;
}
.item strong {
    display: block;
    margin-top: 6px;
    font-size: 18px;
}
button {
    background: #f5c542;
    padding: 14px;
    width: 100%;
    border: 0;
    border-radius: 8px;
    font-weight: bold;
    font-size: 15px;
}
</style>
</head>
<body>

<h1>AI GOLD DELTA SIGNAL</h1>
<p class="muted" style="text-align:center">
XAUUSD MARKET ANALYSIS
</p>

<div class="card">
<p>GOLD SPOT PRICE</p>
<div class="value" id="price">Memuat...</div>
<p class="muted" id="updated">Menunggu data...</p>
<p id="status">MENGHUBUNGKAN...</p>
</div>

<div class="card">
<h2>TIMEFRAME M1</h2>
<div class="grid">
<div class="item">Harga<strong id="m1-price">-</strong></div>
<div class="item">Tren<strong id="m1-trend">-</strong></div>
<div class="item">EMA 20<strong id="m1-ema20">-</strong></div>
<div class="item">EMA 50<strong id="m1-ema50">-</strong></div>
<div class="item">RSI 14<strong id="m1-rsi">-</strong></div>
<div class="item">Kekuatan Tren<strong id="m1-strength">-</strong></div>
<div class="item">Kondisi RSI<strong id="m1-rsi-state">-</strong></div>
<div class="item">Volume Candle<strong id="m1-volume">-</strong></div>
</div>
<p class="muted" id="m1-time">Waktu candle: -</p>
</div>

<div class="card">
<h2>TIMEFRAME M5</h2>
<div class="grid">
<div class="item">Harga<strong id="m5-price">-</strong></div>
<div class="item">Tren<strong id="m5-trend">-</strong></div>
<div class="item">EMA 20<strong id="m5-ema20">-</strong></div>
<div class="item">EMA 50<strong id="m5-ema50">-</strong></div>
<div class="item">RSI 14<strong id="m5-rsi">-</strong></div>
<div class="item">Kekuatan Tren<strong id="m5-strength">-</strong></div>
<div class="item">Kondisi RSI<strong id="m5-rsi-state">-</strong></div>
<div class="item">Volume Candle<strong id="m5-volume">-</strong></div>
</div>
<p class="muted" id="m5-time">Waktu candle: -</p>
</div>

<div class="card">
<h2>VOLUME DELTA</h2>
<div class="value">BELUM TERSEDIA</div>
<p class="muted">
Volume candle bukan data transaksi buyer dan seller sebenarnya.
</p>
</div>

<div class="card">
<h2>KONFIRMASI ARAH M1 DAN M5</h2>
<div class="value" id="confirmation">MENUNGGU DATA</div>
<p class="muted">Perbandingan arah tren timeframe M1 dan M5.</p>
</div>

<div class="card">
<h2>FILTER KONDISI PASAR</h2>
<div class="item">STATUS DATA<strong id="filter-data">MENUNGGU</strong></div>
<div class="item">STATUS PASAR<strong id="filter-market">MENUNGGU</strong></div>
<div class="item">KEPUTUSAN<strong id="filter-decision">MENUNGGU</strong></div>
</div>

<div class="card">
<h2>FILTER KEKUATAN TREN</h2>
<h3>TIMEFRAME M1</h3>
<div class="item">Kekuatan Tren<strong id="m1-filter-strength">-</strong></div>
<div class="item">Kondisi RSI<strong id="m1-filter-rsi">-</strong></div>
<div class="item">Nilai RSI<strong id="m1-filter-rsi-value">-</strong></div>

<h3>TIMEFRAME M5</h3>
<div class="item">Kekuatan Tren<strong id="m5-filter-strength">-</strong></div>
<div class="item">Kondisi RSI<strong id="m5-filter-rsi">-</strong></div>
<div class="item">Nilai RSI<strong id="m5-filter-rsi-value">-</strong></div>
</div>

<div class="card">
<h2>SUPPORT & RESISTANCE OTOMATIS</h2>
<h3>TIMEFRAME M1</h3>
<div class="item">Support<strong id="m1-support">-</strong></div>
<div class="item">Resistance<strong id="m1-resistance">-</strong></div>
<div class="item">Jarak ke Support<strong id="m1-distance-support">-</strong></div>
<div class="item">Jarak ke Resistance<strong id="m1-distance-resistance">-</strong></div>

<h3>TIMEFRAME M5</h3>
<div class="item">Support<strong id="m5-support">-</strong></div>
<div class="item">Resistance<strong id="m5-resistance">-</strong></div>
<div class="item">Jarak ke Support<strong id="m5-distance-support">-</strong></div>
<div class="item">Jarak ke Resistance<strong id="m5-distance-resistance">-</strong></div>
<p class="muted">Level dihitung dari 20 candle sebelumnya.</p>
</div>

<div class="card">
<h2>TRADING SIGNAL</h2>
<div class="value" id="signal">NO TRADE</div>
<p id="signal-note">Menunggu analisis.</p>
<p>Entry: <strong id="signal-entry">-</strong></p>
<p>Stop Loss: <strong id="signal-sl">-</strong></p>
<p>Take Profit 1: <strong id="signal-tp1">-</strong></p>
<p>Take Profit 2: <strong id="signal-tp2">-</strong></p>
<p>Take Profit 3: <strong id="signal-tp3">-</strong></p>
</div>

<p class="muted" id="indicator-status">
Menunggu data indikator...
</p>

<p class="muted">
Data bersifat indikatif, bukan harga eksekusi broker.
</p>

<button onclick="loadAll()">PERBARUI DATA</button>

<script>
function angka(x) {
    return Number(x).toFixed(2);
}

async function loadMarket() {
    const status = document.getElementById("status");
    status.textContent = "MENGAMBIL HARGA...";
    try {
        const response = await fetch("/api/market");
        if (!response.ok) throw new Error("API error");
        const d = await response.json();

        document.getElementById("price").textContent =
            "$" + Number(d.price).toLocaleString("en-US", {
                minimumFractionDigits: 2,
                maximumFractionDigits: 2
            });

        document.getElementById("updated").textContent =
            "Pembaruan: " + d.updated_at;

        status.textContent = d.status === "fresh"
            ? "DATA TERSEDIA"
            : "PERIKSA STATUS DATA";
    } catch (e) {
        status.textContent = "KONEKSI HARGA GAGAL";
    }
}

function tampilkan(tf, d) {
    document.getElementById(tf + "-price").textContent = angka(d.harga);
    document.getElementById(tf + "-trend").textContent = d.tren;
    document.getElementById(tf + "-ema20").textContent = angka(d.ema20);
    document.getElementById(tf + "-ema50").textContent = angka(d.ema50);
    document.getElementById(tf + "-rsi").textContent = angka(d.rsi);
    document.getElementById(tf + "-strength").textContent =
        d.kekuatan_tren || "-";
    document.getElementById(tf + "-rsi-state").textContent =
        d.kondisi_rsi || "-";
    document.getElementById(tf + "-volume").textContent = d.volume;
    document.getElementById(tf + "-time").textContent =
        "Waktu candle: " + d.waktu;
}

async function loadIndicators() {
    const status = document.getElementById("indicator-status");
    status.textContent = "MENGAMBIL INDIKATOR M1 DAN M5...";

    try {
        const response = await fetch("/api/indicators");
        if (!response.ok) throw new Error("API indikator gagal");
        const data = await response.json();

        tampilkan("m1", data.m1);
        tampilkan("m5", data.m5);

        document.getElementById("confirmation").textContent =
            data.konfirmasi || "MENUNGGU DATA";

        document.getElementById("filter-data").textContent =
            data.status_data || "MENUNGGU";

        document.getElementById("filter-market").textContent =
            data.status_pasar || "MENUNGGU";

        document.getElementById("filter-decision").textContent =
            data.keputusan || "MENUNGGU";

        const m1 = data.m1 || {};
        const m5 = data.m5 || {};
        const formatRSI = v => v == null ? "-" : Number(v).toFixed(2);

        document.getElementById("m1-filter-strength").textContent =
            m1.kekuatan_tren || "-";
        document.getElementById("m1-filter-rsi").textContent =
            m1.kondisi_rsi || "-";
        document.getElementById("m1-filter-rsi-value").textContent =
            formatRSI(m1.rsi);

        document.getElementById("m5-filter-strength").textContent =
            m5.kekuatan_tren || "-";
        document.getElementById("m5-filter-rsi").textContent =
            m5.kondisi_rsi || "-";
        document.getElementById("m5-filter-rsi-value").textContent =
            formatRSI(m5.rsi);

        const formatHargaSR = v =>
            v == null ? "-" : Number(v).toFixed(2);

        for (const [tf, d] of [["m1", m1], ["m5", m5]]) {
            document.getElementById(tf + "-support").textContent =
                formatHargaSR(d.support);
            document.getElementById(tf + "-resistance").textContent =
                formatHargaSR(d.resistance);
            document.getElementById(tf + "-distance-support").textContent =
                formatHargaSR(d.jarak_support);
            const jr = d.jarak_resistance;
            document.getElementById(tf + "-distance-resistance").textContent =
                jr == null ? "-" :
                Number(jr) < 0
                ? formatHargaSR(Math.abs(jr)) + " di atas resistance"
                : formatHargaSR(jr) + " di bawah resistance";
        }

        const s = data.sinyal || {};
        const formatHarga = v => v == null ? "-" : Number(v).toFixed(2);

        const signalElement = document.getElementById("signal");
        const signalName = (s.sinyal || "NO TRADE").toUpperCase();

        signalElement.textContent = signalName;
        signalElement.classList.remove("buy", "sell", "no-trade");

        if (signalName === "BUY") {
            signalElement.classList.add("buy");
        } else if (signalName === "SELL") {
            signalElement.classList.add("sell");
        } else {
            signalElement.classList.add("no-trade");
        }
        document.getElementById("signal-note").textContent =
            s.alasan || "Belum ada konfirmasi.";

        document.getElementById("signal-entry").textContent = formatHarga(s.entry);
        document.getElementById("signal-sl").textContent = formatHarga(s.sl);
        document.getElementById("signal-tp1").textContent = formatHarga(s.tp1);
        document.getElementById("signal-tp2").textContent = formatHarga(s.tp2);
        document.getElementById("signal-tp3").textContent = formatHarga(s.tp3);

        status.textContent = "INDIKATOR BERHASIL DIPERBARUI";
    } catch (e) {
        status.textContent = "GAGAL MEMUAT INDIKATOR: " + e.message;
    }
}

async function loadAll() {
    await Promise.all([loadMarket(), loadIndicators()]);
}

loadAll();
setInterval(loadAll, 60000);
</script>

</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML)

@app.route("/api/market")
def market():
    try:
        request = urllib.request.Request(
            "https://xaus.com/api/v1/spot?compact=1",
            headers={"User-Agent": "Mozilla/5.0"}
        )
        with urllib.request.urlopen(request, timeout=20) as response:
            data = json.loads(response.read().decode())

        return jsonify({
            "price": data["spot_usd_oz"],
            "updated_at": data["updated_at"],
            "status": data["data_state"]["status"]
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 502

@app.route("/api/indicators")
def indicators():
    try:
        m1 = analisis("1m")
        m5 = analisis("5m")
        sinyal = buat_sinyal(m1, m5)

        if "Data candle sudah lama" in sinyal["alasan"]:
            konfirmasi = "DATA TIDAK VALID"
        elif m1["tren"] == "NAIK" and m5["tren"] == "NAIK":
            konfirmasi = "SEARAH NAIK"
        elif m1["tren"] == "TURUN" and m5["tren"] == "TURUN":
            konfirmasi = "SEARAH TURUN"
        else:
            konfirmasi = "BERLAWANAN"

        data_valid = "Data candle sudah lama" not in sinyal["alasan"]

        status_data = "VALID" if data_valid else "TIDAK VALID"
        status_pasar = (
            "DATA TERDETEKSI" if data_valid
            else "DATA TIDAK TERDETEKSI"
        )

        keputusan = "BOLEH ANALISIS" if data_valid else "NO TRADE"

        return jsonify({
            "m1": m1,
            "m5": m5,
            "sinyal": sinyal,
            "konfirmasi": konfirmasi,
            "status_data": status_data,
            "status_pasar": status_pasar,
            "keputusan": keputusan
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 502

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
