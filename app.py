# app.py：網頁畫面
# 執行方式：雙擊「啟動.bat」，或在這個資料夾輸入  python -m streamlit run app.py
#
# 這是正式版（手機畫面），可以選幾台汽車、機車、計程車
# 舊版備份：app_手機版舊.py（不能選台數）、app_電腦版.py（最早的電腦版）
# 畫面最下面的導覽列分成三頁：
#   規劃（前台民眾）、勳章（前台民眾）、後台（政府與企業，裡面再選報表）
# 後台平常不顯示（給評審、同學的網址只有前台），下面兩種情況才會出現：
#   1. 網址最後加上 ?view=admin
#   2. 在自己電腦用「啟動.bat」打開

import os
import streamlit as st
import pandas as pd
from carbon import EMISSION_FACTORS, yearly_reduction
from costs import SCENARIOS, PARKING_LEVELS
from costs_vehicles import compare_vehicles
from badges import BADGES, TIERS, UNITS, summarize, earned_badges
from demo_data import SAMPLE_TRIPS, demo_month, backend_daily, backend_routes, backend_companies, \
    backend_crowd, backend_departments, CROWD_AREAS, CROWD_SLOTS

st.set_page_config(page_title="碳行高雄", page_icon="🌿", layout="centered")

# ---------- 告訴瀏覽器「這是中文網頁，不要自動翻譯」 ----------
# Streamlit 預設把網頁標成英文，Chrome／Edge 會跳出自動翻譯，翻譯會改壞畫面並出現 removeChild 錯誤
st.html("""<script>
document.documentElement.lang = "zh-Hant";
document.documentElement.setAttribute("translate", "no");
document.body.classList.add("notranslate");
if (!document.querySelector('meta[name="google"]')) {
  const m = document.createElement("meta"); m.name = "google"; m.content = "notranslate"; document.head.appendChild(m);
}
</script>""", unsafe_allow_javascript=True)

# ---------- 外觀：用 CSS 調整顏色和卡片樣式 ----------
st.markdown("""
<style>
/* 在電腦上打開時，也維持手機的寬度 */
[data-testid="stMainBlockContainer"], [data-testid="stBottomBlockContainer"] {max-width: 480px; padding-left: 16px; padding-right: 16px;}
[data-testid="stBottomBlockContainer"] {padding-top: 8px; padding-bottom: calc(8px + env(safe-area-inset-bottom));}
/* 手指滑過圖表時要捲動頁面，不要縮放圖表 */
[data-testid="stVegaLiteChart"] {pointer-events: none;}
.st-key-nav button {min-height: 48px; font-weight: 700;}
.hero {background: linear-gradient(120deg, #1a6a50, #238361); color: white; padding: 14px 18px; border-radius: 16px; margin-bottom: 16px;}
.hero .title {color: white; font-size: 22px; font-weight: 800; line-height: 1.4;}
.hero .sub {color: #ffffff; font-size: 13px;}
/* 數字卡片：一排兩張，單數時最後一張佔滿整排 */
.cards {display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-bottom: 16px;}
.card {background: #ffffff; border: 1px solid #d5e6dd; border-radius: 14px; padding: 12px 14px; min-width: 0;}
.card:last-child:nth-child(odd) {grid-column: 1 / -1;}
.card .label {color: #5b7068; font-size: 13px;}
.card .big {font-size: 22px; font-weight: 800; color: #1f7a5c; line-height: 1.35;}
.card .big.bad {color: #b04a34;}
.card .small {color: #5b7068; font-size: 12px; line-height: 1.5;}
.route {background: #ffffff; border: 2px solid #d5e6dd; border-radius: 16px; padding: 14px 16px; margin-bottom: 16px;}
.route-title {font-weight: 800; color: #1f7a5c; margin-bottom: 8px; font-size: 17px;}
.stop {display: flex; align-items: center; gap: 10px; padding: 5px 0; font-size: 15px; border-left: 3px solid #cfe6da;
       margin-left: 12px; padding-left: 14px; position: relative;}
.stop .dot {position: absolute; left: -14px; width: 24px; height: 24px; border-radius: 50%; background: #1f7a5c;
       color: white; font-size: 13px; font-weight: 800; display: flex; align-items: center; justify-content: center;}
/* ===== 勳章：金屬外框＋流光＋緞帶 ===== */
.medal-wrap {position: relative; text-align: center; padding: 16px 10px 14px; border-radius: 20px; margin-bottom: 4px;
  background: radial-gradient(circle at 50% 0%, #fffdf6, #f6efdc); border: 1px solid #eadcb4;
  box-shadow: 0 8px 20px rgba(60,45,10,.10); transition: transform .2s, box-shadow .2s;}
.ribbon {width: 64px; height: 26px; margin: 0 auto -8px; position: relative; z-index: 0;
  background: linear-gradient(90deg, #1f7a5c 0 33%, #f2b134 33% 67%, #1f7a5c 67%);
  clip-path: polygon(0 0, 100% 0, 78% 100%, 22% 100%);}
.medal {width: 84px; height: 84px; margin: 0 auto; border-radius: 50%; padding: 7px; position: relative;
  overflow: hidden; z-index: 1; box-shadow: 0 6px 14px rgba(0,0,0,.28), inset 0 2px 3px rgba(255,255,255,.8);}
.medal .inner {width: 100%; height: 100%; border-radius: 50%; display: flex; align-items: center;
  justify-content: center; font-size: 36px;
  background: radial-gradient(circle at 35% 30%, #ffffff, #f3efe4 60%, #d8d0bb);
  box-shadow: inset 0 3px 8px rgba(0,0,0,.28);}
.medal::after {content: ""; position: absolute; top: -50%; left: -90%; width: 45%; height: 200%;
  background: linear-gradient(90deg, transparent, rgba(255,255,255,.85), transparent);
  transform: rotate(25deg); animation: shine 3.2s ease-in-out infinite;}
@keyframes shine {0% {left: -90%;} 55%, 100% {left: 140%;}}
@keyframes glow {0%, 100% {box-shadow: 0 0 10px #8fdcff, 0 6px 14px rgba(0,0,0,.28);}
                 50% {box-shadow: 0 0 28px #b28dff, 0 6px 14px rgba(0,0,0,.28);}}
.bronze .medal {background: conic-gradient(from 45deg, #7a3f17, #e8a96b, #9c5528, #f5c590, #7a3f17);}
.silver .medal {background: conic-gradient(from 45deg, #7f8a96, #f6f8fb, #a3aeb9, #ffffff, #7f8a96);}
.gold .medal {background: conic-gradient(from 45deg, #a87800, #ffe28a, #c8941a, #fff4bf, #a87800);}
.diamond .medal {background: conic-gradient(from 45deg, #5cc8ff, #ecfbff, #a67cff, #ffffff, #5cc8ff);
  animation: glow 2.2s ease-in-out infinite;}
.tier {display: inline-block; margin-top: 10px; font-size: 12px; font-weight: 800; letter-spacing: 2px;
  padding: 2px 12px; border-radius: 99px; color: #fff;}
.bronze .tier {background: #9c5528;} .silver .tier {background: #8a96a3;}
.gold .tier {background: linear-gradient(90deg, #b8860b, #e6b422);}
.diamond .tier {background: linear-gradient(90deg, #3fb6f2, #9b6dff);}
.medal-wrap .name {font-weight: 900; font-size: 15px; margin-top: 6px; color: #3b2f12;}
.medal-wrap .desc {font-size: 12px; color: #6b6150;}
.medal-wrap.off {background: #f3f3f3; border: 1px dashed #c9c9c9; box-shadow: none;}
.medal-wrap.off .medal, .medal-wrap.off .ribbon, .medal-wrap.off .tier {filter: grayscale(100%); opacity: .35;}
.medal-wrap.off .medal::after {display: none;}
.medal-wrap.off .diamond, .medal-wrap.off .medal {animation: none;}
.lock {position: absolute; top: 12px; right: 14px; font-size: 18px;}
.tag {display: inline-block; background: #e3f1e9; color: #1f7a5c; border-radius: 99px; padding: 2px 12px;
      font-size: 13px; font-weight: 700; margin-right: 6px;}
.tag.back {background: #e6edf7; color: #2f5f9e;}
</style>
""", unsafe_allow_html=True)


def cards(*items):
    """畫一組數字卡片（手機上一排兩張）。每張 = (標題, 大數字, 小字說明, 是不是壞消息)，後兩個可省略"""
    html = ""
    for item in items:
        label, big, small, bad = (*item, "", False)[:4] if len(item) == 2 else (*item, False)[:4]
        html += (f'<div class="card"><div class="label">{label}</div>'
                 f'<div class="{"big bad" if bad else "big"}">{big}</div><div class="small">{small}</div></div>')
    st.markdown(f'<div class="cards">{html}</div>', unsafe_allow_html=True)


# ---------- 記錄使用者完成的行程（只存在這次開啟的網頁裡） ----------
if "records" not in st.session_state:
    st.session_state.records = []

# ---------- 固定在畫面最下面的導覽列 ----------
PAGES = ["🧭 規劃", "🏅 勳章", "📊 後台"]
# 注意：這只是把後台藏起來，不是密碼保護；後台目前都是模擬資料
show_admin = st.query_params.get("view") == "admin" or os.environ.get("CARBON_ADMIN") == "1"
visible_pages = PAGES if show_admin else PAGES[:2]
with st.bottom:
    page = st.segmented_control("頁面", visible_pages, default=PAGES[0], required=True, key="nav",
                                label_visibility="collapsed", width="stretch")

st.markdown('<div class="hero"><div class="title">🌿 碳行高雄</div>'
            '<div class="sub">省錢、省時間、玩得開心，減碳順便完成</div></div>', unsafe_allow_html=True)

REPORTS = ["🌿 減碳總覽", "🏙️ 人潮數據", "🏢 企業減碳", "🌍 減碳額度", "🧪 情境模擬"]
report_page = None
if page == PAGES[2]:
    report_page = st.pills("後台報表（政府與企業）", REPORTS, default=REPORTS[0], required=True,
                           key="report_page", persist_state="session")

# 換頁時回到最上面（頁名寫在裡面，換頁才會重新執行）
st.html(f"""<script>/* {page} {report_page} */
document.querySelector('[data-testid="stMain"]')?.scrollTo(0, 0);
</script>""", unsafe_allow_javascript=True)

# =====================================================================
# 前台 1：規劃行程
# =====================================================================
if page != PAGES[0]:
    st.session_state.last_trip = None      # 離開規劃頁，回來時要重新載入修改過的路段

if page == PAGES[0]:
    trip_name = st.selectbox("示範行程", list(SAMPLE_TRIPS), key="trip_name", persist_state="session")
    trip = SAMPLE_TRIPS[trip_name]

    # ---- 誰要去、平常怎麼去、什麼時段（收合起來，點開才改） ----
    with st.expander("👨‍👩‍👧‍👦 誰要去？開幾台車？（點我修改）"):
        with st.grid(2, min_column_width=120):
            adults = st.number_input("大人", 1, 8, 2, key="adults", persist_state="session")
            children = st.number_input("兒童（半價）", 0, 6, 0, key="children", persist_state="session")
            stay_hours = st.number_input("停留幾小時", 1.0, 12.0, float(trip["stay_hours"]), 0.5,
                                         key=f"stay_{trip_name}", persist_state="session")
        has_tpass = st.toggle("大人有 TPASS 月票", value=True, key="has_tpass", persist_state="session")

        st.markdown("**🚗 平常怎麼去？各幾台？**（可以混搭）")
        with st.grid(2, min_column_width=120):
            counts = {
                "自用小客車": st.number_input("🚗 汽車（坐 5 人）", 0, 10, 1, key="n_car", persist_state="session"),
                "機車": st.number_input("🛵 機車（坐 2 人）", 0, 10, 0, key="n_moto", persist_state="session"),
                "計程車": st.number_input("🚕 計程車（坐 4 人）", 0, 10, 0, key="n_taxi", persist_state="session"),
            }
            taxi_rides = 2
            if counts["計程車"]:
                taxi_rides = st.number_input("計程車搭幾趟", 1, 10, 2, key="taxi_rides", persist_state="session",
                                             help="去程、回程各算一趟；中間換景點也搭就再加")
        taxi_night = False
        if counts["計程車"]:
            taxi_night = st.toggle("夜間搭車（23:00～06:00，加 2 成）", key="taxi_night", persist_state="session")
        scenario = st.selectbox("出發時段", list(SCENARIOS), index=1, key="scenario", persist_state="session")
        parking_level = st.selectbox("附近停車場", list(PARKING_LEVELS), key="parking_level",
                                     format_func=lambda n: n.replace("（最高價）", "").replace("最高價", ""),
                                     persist_state="session", disabled=(counts["自用小客車"] == 0))
        full_day = st.toggle("停整天", value=False, key="full_day", persist_state="session",
                             disabled=(counts["自用小客車"] == 0))
    who_text = f"{adults} 位大人" + (f"、{children} 位兒童" if children else "")
    SHORT = {"自用小客車": "🚗 汽車", "機車": "🛵 機車", "計程車": "🚕 計程車"}
    vehicles_text = "＋".join(f"{SHORT[m]} {n} 台" for m, n in counts.items() if n)
    st.caption(f"目前以 {who_text}｜{vehicles_text or '還沒選車'}｜{scenario}｜停留 {stay_hours:g} 小時計算")

    stops_html = "".join(f'<div class="stop"><span class="dot">{i + 1}</span>{s}</div>'
                         for i, s in enumerate(trip["stops"]))
    st.markdown(f'<div class="route"><div class="route-title">{trip["theme"]}｜順路好去處</div>{stops_html}</div>',
                unsafe_allow_html=True)
    if "note" in trip:
        st.info("📌 " + trip["note"])

    with st.expander("✏️ 查看或修改這趟行程的每一段路"):
        # 換行程或換頁再回來時，從上次修改的內容接著改
        edited = st.session_state.setdefault("edited_trips", {})
        if st.session_state.get("last_trip") != trip_name:
            st.session_state.last_trip = trip_name
            st.session_state.trip_start = edited.get(
                trip_name, pd.DataFrame(trip["segments"], columns=["交通方式", "距離(公里)"]))
        trip_table = st.data_editor(
            st.session_state.trip_start, hide_index=True, num_rows="dynamic", key=f"editor_{trip_name}",
            column_config={
                "交通方式": st.column_config.SelectboxColumn(
                    options=[m for m in EMISSION_FACTORS if m not in ("自用小客車", "機車")], required=True),
                "距離(公里)": st.column_config.NumberColumn(min_value=0.0, step=0.5, required=True),
            },
        )
        edited[trip_name] = trip_table.reset_index(drop=True)
    trip_table = trip_table.dropna()
    segments = list(zip(trip_table["交通方式"], trip_table["距離(公里)"]))

    if len(segments) == 0:
        st.warning("請至少輸入一段路。")
    elif not vehicles_text:
        st.warning("請至少選一台車（汽車、機車或計程車），才能跟大眾運輸比較。")
    else:
        r = compare_vehicles(segments, counts, adults, children, 0, has_tpass, scenario, parking_level,
                             stay_hours, full_day, taxi_rides, taxi_night)
        co2 = r["co2_saved"]
        money, minutes = r["money_saved"], r["minutes_saved"]
        who = f"{r['people']} 人" if r["people"] > 1 else "你"

        if r["seats"] < r["people"]:
            st.warning(f"⚠️ 這些車只坐得下 {r['seats']} 人，但有 {r['people']} 人要去，請再加一台車。")

        if money + r["time_value"] > 0:
            st.success(f"🎉 算上時間的價值，{who}這趟總共划算 **{money + r['time_value']:,.0f} 元**")

        cost_text = f"大眾運輸 {r['transit_cost']:,.0f} 元<br>{vehicles_text} {r['drive_cost']:,.0f} 元"
        cards(
            (f"💰 {who}這趟省下", f"{money:,.0f} 元", cost_text) if money >= 0
            else (f"💰 {who}這趟多花", f"{-money:,.0f} 元", cost_text, True),
            ("⏱️ 少花時間", f"{minutes:,.0f} 分鐘", "不用塞車、等車位" if r["slowest"] != "計程車" else "不用塞車、等叫車") if minutes >= 0
            else ("⏱️ 多花時間", f"{-minutes:,.0f} 分鐘", "搭大眾運輸比較慢", True),
            ("⌛ 時間值多少", f"{r['time_value']:,.0f} 元", f"最低時薪 205 元 × {adults} 位大人"),
            ("🌿 每人少排", f"{co2 / 1000:.2f} kg", "CO₂，匿名送到後台"),
        )

        with st.expander("🧾 怎麼算的？每一筆都列給你看"):
            def detail(rows, name, unit):
                """畫一張明細表（文字太長會自動換行）"""
                st.table(pd.DataFrame([(k, f"{v:,.0f}") for k, v in rows], columns=[name, unit]).set_index(name))

            st.markdown("**🚇 搭大眾運輸**")
            detail([(k.replace("、長者免費", ""), v) for k, v in r["transit_money"]], "花費", "元")
            detail(r["transit_time"], "時間", "分鐘")
            for mode, (side_money, side_time) in r["sides"].items():
                st.markdown(f"**{SHORT[mode]}（{counts[mode]} 台）**")
                detail(side_money, "花費", "元")
                detail(side_time, "時間", "分鐘")
            if len(r["sides"]) > 1:
                st.caption(f"好幾種車一起出門時，時間以最慢的{SHORT[r['slowest']]}計算，因為大家要等到齊。")
            st.caption("⚠️ 開車／騎車的花費與時間一律以查到的最高值計算。"
                       "油價：中油 2026/12 公告 98 無鉛 34.7 元；駁二周邊路邊停車：每 30 分 40 元、單日最高 640 元；"
                       "熱門商圈民營停車場：每半小時 50 元、假日當日最高 2400 元；機車停車：單日最高 30 元；"
                       "車速：TomTom 高雄市中心每 10 公里約 26 分鐘；時間價值：2027 最低時薪 205 元。"
                       "油耗、耗損、等車、找車位與排隊時間為估計值。")
            if counts["計程車"]:
                st.caption("🚕 高雄計程車：1.25 公里內 85 元、之後每 200 公尺 5 元、停等每 100 秒 5 元、夜間加 2 成（依新聞報導）。"
                           "停等占車程 20%、每趟等車 5 分鐘為估計值；碳排先比照自用小客車。")

        if st.button("✅ 我完成了這趟行程", type="primary", width="stretch"):
            before = earned_badges(summarize(st.session_state.records))
            st.session_state.records.append(
                {"name": trip_name, "segments": segments, "money": money, "minutes": max(minutes, 0), "co2_g": co2})
            new = earned_badges(summarize(st.session_state.records)) - before
            if new:
                st.balloons()
                tier_of = {b[1]: TIERS[b[5]] for b in BADGES}
                for n in sorted(new):
                    st.toast(f"🏅 解鎖{tier_of[n]}勳章：{n}！")
                st.success("🎉 獲得新勳章：" + "、".join(sorted(new)) + "！到下面的「勳章」看看")
            else:
                st.success("已記錄！到下面的「勳章」看看你的進度")
# =====================================================================
# 前台 2：我的勳章
# =====================================================================
if page == PAGES[1]:
    stats = summarize(st.session_state.records)
    got = earned_badges(stats)

    cards(("完成行程", f"{stats['trips']} 趟"),
          ("累積省下", f"{stats['money']:,.0f} 元"),
          ("少花時間", f"{stats['minutes']:,.0f} 分鐘"),
          ("順便少排", f"{stats['co2_kg']:.1f} kg CO₂"))

    st.subheader(f"🏅 勳章牆（{len(got)} / {len(BADGES)}）")
    wall = st.grid(2, min_column_width=120)
    for icon, name, desc, key, goal, tier in BADGES:
        with wall.cell():
            state = "on" if name in got else "off"
            lock = "" if name in got else '<div class="lock">🔒</div>'
            st.markdown(f'<div class="medal-wrap {state} {tier}">{lock}<div class="ribbon"></div>'
                        f'<div class="medal"><div class="inner">{icon}</div></div>'
                        f'<div class="tier">{TIERS[tier]}勳章</div>'
                        f'<div class="name">{name}</div><div class="desc">{desc}</div></div>',
                        unsafe_allow_html=True)
            if name not in got:
                now = stats[key]
                st.progress(min(now / goal, 1.0), text=f"{now:,.1f} / {goal} {UNITS[key]}")

    st.divider()
    if st.button("📅 載入示範紀錄（一個月）", width="stretch"):
        st.session_state.records = demo_month()
        st.rerun()
    if st.button("🗑️ 清除紀錄", width="stretch"):
        st.session_state.records = []
        st.rerun()

    if st.session_state.records:
        with st.expander("📜 行程紀錄"):
            st.dataframe(pd.DataFrame([{
                "行程": r["name"], "省下(元)": round(r["money"]), "少排(g CO₂)": round(r["co2_g"])}
                for r in st.session_state.records]), hide_index=True)

# =====================================================================
# 後台 1：減碳儀表板（模擬資料）
# =====================================================================
if report_page == REPORTS[0]:
    st.markdown('<span class="tag back">模擬資料</span>', unsafe_allow_html=True)
    daily = pd.DataFrame(backend_daily(), columns=["日", "行程數", "減碳(公斤)"]).set_index("日")

    cards(("本月減碳總量", f"{daily['減碳(公斤)'].sum() / 1000:,.1f} 公噸 CO₂", "全市使用者匿名彙整"),
          ("本月低碳行程", f"{daily['行程數'].sum():,} 趟"),
          ("每日平均", f"{daily['減碳(公斤)'].mean():,.0f} 公斤", "週末出遊較多"))

    st.write("**每日減碳量（公斤 CO₂）**")
    st.line_chart(daily["減碳(公斤)"])
    st.write("**熱門低碳路線（本月趟數）**")
    routes = pd.DataFrame(backend_routes(), columns=["路線", "趟數"]).set_index("路線")
    st.bar_chart(routes, horizontal=True)

    st.write("**🏢 企業 ESG 減碳報表**（公司名稱為虛構）")
    st.table(pd.DataFrame(backend_companies(), columns=["企業", "員工數", "減碳(公斤)"]).set_index("企業")
             .style.format({"減碳(公斤)": "{:,.1f}"}))

# =====================================================================
# 後台：人潮數據服務（只賣統計，不賣個人資料）
# =====================================================================
if report_page == REPORTS[1]:
    st.markdown('<span class="tag back">模擬資料</span>', unsafe_allow_html=True)
    st.subheader("哪裡人多、什麼時候人多？賣的是統計，不是個人資料")
    crowd = pd.DataFrame(backend_crowd(), columns=["區域", "時段", "人次"])
    K_MIN = 30   # 少於 30 人次的格子不顯示，避免反推出個人

    top = crowd.groupby("區域")["人次"].sum().idxmax()
    top_slot = crowd.groupby("時段")["人次"].sum().idxmax()
    cards(("本月匿名到訪人次", f"{crowd['人次'].sum():,}", "使用者同意後才收集"),
          ("最熱門區域", top),
          ("最熱門時段", top_slot))

    pivot = crowd.pivot(index="區域", columns="時段", values="人次")[CROWD_SLOTS]
    pivot = pivot.where(pivot >= K_MIN)          # 太少的格子變成空白
    st.write("**各區域 × 時段 到訪人次（顏色越深人越多）**")
    vmax = pivot.max().max()

    def heat(v):
        """依人次深淺上綠色（不需要額外安裝套件）"""
        if pd.isna(v):
            return "color: #999999"
        alpha = 0.12 + 0.75 * v / vmax
        text = "white" if alpha > 0.55 else "#12322b"
        return f"background-color: rgba(31, 122, 92, {alpha:.2f}); color: {text}; font-weight: 700"

    st.table(pivot.style.map(heat).format("{:,.0f}", na_rep="—"))

    area = st.selectbox("看單一區域", CROWD_AREAS, key="area", persist_state="session")
    st.bar_chart(crowd[crowd["區域"] == area].set_index("時段")["人次"])

    st.write("**🔒 資料保護原則**")
    st.markdown("- 使用者**同意**後才收集，隨時可以在設定中**退出**\n"
                "- 只提供**統計後的數字**，不提供任何個人行程、帳號或手機資料\n"
                f"- 少於 **{K_MIN} 人次**的格子不顯示，避免反推出個人\n"
                "- 依《個人資料保護法》辦理，並請第三方定期稽核")

# =====================================================================
# 後台：企業減碳計畫（員工自願參加，只看部門統計）
# =====================================================================
if report_page == REPORTS[2]:
    st.markdown('<span class="tag back">模擬資料</span>', unsafe_allow_html=True)
    st.subheader("企業減碳計畫：設定目標、提供獎勵，讓員工自願少開車")
    companies = [c[0] for c in backend_companies()]
    company = st.selectbox("企業（名稱為虛構）", companies, key="company", persist_state="session")
    depts = pd.DataFrame(backend_departments(company), columns=["部門", "參加員工", "低碳行程", "減碳(公斤)"])

    target = st.number_input("本月公司減碳目標（公斤）", 100, 5000, 600, 50, key="target", persist_state="session")
    points = st.number_input("每減 1 公斤送員工點數", 1, 100, 10, key="points", persist_state="session")
    total_kg = depts["減碳(公斤)"].sum()
    cards(("本月已減碳", f"{total_kg:,.0f} 公斤", f"目標 {target:,} 公斤"),
          ("自願參加員工", f"{depts['參加員工'].sum()} 人"),
          ("發出員工點數", f"{total_kg * points:,.0f} 點", "可換商家優惠"))
    st.progress(min(total_kg / target, 1.0), text=f"目標達成 {total_kg / target * 100:,.0f}%")

    st.write("**🏆 部門減碳排行**")
    st.bar_chart(depts.set_index("部門")["減碳(公斤)"])
    report = depts.assign(**{"減碳(公噸)": (depts["減碳(公斤)"] / 1000).round(3)})
    st.table(report.drop(columns="減碳(公噸)").set_index("部門").style.format({"減碳(公斤)": "{:,.1f}"}))
    st.download_button("📥 下載 ESG 減碳報表（CSV）", report.to_csv(index=False).encode("utf-8-sig"),
                       file_name=f"{company}_減碳報表.csv", mime="text/csv", width="stretch")
    st.caption("員工自願加入、可隨時退出；公司只看得到部門合計，看不到任何員工的個人行程。")

# =====================================================================
# 後台：減碳額度（碳權）
# =====================================================================
if report_page == REPORTS[3]:
    st.markdown('<span class="tag back">模擬資料</span>', unsafe_allow_html=True)
    st.subheader("把全市累積的減碳量，變成可以交易的減量額度")
    month_t = backend_daily()
    month_t = sum(r[2] for r in month_t) / 1000
    years = st.slider("累積幾年", 1, 5, 1, key="years", persist_state="session")
    total_t = month_t * 12 * years
    fee = 300   # 碳費一般費率：每公噸 300 元（環境部）

    cards(("可申請的減碳量", f"{total_t:,.0f} 公噸 CO₂", f"以本月 {month_t:,.1f} 公噸 × 12 個月 × {years} 年估算"),
          ("以碳費換算的參考價值", f"{total_t * fee:,.0f} 元", "碳費一般費率每公噸 300 元"),
          ("可以賣給誰", "需繳碳費的企業", "在台灣碳權交易所交易"))

    st.write("**🗺️ 從減碳量到可交易額度的路線**")
    steps = [
        ("✅", "累積減碳數據", "每趟行程自動計算，已在系統中完成"),
        ("⬜", "建立計算方法並請第三方查證", "依環境部自願減量專案規定，需有核可的減量方法與查證"),
        ("⬜", "申請註冊自願減量專案", "向環境部申請，通過後取得減量額度"),
        ("⬜", "在台灣碳權交易所出售", "買方是需要繳碳費或做增量抵換的國內企業"),
        ("🔭", "長期：國際市場（含歐盟）", "歐盟目前只接受巴黎協定第 6 條授權的碳權，且有比例上限，需政府層級合作"),
    ]
    for icon, title, desc in steps:
        st.markdown(f"{icon} **{title}**<br><span style='color:#5b7068; font-size:14px'>{desc}</span>", unsafe_allow_html=True)
    st.caption("參考價值只用來說明規模，實際成交價由碳權交易所市場決定；目前減量額度的買賣雙方都必須是事業，不開放個人。")

# =====================================================================
# 後台 2：情境模擬
# =====================================================================
if report_page == REPORTS[4]:
    st.subheader("拉一下，看見全市減碳潛力")

    population = st.number_input("高雄人口（萬人）", value=270, step=10, key="population", persist_state="session") * 10000
    ratio = st.slider("改搭大眾運輸的市民比例（%）", 0, 100, 20, key="ratio", persist_state="session") / 100
    trips = st.slider("每週出遊次數", 1, 7, 1, key="trips", persist_state="session")
    km = st.slider("平均單趟距離（公里）", 1, 30, 10, key="km", persist_state="session")
    old_mode = st.selectbox("原本的交通方式", ["機車", "自用小客車"], key="old_mode", persist_state="session")

    people, per_person_kg, tonnes = yearly_reduction(population, ratio, trips, km, old_mode)

    cards(("每年可減少", f"{tonnes:,.0f} 公噸", "CO₂"),
          ("改變習慣的人數", f"{people / 10000:,.1f} 萬人"),
          ("每人每年減少", f"{per_person_kg:,.0f} 公斤"))

    ratios = [10, 20, 30, 40, 50]
    results = [yearly_reduction(population, r / 100, trips, km, old_mode)[2] for r in ratios]
    st.write("**不同改搭比例下，每年減碳量（公噸 CO₂）**")
    st.bar_chart(pd.DataFrame({"每年減碳(公噸)": results}, index=[f"{r}%" for r in ratios]))

st.caption("碳排係數、票價等數字為初步估計，之後會以公開資料校正。")
