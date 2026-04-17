#!/usr/bin/env python3
"""
Flask web dashboard powered by the Python AQI prediction engine.
"""

from __future__ import annotations

from pathlib import Path

from flask import Flask, jsonify, send_file

from pollution_prediction import build_chennai_station_dataset, build_live_dataset


app = Flask(__name__)
BASE_DIR = Path(__file__).resolve().parent

LATEST_NEWS = {
    "india": [
        {
            "title": "India air quality alert remains active in multiple cities",
            "date": "April 15, 2026",
            "summary": "IQAir reported poor air quality across several major Indian cities, with short-term improvement still depending heavily on wind and rain.",
            "why_it_matters": "This points to stagnant weather and accumulated PM2.5 as major reasons AQI is staying elevated.",
            "source_name": "IQAir",
            "source_url": "https://www.iqair.com/newsroom/india-air-quality-alert",
        },
        {
            "title": "Wheat-season stubble burning is surging, led by Madhya Pradesh",
            "date": "April 16, 2026",
            "summary": "Recent reports show a sharp rise in crop residue burning incidents during the wheat harvest season, with Madhya Pradesh contributing most cases.",
            "why_it_matters": "Seasonal smoke can worsen regional particulate pollution and push AQI higher far beyond the burn locations.",
            "source_name": "Times of India",
            "source_url": "https://timesofindia.indiatimes.com/city/chandigarh/stubble-burning-2-new-cases-in-pb-count-now-6/articleshow/130312335.cms",
        },
        {
            "title": "Delhi-NCR returned to GRAP Stage-I because AQI slipped into poor range",
            "date": "April 16, 2026",
            "summary": "Authorities reimposed Stage-I GRAP measures after AQI deteriorated, with road dust, construction activity, and traffic among the recurring risk factors.",
            "why_it_matters": "It shows that dust and traffic remain immediate AQI stressors even outside the winter pollution season.",
            "source_name": "Times of India",
            "source_url": "https://timesofindia.indiatimes.com/india/aqi-in-poor-category-grap-1-curbs-imposed-in-delhi-ncr/articleshow/130310067.cms",
        },
    ],
    "chennai": [
        {
            "title": "Chennai AQI is currently good, but the city saw a sharp spike earlier in the week",
            "date": "April 15, 2026",
            "summary": "NDTV's Chennai AQI page showed Chennai in the Good range on April 15, 2026, while also showing a seven-day maximum of 345 on April 9.",
            "why_it_matters": "The latest reading is not high right now, but recent spikes show Chennai can still swing sharply when local pollutant build-up happens.",
            "source_name": "NDTV AQI",
            "source_url": "https://www.ndtv.com/aqi/chennai",
        },
        {
            "title": "Heat is building across Chennai and suburbs",
            "date": "April 13, 2026",
            "summary": "Weather reporting pointed to hotter days after April 14 with high humidity and weak relief, especially in suburban belts.",
            "why_it_matters": "This is an inference from the weather report: hotter, drier, stagnant conditions can reduce comfort and worsen dust and pollution concentration.",
            "source_name": "Times of India",
            "source_url": "https://timesofindia.indiatimes.com/city/chennai/mercury-rises-with-poll-heat-hotter-days-in-chennai-suburbs-from-wednesday/articleshow/130197832.cms",
        },
        {
            "title": "Chennai green groups are spotlighting dust and industrial pollution",
            "date": "April 13, 2026",
            "summary": "Environmental groups in Chennai highlighted dust pollution, industrial activity in sensitive areas such as Ennore-Manali, and urban ecological stress.",
            "why_it_matters": "This helps explain why some Chennai zones remain vulnerable to AQI spikes even when the citywide average looks better.",
            "source_name": "Times of India",
            "source_url": "https://timesofindia.indiatimes.com/city/chennai/green-groups-hold-forums-prepare-charters-to-prod-poll-candidates-to-fight-pollution/articleshow/130197680.cms",
        },
        {
            "title": "North Chennai incinerator complaints raise fresh air-quality concerns",
            "date": "March 2026",
            "summary": "A report on the Kodungaiyur waste incinerator said monitoring has been inadequate and residents reported smoke, black dust, and odour problems.",
            "why_it_matters": "Waste-burning and incinerator-linked emissions can directly worsen PM pollution in already stressed North Chennai neighborhoods.",
            "source_name": "Times of India",
            "source_url": "https://timesofindia.indiatimes.com/city/chennai/smoky-north-chennai-incinerator-goes-unchecked-rti-reply-confirms-citizens-concerns/articleshow/128434036.cms",
        },
        {
            "title": "Fog and mist previously trapped pollutants across Chennai",
            "date": "February 2026",
            "summary": "Times of India reported that foggy and misty mornings pushed several Chennai locations into unhealthy ranges, with Kodungaiyur reaching 359.",
            "why_it_matters": "Weather trapping is one of the clearest short-term reasons Chennai AQI can suddenly jump, especially in low-wind early mornings.",
            "source_name": "Times of India",
            "source_url": "https://timesofindia.indiatimes.com/city/chennai/aqi-worsens-as-fog-mist-trap-pollutants/articleshow/128172900.cms",
        },
        {
            "title": "Haze lingered over the city when weak winds failed to disperse PM2.5",
            "date": "December 2025",
            "summary": "A Chennai report said inland stations such as Arumbakkam, Kodungaiyur, and Perungudi crossed into poor AQI as haze stayed after sunrise.",
            "why_it_matters": "Weak winds and PM2.5 accumulation remain a recurring explanation for Chennai pollution episodes, especially away from the coast.",
            "source_name": "Times of India",
            "source_url": "https://timesofindia.indiatimes.com/city/chennai/city-aqi-deteriorates-as-haze-lingers-pollution-rises/articleshow/126095856.cms",
        },
        {
            "title": "Interior Chennai localities saw early-morning breathing stress during pollution episodes",
            "date": "December 2025",
            "summary": "Another Chennai report described AQI crossing 200 in places such as Kodungaiyur, Arumbakkam, and Perungudi during weak-wind, high-humidity mornings.",
            "why_it_matters": "This reinforces the same pattern: humidity, mist, and weak dispersion can trap local emissions near the ground before sunrise.",
            "source_name": "Times of India",
            "source_url": "https://timesofindia.indiatimes.com/city/chennai/city-gasps-for-breath-in-the-morning/articleshow/126127352.cms",
        },
        {
            "title": "Bhogi burning pushed several Chennai zones into unhealthy ranges",
            "date": "January 15, 2026",
            "summary": "During Bhogi, Perungudi reached AQI 273 and Valasaravakkam crossed 200 as PM2.5 and PM10 rose sharply.",
            "why_it_matters": "Festival burning and open combustion can cause sudden, localized AQI surges even if the broader city trend is lower.",
            "source_name": "Times of India",
            "source_url": "https://timesofindia.indiatimes.com/city/chennai/air-quality-on-bhogi-worsens-across-chennai-yet-not-as-bad-as-delhi/articleshow/126532744.cms",
        },
        {
            "title": "Long-term AQI may have improved, but experts say Chennai is still not at safe breathing standards",
            "date": "December 2025",
            "summary": "A report said Chennai's AQI improved over the decade, but experts remained skeptical because the city is still not near genuinely safe air quality levels.",
            "why_it_matters": "This provides structural context: Chennai may be better than before on average, yet local hotspots and episodic spikes are still a real health concern.",
            "source_name": "Times of India",
            "source_url": "https://timesofindia.indiatimes.com/city/chennai/citys-aqi-improved-in-10-yrs-experts-sceptical/articleshow/125702173.cms",
        },
    ],
}


def dataframe_to_records(df):
    records = []
    for row in df.to_dict(orient="records"):
        records.append(
            {
                key: (float(value) if isinstance(value, int | float) and not isinstance(value, bool) else value)
                for key, value in row.items()
            }
        )
    return records


@app.get("/")
def index():
    return send_file(BASE_DIR / "web_dashboard.html")


@app.get("/notifications")
def notifications_page():
    return send_file(BASE_DIR / "notifications.html")


@app.get("/api/india")
def api_india():
    df = build_live_dataset()
    return jsonify(
        {
            "snapshot": df["snapshot_time"].iloc[0],
            "count": int(len(df)),
            "records": dataframe_to_records(df),
        }
    )


@app.get("/api/chennai")
def api_chennai():
    df = build_chennai_station_dataset()
    return jsonify(
        {
            "snapshot": df["snapshot_time"].iloc[0],
            "count": int(len(df)),
            "records": dataframe_to_records(df),
        }
    )


@app.get("/api/news")
def api_news():
    return jsonify(LATEST_NEWS)


if __name__ == "__main__":
    app.run(debug=True)
