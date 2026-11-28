import os
import json
import math
import datetime
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from zoneinfo import ZoneInfo

OUT = Path(__file__).resolve().parents[1] / "rates.json"

rates = {}

if OUT.exists():
    rates = json.loads(OUT.read_text()).get("rates", {})


def get(url, headers=None):
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0",
            **(headers or {})
        }
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def put(unit, value, date, source):
    value = float(value)

    if math.isfinite(value) and value > 0:
        rates[unit] = {
            "value": round(value, 4),
            "date": date,
            "source": source
        }


# Doviz kurlari

try:
    root = ET.fromstring(
        get("https://www.tcmb.gov.tr/kurlar/today.xml")
    )

    date = datetime.datetime.strptime(
        root.attrib["Tarih"], "%d.%m.%Y"
    ).date().isoformat()

    for c in root.findall("Currency"):
        unit = c.get("CurrencyCode")

        if unit in ("USD", "EUR", "GBP", "CHF"):
            amount = float(c.findtext("ForexSelling"))
            quantity = float(c.findtext("Unit"))

            put(
                unit,
                amount / quantity,
                date,
                "TCMB döviz satış"
            )

    print("TCMB FX updated")

except Exception as e:
    print("TCMB FX error:", type(e).__name__)


# Altin fiyatlari

key = os.environ.get("EVDS_API_KEY", "").strip()

if key:
    try:
        today = datetime.datetime.now(
            ZoneInfo("Europe/Istanbul")
        ).date()

        start = today - datetime.timedelta(days=45)

        series = "TP.ALTINPIYASA.KAP02"

        url = (
            "https://evds3.tcmb.gov.tr/igmevdsms-dis/"
            "series=" + series
            + "&startDate=" + start.strftime("%d-%m-%Y")
            + "&endDate=" + today.strftime("%d-%m-%Y")
            + "&type=json"
        )

        data = json.loads(get(url, {"key": key}))

        rows = data.get("items", [])

        print("EVDS rows received:", len(rows))

        if rows:
            print("EVDS columns:", list(rows[0].keys()))

        observations = []

        for row in rows:
            try:
                raw_date = str(row.get("Tarih", "")).strip()
                raw_date = raw_date.replace("/", "-").replace(".", "-")
                date = None

                for pattern in ("%d-%m-%Y", "%Y-%m-%d"):
                    try:
                        date = datetime.datetime.strptime(
                            raw_date, pattern
                        ).date()
                        break
                    except ValueError:
                        pass

                if date is None or date > today:
                    continue

                raw_value = row.get(
                    "TP_ALTINPIYASA_KAP02",
                    row.get(series)
                )

                if raw_value is None:
                    continue

                raw_value = str(raw_value).strip()

                if "," in raw_value:
                    raw_value = raw_value.replace(".", "").replace(",", ".")

                value = float(raw_value)

                if math.isfinite(value) and value > 0:
                    observations.append((date, value))

            except (ValueError, TypeError):
                continue

        if not observations:
            raise ValueError("No valid gold observations found")

        date, kg_price = max(
            observations,
            key=lambda item: item[0]
        )

        date = date.isoformat()

        gram = kg_price / 1000

        put(
            "GOLD", gram, date,
            "TCMB EVDS / BIST kapanış"
        )

        purity = 22 / 24

        gold_types = {
            "ATA": 7.216,
            "BILEZIK": 1,
            "CEDIT": 1.754,
            "HALF": 3.508,
            "FULL": 7.016
        }

        for unit, weight in gold_types.items():
            put(
                unit,
                gram * weight * purity,
                date,
                "BIST / yaklaşık saf altın değeri"
            )

        print("Gold rates saved successfully")
        print("Gold data date:", date)
        print("Gram gold price:", gram)

    except Exception as e:
        print("EVDS gold error:", type(e).__name__)

else:
    print("EVDS_API_KEY is missing")


OUT.write_text(
    json.dumps(
        {"rates": rates},
        ensure_ascii=False,
        indent=2
    ),
    encoding="utf-8"
)

print("Saved currencies:", list(rates.keys()))


