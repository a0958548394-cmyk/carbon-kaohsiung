# costs_vehicles.py：車輛版的計算（可以選幾台汽車、機車、計程車，也可以混搭）
# 汽車、機車的算法沿用 costs.py，這裡只多了「台數」和「計程車」。

import math
from carbon import EMISSION_FACTORS, total_km, trip_emission
from costs import SCENARIOS, TIME_VALUE_PER_HOUR, SPEED_KMH, drive_side, transit_side

# 每台可以坐幾人（計程車不含司機）
SEATS = {"自用小客車": 5, "機車": 2, "計程車": 4}

# ---------------- 高雄計程車費率（2022/1/27 起，依新聞報導，正式使用前請核對交通局公告） ----------------
TAXI_START_KM = 1.25      # 起程 1.25 公里
TAXI_START_FARE = 85      # 起跳 85 元
TAXI_STEP_KM = 0.2        # 之後每 200 公尺
TAXI_STEP_FARE = 5        # 跳 5 元
TAXI_DELAY_SEC = 100      # 停等、塞車時每 100 秒跳 5 元
TAXI_NIGHT_RATE = 1.2     # 夜間 23:00～06:00 加 2 成
TAXI_DELAY_SHARE = 0.2    # 車程中有多少比例在停等（估計）
TAXI_WAIT_MIN = 5         # 每趟叫車、等車幾分鐘（估計）

# 計程車碳排係數先比照自用小客車（估計，沒有算空車繞路）
FACTORS = {**EMISSION_FACTORS, "計程車": EMISSION_FACTORS["自用小客車"]}


def taxi_fare(km, minutes, night=False):
    """一台計程車跑一趟的車資（元）"""
    steps = math.ceil(round(max(km - TAXI_START_KM, 0) / TAXI_STEP_KM, 6))
    delay_steps = int(minutes * 60 * TAXI_DELAY_SHARE // TAXI_DELAY_SEC)
    fare = TAXI_START_FARE + (steps + delay_steps) * TAXI_STEP_FARE
    return fare * TAXI_NIGHT_RATE if night else fare


def taxi_side(segments, count, rides, scenario, night=False):
    """搭計程車：全部距離平均分成 rides 趟，每台都要付一次車資"""
    km = sum(k for m, k in segments if m != "步行")
    walk_min = sum(k / SPEED_KMH["步行"] * 60 for m, k in segments if m == "步行")
    ride_min = km / 10 * SCENARIOS[scenario]["car_min_per_10km"]
    one = taxi_fare(km / rides, ride_min / rides, night)
    money = [(f"計程車資（每趟約 {one:,.0f} 元 × {rides} 趟{'，含夜間加 2 成' if night else ''}）× {count} 台",
              one * rides * count)]
    time = [("搭計程車", ride_min), (f"叫車、等車（{rides} 趟）", TAXI_WAIT_MIN * rides), ("景點之間走路", walk_min)]
    return money, time


def compare_vehicles(segments, counts, adults, children, elders, has_tpass, scenario, parking_level,
                     stay_hours, full_day=False, taxi_rides=2, taxi_night=False):
    """比較「搭大眾運輸」和「counts 這些車一起出門」
    counts 長這樣：{"自用小客車": 1, "機車": 0, "計程車": 1}，至少要有一台"""
    people = adults + children + elders
    t_money, t_time = transit_side(segments, adults, children, elders, has_tpass)

    sides = {}     # 每種車的明細：{車種: (花費明細, 時間明細)}
    for mode, n in counts.items():
        if n == 0:
            continue
        if mode == "計程車":
            sides[mode] = taxi_side(segments, n, taxi_rides, scenario, taxi_night)
        else:
            # drive_side 用人數推算台數，傳入「剛好坐滿 n 台」的人數就會得到 n 台
            money, time, _ = drive_side(segments, mode, n * SEATS[mode], scenario, parking_level, stay_hours, full_day)
            sides[mode] = (money, time)

    t_cost = sum(v for _, v in t_money)
    d_cost = sum(v for money, _ in sides.values() for _, v in money)
    t_min = sum(v for _, v in t_time)
    slowest = max(sides, key=lambda m: sum(v for _, v in sides[m][1]))   # 大家要等最慢的那台到
    d_min = sum(v for _, v in sides[slowest][1])
    minutes_saved = d_min - t_min

    # 每人碳排：依各車種的座位數加權平均（係數是「每人每公里」，所以不會因為多開一台而變多）
    seats = sum(n * SEATS[m] for m, n in counts.items())
    factor = sum(n * SEATS[m] * FACTORS[m] for m, n in counts.items()) / seats
    co2_saved = factor * total_km(segments) - trip_emission(segments)

    return {
        "transit_money": t_money, "transit_time": t_time, "sides": sides, "slowest": slowest,
        "transit_cost": t_cost, "drive_cost": d_cost, "transit_min": t_min, "drive_min": d_min,
        "money_saved": d_cost - t_cost, "minutes_saved": minutes_saved,
        "time_value": max(minutes_saved, 0) / 60 * TIME_VALUE_PER_HOUR * adults,
        "people": people, "seats": seats, "co2_saved": co2_saved,
    }
