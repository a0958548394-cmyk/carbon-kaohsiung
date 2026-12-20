# costs.py：省錢省時間的完整計算
# 比較「全家搭大眾運輸」和「全家開車／騎機車」去同一個地方，
# 把所有花費（油錢、停車、耗損、票價）和所有時間（開車、塞車、找車位、走路、等車）都算進來。
#
# 每個數字後面都有註解寫來源；寫「估計」的是還沒查到正式資料、之後要校正的。

import math

# ---------------- 價格 ----------------
GAS_MAX = 34.7           # 以最高價計：98 無鉛汽油 元/公升（中油 2026/12 公告）
CAR_KM_PER_L = 8         # 以最耗油計：市區走走停停 公里/公升（估計）
MOTO_KM_PER_L = 30       # 以最耗油計：機車市區 公里/公升（估計）
CAR_WEAR_PER_KM = 3      # 以最高計：汽車輪胎、機油、保養耗損 元/公里（估計）
MOTO_WEAR_PER_KM = 1     # 以最高計：機車耗損 元/公里（估計）

# 停車費：每半小時多少錢、當日最高多少錢
# 全部以查到的最高費率計算
PARKING_LEVELS = {
    "熱門景點路邊（駁二周邊最高價）": {"half_hour": 40, "daily_max": 640},   # 駁二周邊路邊：每 30 分 40 元、單日最高 640 元（團隊查得）
    "熱門商圈民營（最高價）": {"half_hour": 50, "daily_max": 2400},         # 高雄民營停車場：每半小時 50 元、假日當日最高 2400 元（新聞報導）
}
MOTO_PARKING_DAY = 30    # 機車路邊停車：以單日最高 30 元計（高雄路邊收費標準）

# 大眾運輸票價（每人每段，元）
FARE = {"捷運": 25, "輕軌": 30, "市區公車": 12, "YouBike": 0, "步行": 0}
#   捷運：高捷依距離收費，取市區常見距離的估計值
#   YouBike：搭捷運、輕軌後一小時內借車，前 30 分鐘免費（高雄轉乘優惠）
CHILD_RATE = 0.5         # 兒童卡半價
ELDER_RATE = 0.0         # 敬老卡免費
TIME_VALUE_PER_HOUR = 205  # 時間價值：2027 年最低時薪 205 元（只算大人）

# ---------------- 速度與時間 ----------------
SPEED_KMH = {"捷運": 33, "輕軌": 20, "市區公車": 18, "YouBike": 12, "步行": 4.5}   # 估計（含停站）
WAIT_MIN = {"捷運": 4, "輕軌": 6, "市區公車": 8}                                    # 平均等車分鐘（班距一半，估計）
HOME_TO_STATION_MIN = 5       # 從家走到捷運站（單程，估計）

# 情境：開車每 10 公里要幾分鐘、找車位幾分鐘、散場出停車場排隊幾分鐘
SCENARIOS = {
    # 車速一律用 TomTom 高雄市中心每 10 公里 26 分鐘（最塞的數字）；找車位、排隊時間取最長估計
    "平日尖峰": {"car_min_per_10km": 26, "search_car": 15, "search_moto": 5, "exit_queue": 5},
    "假日熱門景點": {"car_min_per_10km": 26, "search_car": 20, "search_moto": 8, "exit_queue": 10},
    "演唱會／大型活動散場": {"car_min_per_10km": 26, "search_car": 30, "search_moto": 10, "exit_queue": 60},
}
MOTO_TIME_FACTOR = 0.75       # 機車在市區比汽車快一點（估計）
PARK_WALK_MIN = 5             # 停好車走到目的地（單程，估計）


def transit_side(segments, adults, children, elders, has_tpass):
    """全家搭大眾運輸：花多少錢、多少分鐘"""
    money_items, time_items = [], []
    rides = [(m, km) for m, km in segments if m in ("捷運", "輕軌", "市區公車")]
    adult_fare = 0 if has_tpass else sum(FARE[m] for m, km in rides)
    child_fare = sum(FARE[m] for m, km in rides) * CHILD_RATE
    fare_total = adult_fare * adults + child_fare * children + 0 * elders
    money_items.append(("車票（大人" + ("用 TPASS 月票" if has_tpass else "") + "、兒童半價、長者免費）", fare_total))
    money_items.append(("YouBike（轉乘後前 30 分鐘免費）", 0))

    ride_min = sum(km / SPEED_KMH[m] * 60 for m, km in segments if m != "步行")
    walk_min = sum(km / SPEED_KMH[m] * 60 for m, km in segments if m == "步行")
    wait_min = sum(WAIT_MIN[m] for m, km in rides)
    time_items += [("搭車、騎 YouBike", ride_min), ("景點之間走路", walk_min),
                   ("等車", wait_min), ("從家走到車站（來回）", HOME_TO_STATION_MIN * 2)]
    return money_items, time_items


def drive_side(segments, mode, people, scenario, parking_level, stay_hours, full_day=False):
    """全家開車或騎機車：花多少錢、多少分鐘"""
    s = SCENARIOS[scenario]
    drive_km = sum(km for m, km in segments if m != "步行")
    walk_min = sum(km / SPEED_KMH["步行"] * 60 for m, km in segments if m == "步行")
    money_items, time_items = [], []

    if mode == "自用小客車":
        vehicles = math.ceil(people / 5)
        fuel = drive_km / CAR_KM_PER_L * GAS_MAX
        lv = PARKING_LEVELS[parking_level]
        if full_day:
            parking_one = lv["daily_max"]
        else:
            parking_one = min(math.ceil(stay_hours * 2) * lv["half_hour"], lv["daily_max"])
        search_fuel = s["search_car"] / 60 * 15 / CAR_KM_PER_L * GAS_MAX     # 找車位時以時速 15 公里繞圈
        money_items += [
            (f"油錢（{drive_km:g} 公里 ÷ {CAR_KM_PER_L} km/L × 98 無鉛 {GAS_MAX} 元）× {vehicles} 台", fuel * vehicles),
            (("停車費（停整天，以當日最高計）" if full_day else f"停車費（停 {stay_hours:g} 小時，每 30 分 {lv['half_hour']} 元，當日上限 {lv['daily_max']} 元）") + f"× {vehicles} 台", parking_one * vehicles),
            (f"找車位多繞的油錢 × {vehicles} 台", search_fuel * vehicles),
            (f"車輛耗損（輪胎、機油、保養 {CAR_WEAR_PER_KM} 元/公里）× {vehicles} 台", drive_km * CAR_WEAR_PER_KM * vehicles),
        ]
        drive_min = drive_km / 10 * s["car_min_per_10km"]
        time_items += [(f"開車（{scenario}每 10 公里約 {s['car_min_per_10km']} 分鐘）", drive_min),
                       ("找停車位", s["search_car"]), ("停車場走到景點（來回）", PARK_WALK_MIN * 2),
                       ("散場排隊出停車場", s["exit_queue"]), ("景點之間走路", walk_min)]
    else:  # 機車：一台載 2 人
        vehicles = math.ceil(people / 2)
        fuel = drive_km / MOTO_KM_PER_L * GAS_MAX
        parking_one = MOTO_PARKING_DAY
        money_items += [
            (f"油錢（{drive_km:g} 公里 ÷ {MOTO_KM_PER_L} km/L × 98 無鉛 {GAS_MAX} 元）× {vehicles} 台", fuel * vehicles),
            (f"機車停車費（以單日最高 {MOTO_PARKING_DAY} 元計）× {vehicles} 台", parking_one * vehicles),
            (f"車輛耗損（{MOTO_WEAR_PER_KM} 元/公里）× {vehicles} 台", drive_km * MOTO_WEAR_PER_KM * vehicles),
        ]
        drive_min = drive_km / 10 * s["car_min_per_10km"] * MOTO_TIME_FACTOR
        time_items += [("騎機車（比汽車快一些）", drive_min), ("找機車停車格", s["search_moto"]),
                       ("停車處走到景點（來回）", 2 * 2), ("景點之間走路", walk_min)]
    return money_items, time_items, vehicles


def compare(segments, usual_mode, adults, children, elders, has_tpass, scenario, parking_level, stay_hours, full_day=False):
    """回傳完整比較結果（給畫面用）"""
    people = adults + children + elders
    t_money, t_time = transit_side(segments, adults, children, elders, has_tpass)
    d_money, d_time, vehicles = drive_side(segments, usual_mode, people, scenario, parking_level, stay_hours, full_day)
    t_cost = sum(v for k, v in t_money)
    d_cost = sum(v for k, v in d_money)
    t_min = sum(v for k, v in t_time)
    d_min = sum(v for k, v in d_time)
    money_saved = d_cost - t_cost
    minutes_saved = d_min - t_min
    time_value = max(minutes_saved, 0) / 60 * TIME_VALUE_PER_HOUR * adults
    return {
        "transit_money": t_money, "transit_time": t_time, "drive_money": d_money, "drive_time": d_time,
        "transit_cost": t_cost, "drive_cost": d_cost, "transit_min": t_min, "drive_min": d_min,
        "money_saved": money_saved, "minutes_saved": minutes_saved, "time_value": time_value,
        "total_value": money_saved + time_value, "vehicles": vehicles, "people": people,
    }
