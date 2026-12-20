# demo_data.py：示範用的「模擬資料」
# 真正上線前沒有使用者，所以先用亂數做出假的紀錄，讓評審看得到畫面效果。
# 畫面上都會標明「模擬資料」。

import random
from carbon import compare_with
from costs import compare

# 前台可以選的示範行程
# 每一條 = 主題、會經過的順路好去處、每一段交通（距離為示意，之後換成景點交通資料表）
SAMPLE_TRIPS = {
    "駁二＋西子灣約會": {
        "stay_hours": 5,
        "theme": "💕 約會",
        "stops": ["捷運西子灣站", "哈瑪星、西子灣看夕陽", "YouBike 到駁二藝術特區", "輕軌到光榮碼頭散步"],
        "segments": [("捷運", 4), ("YouBike", 2), ("輕軌", 2), ("捷運", 5)],
    },
    "新堀江逛街＋六合夜市": {
        "stay_hours": 4,
        "theme": "🛍️ 商圈逛街",
        "stops": ["捷運中央公園站", "新堀江商圈（出站步行約 2 分鐘）", "走到六合觀光夜市吃晚餐", "從美麗島站搭捷運回家"],
        "segments": [("捷運", 5), ("步行", 0.5), ("步行", 1), ("捷運", 5)],
    },
    "K-pop 追星：社長大人＋新堀江": {
        "stay_hours": 3,
        "theme": "💿 K-pop 追星",
        "stops": ["捷運中央公園站", "社長大人（五福二路的 K-pop 專輯店，傍晚後營業）", "新堀江商圈拍貼、逛周邊"],
        "segments": [("捷運", 5), ("步行", 0.6), ("步行", 0.4), ("捷運", 5)],
        "note": "社長大人約 16:20 後營業、週四公休，出發前請以店家公告為準。",
    },
    "K-pop 追星：夢時代 K-MONSTAR＋高流": {
        "stay_hours": 4,
        "theme": "💿 K-pop 追星",
        "stops": ["捷運前鎮高中站轉輕軌", "夢時代 B1 K-MONSTAR（專輯、周邊）", "輕軌到高雄流行音樂中心拍照"],
        "segments": [("捷運", 6), ("輕軌", 1.5), ("步行", 0.3), ("輕軌", 4), ("捷運", 4)],
        "note": "夢時代不定期有韓團快閃店，可以順便查查最新活動。",
    },
    "巨蛋演唱會＋瑞豐夜市": {
        "stay_hours": 5,
        "theme": "🎤 演唱會",
        "stops": ["捷運巨蛋站", "高雄巨蛋看演唱會", "散場後到瑞豐夜市吃宵夜", "搭捷運回家，不用跟車潮擠停車場"],
        "segments": [("捷運", 7), ("步行", 0.5), ("步行", 0.5), ("捷運", 7)],
    },
    "中央公園聖誕市集（季節限定）": {
        "stay_hours": 3,
        "theme": "🎄 市集活動",
        "stops": ["捷運中央公園站（出站就到）", "聖誕生活節燈飾與市集", "逛完走去新堀江"],
        "segments": [("捷運", 5), ("步行", 0.3), ("步行", 0.5), ("捷運", 5)],
        "note": "2026 高雄聖誕生活節到 2027/1/3，市集只在特定週末，請以官方公告為準。",
    },
    "輕軌市場小吃：建興市場": {
        "stay_hours": 2,
        "theme": "🎄 市集活動",
        "stops": ["搭輕軌到樹德家商站", "建興市場吃在地小吃", "輕軌沿線散步"],
        "segments": [("捷運", 4), ("輕軌", 3), ("步行", 0.5), ("輕軌", 3), ("捷運", 4)],
    },
    "週末帶小孩：輕軌沿線公園": {
        "stay_hours": 3,
        "theme": "👨‍👩‍👧 親子",
        "stops": ["搭輕軌出發", "沿線公園放電", "親子空間休息"],
        "segments": [("輕軌", 3), ("步行", 1), ("輕軌", 3)],
    },
    "蓮池潭散步": {
        "stay_hours": 3,
        "theme": "🌿 散步放鬆",
        "stops": ["捷運左營站", "YouBike 約 5 分鐘到蓮池潭", "龍虎塔、湖邊步道"],
        "segments": [("捷運", 9), ("YouBike", 2), ("YouBike", 2), ("捷運", 9)],
    },
}

def demo_month(seed=7):
    """產生「一家人一個月」的模擬行程紀錄，給勳章頁示範用（2 大人、開車族、假日、熱門景點路邊停車）"""
    rng = random.Random(seed)
    records = []
    for day in range(14):
        name = rng.choice(list(SAMPLE_TRIPS))
        t = SAMPLE_TRIPS[name]
        r = compare(t["segments"], "自用小客車", 2, 0, 0, True, "假日熱門景點", "熱門景點路邊（駁二周邊最高價）", t["stay_hours"])
        _, co2, _ = compare_with(t["segments"], "自用小客車")
        records.append({"name": name, "segments": t["segments"], "money": r["money_saved"],
                        "minutes": max(r["minutes_saved"], 0), "co2_g": co2})
    return records


def backend_daily(days=30, seed=11):
    """後台：全市每天的匿名彙整（模擬）。回傳 [(第幾天, 行程數, 減碳公斤), ...]"""
    rng = random.Random(seed)
    rows = []
    for d in range(1, days + 1):
        weekend = d % 7 in (6, 0)
        trips = rng.randint(380, 520) + (250 if weekend else 0) + d * 6   # 慢慢成長，週末比較多
        kg = trips * rng.uniform(0.9, 1.3)
        rows.append((d, trips, round(kg, 1)))
    return rows


def backend_routes(seed=12):
    """後台：熱門路線（模擬）"""
    rng = random.Random(seed)
    routes = ["駁二 ↔ 西子灣", "中央公園 ↔ 新堀江", "巨蛋 ↔ 瑞豐夜市", "夢時代 ↔ 高流", "蓮池潭 ↔ 左營", "美麗島 ↔ 六合夜市"]
    return [(r, rng.randint(800, 3200)) for r in routes]


def backend_companies():
    """後台：企業 ESG 減碳報表（模擬，公司名稱為虛構）"""
    return [
        ("A 科技股份有限公司", 126, 418.5),
        ("B 金融控股公司", 88, 296.2),
        ("C 半導體公司", 214, 702.9),
    ]


# ===================== 後台：人潮數據（模擬） =====================
CROWD_AREAS = ["駁二藝術特區", "新堀江商圈", "巨蛋／瑞豐夜市", "夢時代", "中央公園", "六合夜市", "蓮池潭"]
CROWD_SLOTS = ["平日白天", "平日晚上", "假日白天", "假日晚上"]


def backend_crowd(seed=21):
    """各區域、各時段，透過碳行高雄抵達的匿名人次（模擬）"""
    rng = random.Random(seed)
    base = {"駁二藝術特區": 900, "新堀江商圈": 1100, "巨蛋／瑞豐夜市": 1000, "夢時代": 800,
            "中央公園": 600, "六合夜市": 700, "蓮池潭": 400}
    boost = {"平日白天": 0.5, "平日晚上": 0.8, "假日白天": 1.4, "假日晚上": 1.6}
    rows = []
    for a in CROWD_AREAS:
        for s in CROWD_SLOTS:
            rows.append((a, s, int(base[a] * boost[s] * rng.uniform(0.8, 1.2))))
    return rows


# ===================== 後台：企業減碳計畫（模擬） =====================
def backend_departments(company, seed=31):
    """某企業各部門（員工自願參加）本月的減碳成果（模擬）"""
    rng = random.Random(seed + len(company))
    depts = ["研發部", "生產部", "業務部", "行政部", "財務部"]
    rows = []
    for d in depts:
        joined = rng.randint(8, 45)
        trips = joined * rng.randint(4, 12)
        kg = round(trips * rng.uniform(0.6, 1.4), 1)
        rows.append((d, joined, trips, kg))
    return rows
