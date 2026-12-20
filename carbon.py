# carbon.py：計算的「大腦」——碳排、花費、時間
# 這個檔案只負責算數字，不管畫面。畫面在 app.py。

# 碳排係數：每人每公里排放多少公克 CO2
# （初賽用的約略值，複賽前要換成運研所公開的係數）
EMISSION_FACTORS = {
    "自用小客車": 150,
    "機車": 70,
    "市區公車": 50,
    "捷運": 20,
    "輕軌": 20,
    "YouBike": 0,
    "步行": 0,
}

# ===== 以下是「示意估算」用的數字，之後要換成查到的真實票價與費率 =====
# 大眾運輸：每搭一段大約花多少錢（元）
FARE_PER_RIDE = {
    "市區公車": 12,
    "捷運": 25,
    "輕軌": 30,
    "YouBike": 5,
    "步行": 0,
}
# 自己騎車、開車：每公里油錢（元）與一次停車費（元）
FUEL_PER_KM = {"自用小客車": 3, "機車": 1}
PARKING_FEE = {"自用小客車": 60, "機車": 10}
# 找停車位大概要花幾分鐘
PARKING_SEARCH_MIN = {"自用小客車": 10, "機車": 3}


def segment_emission(mode, km):
    """一段路的碳排（公克）= 距離 × 係數"""
    return EMISSION_FACTORS[mode] * km


def trip_emission(segments):
    """整趟行程的碳排：把每一段加起來
    segments 長這樣：[("捷運", 4), ("YouBike", 2)]"""
    total = 0
    for mode, km in segments:
        total = total + segment_emission(mode, km)
    return total


def total_km(segments):
    return sum(km for mode, km in segments)


def compare_with(segments, baseline_mode):
    """如果整趟都用 baseline_mode（例如開車），會排多少？我少排了多少？
    回傳：(對照組碳排, 少排的公克數, 少排的百分比)"""
    baseline = segment_emission(baseline_mode, total_km(segments))
    saved = baseline - trip_emission(segments)
    percent = saved / baseline * 100 if baseline > 0 else 0
    return baseline, saved, percent


def trip_cost(segments, has_tpass=False):
    """搭大眾運輸這趟大約花多少錢（示意）
    has_tpass：有 TPASS 月票的話，捷運、輕軌、公車已經包含在月票裡，不用另外付"""
    cost = 0
    for mode, km in segments:
        if has_tpass and mode in ("捷運", "輕軌", "市區公車"):
            continue
        cost = cost + FARE_PER_RIDE.get(mode, 0)
    return cost


def own_vehicle_cost(segments, mode):
    """如果自己開車／騎車，這趟大約花多少錢（油錢＋停車費，示意）"""
    return FUEL_PER_KM[mode] * total_km(segments) + PARKING_FEE[mode]


def trip_benefits(segments, usual_mode, has_tpass=False):
    """前台要給民眾看的好處：省多少錢、省多少找車位時間、順便少排多少碳
    usual_mode：他原本習慣的交通方式（自用小客車 或 機車）
    回傳的省錢金額可能是負的（代表搭大眾運輸反而多花錢），畫面要誠實顯示"""
    money_saved = own_vehicle_cost(segments, usual_mode) - trip_cost(segments, has_tpass)
    minutes_saved = PARKING_SEARCH_MIN[usual_mode]
    _, co2_saved, _ = compare_with(segments, usual_mode)
    return money_saved, minutes_saved, co2_saved


def yearly_reduction(population, ratio, trips_per_week, km_per_trip, old_mode, new_mode="捷運"):
    """情境模擬：如果有 ratio 比例的人，把 old_mode 換成 new_mode，一年可以減多少碳？
    回傳：(改變習慣的人數, 每人每年減少幾公斤, 全市每年減少幾公噸)"""
    people = population * ratio
    saved_per_km = EMISSION_FACTORS[old_mode] - EMISSION_FACTORS[new_mode]
    per_person_kg = saved_per_km * km_per_trip * trips_per_week * 52 / 1000   # 一年 52 週，公克換公斤
    total_tonnes = people * per_person_kg / 1000                                # 公斤換公噸
    return people, per_person_kg, total_tonnes
