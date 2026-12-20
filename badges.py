# badges.py：勳章系統
# 每個勳章 = 圖示、名稱、說明、要看哪個數字、達標門檻

BADGES = [
    # (圖示, 名稱, 說明, 統計項目, 門檻, 等級)
    ("🌱", "低碳新手", "完成第 1 趟低碳行程", "trips", 1, "bronze"),
    ("🍃", "減碳 1 公斤", "累積少排 1 公斤 CO₂", "co2_kg", 1, "bronze"),
    ("🚲", "YouBike 騎士", "騎 YouBike 累積 10 公里", "bike_km", 10, "silver"),
    ("🚇", "捷運常客", "搭捷運、輕軌累積 30 公里", "rail_km", 30, "silver"),
    ("🌳", "減碳 5 公斤", "累積少排 5 公斤 CO₂", "co2_kg", 5, "gold"),
    ("🗺️", "高雄探險家", "完成 10 趟行程", "trips", 10, "gold"),
    ("💰", "省錢高手", "累積省下 8,000 元", "money", 8000, "gold"),
    ("🌏", "減碳 20 公斤", "累積少排 20 公斤 CO₂", "co2_kg", 20, "diamond"),
]

# 勳章等級：英文代號 → 顯示的中文
TIERS = {"bronze": "銅", "silver": "銀", "gold": "金", "diamond": "鑽石"}

# 統計項目的中文單位，進度條會用到
UNITS = {"trips": "趟", "co2_kg": "公斤", "rail_km": "公里", "bike_km": "公里", "money": "元"}


def summarize(records):
    """把所有行程紀錄加總成統計數字
    records 是一個 list，每一筆長這樣：
    {"name": "駁二約會", "segments": [("捷運", 4), ...], "money": 120, "minutes": 10, "co2_g": 1730}"""
    stats = {"trips": 0, "co2_kg": 0, "rail_km": 0, "bike_km": 0, "money": 0, "minutes": 0}
    for r in records:
        stats["trips"] += 1
        stats["co2_kg"] += r["co2_g"] / 1000
        stats["money"] += max(r["money"], 0)     # 多花錢的那趟不算進「省下」
        stats["minutes"] += r["minutes"]
        for mode, km in r["segments"]:
            if mode in ("捷運", "輕軌"):
                stats["rail_km"] += km
            if mode == "YouBike":
                stats["bike_km"] += km
    return stats


def earned_badges(stats):
    """回傳已經拿到的勳章名稱"""
    return {name for icon, name, desc, key, goal, tier in BADGES if stats[key] >= goal}
