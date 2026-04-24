#!/usr/bin/env python3
"""Generate mock CSV data for DL2 game analytics tables in lufeng-demo.tencent_game.

Produces CSV files in mock_data/ directory, loadable via bq load.
Data is designed to support all 8 golden queries with meaningful results.
"""

import csv
import random
from datetime import date, timedelta
import os

random.seed(42)

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mock_data")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ========================================================================
# Helpers
# ========================================================================

def date_to_int(d):
    return int(d.strftime("%Y%m%d"))

def fmt_date(d):
    if d is None:
        return ""
    return d.isoformat()

def fmt_ts(d, hour=10, minute=0, second=0):
    if d is None:
        return ""
    return f"{d.isoformat()} {hour:02d}:{minute:02d}:{second:02d}"

def fmt_bool(v):
    if v is None:
        return ""
    return "true" if v else "false"

def fmt_val(v):
    if v is None:
        return ""
    return str(v)

def daterange(start, end):
    d = start
    while d <= end:
        yield d
        d += timedelta(days=1)

def write_csv(filepath, columns, rows):
    with open(filepath, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(columns)
        writer.writerows(rows)
    print(f"  {os.path.basename(filepath)}: {len(rows)} rows")

# ========================================================================
# 1. dim_quest_objective_info (static dimension)
# ========================================================================

QUEST_DATA = []
QUEST_ID_MAP = {}

main_quests = [
    (1, "mq_01", "Pilgrims Path", "Prolog", "main_quest"),
    (2, "mq_02", "Markers of Plague", "Prolog", "main_quest"),
    (3, "mq_03", "The Only Way Out", "Prolog", "main_quest"),
    (4, "mq_04", "Into the Dark", "Oldtown", "main_quest"),
    (5, "mq_05", "The Raid", "Oldtown", "main_quest"),
    (6, "mq_06", "Revolution", "Oldtown", "main_quest"),
    (7, "mq_07", "The Shoe", "Oldtown", "main_quest"),
    (8, "mq_08", "Observatory", "Oldtown", "main_quest"),
    (9, "mq_09", "Aitor", "Oldtown", "main_quest"),
    (10, "mq_10", "A Place to Call Home", "Oldtown", "main_quest"),
    (11, "mq_11", "Welcome on Board", "Citycenter", "main_quest"),
    (12, "mq_12", "Veronika", "Citycenter", "main_quest"),
    (13, "mq_13", "The Lost Light", "Citycenter", "main_quest"),
    (14, "mq_14", "Broadcast", "Citycenter", "main_quest"),
    (15, "mq_15", "The Breakthrough", "Citycenter", "main_quest"),
    (16, "mq_16", "Nightrunners", "Citycenter", "main_quest"),
    (17, "mq_17", "The Deal", "Citycenter", "main_quest"),
    (18, "mq_18", "Deals with the Devil", "Citycenter", "main_quest"),
    (19, "mq_19", "Double Time", "Citycenter", "main_quest"),
    (20, "mq_20", "The Renegades", "Citycenter", "main_quest"),
    (21, "mq_21", "Now or Never", "Finished", "main_quest"),
    (22, "mq_22", "X13", "Finished", "main_quest"),
    (23, "mq_23", "Lawan", "Finished", "main_quest"),
    (24, "mq_24", "The Survivors", "Finished", "main_quest"),
    (25, "mq_25", "Epilogue", "Finished", "main_quest"),
]

for quest_order, quest_id, name, story_part, quest_type in main_quests:
    QUEST_ID_MAP[quest_order] = quest_id
    for obj_idx in range(1, random.randint(2, 4)):
        QUEST_DATA.append({
            "quest_order": float(quest_order),
            "quest_id": quest_id,
            "eng_quest_name": name,
            "alterntive_quest_name": f"alt_{name}",
            "quest_type": quest_type,
            "story_part": story_part,
            "objective_id": f"{quest_id}_obj_{obj_idx:02d}",
            "obj_name": f"{name} - Objective {obj_idx}",
            "obj_order": float(obj_idx),
            "remarks": None,
        })

# ========================================================================
# 2. User Pool
# ========================================================================

class User:
    def __init__(self, uid, os_code, platform_group, reg_date,
                 max_quest_order=0, is_payer=False, ngp_count=0,
                 activity_level="moderate", psn_free_purchase_date=None):
        self.uid = uid
        self.os_code = os_code
        self.platform_group = platform_group
        self.reg_date = reg_date
        self.max_quest_order = max_quest_order
        self.is_payer = is_payer
        self.ngp_count = ngp_count
        self.activity_level = activity_level
        self.psn_free_purchase_date = psn_free_purchase_date
        self.active_days = set()

USERS = []

# --- PSN Free users (10): user_001..010, os=11/12 ---
psn_free_defs = [
    ("user_001", 11, date(2024, 11, 20), 3,  False, 0, "high",   date(2024, 11, 19)),
    ("user_002", 11, date(2024, 11, 25), 10, False, 0, "high",   date(2024, 11, 20)),
    ("user_003", 11, date(2024, 12, 1),  1,  False, 0, "moderate", date(2024, 11, 25)),
    ("user_004", 12, date(2024, 12, 5),  5,  True,  0, "moderate", date(2024, 12, 1)),
    ("user_005", 11, date(2024, 12, 15), 0,  False, 0, "low",    date(2024, 12, 10)),
    ("user_006", 11, date(2024, 3, 10),  21, True,  2, "high",   date(2024, 11, 19)),
    ("user_007", 11, date(2024, 4, 15),  15, False, 0, "moderate", date(2024, 11, 20)),
    ("user_008", 12, date(2024, 5, 1),   25, True,  5, "high",   date(2024, 11, 22)),
    ("user_009", 11, date(2024, 6, 20),  8,  False, 0, "low",    date(2024, 11, 25)),
    ("user_010", 11, date(2024, 7, 5),   12, False, 0, "moderate", date(2024, 11, 30)),
]
for uid, osc, rd, mqo, ip, ngp, al, pfd in psn_free_defs:
    USERS.append(User(uid, osc, "PSN Free", rd, mqo, ip, ngp, al, pfd))

# --- PSN Paid users (8): user_011..018, os=11/12 ---
psn_paid_defs = [
    ("user_011", 11, date(2024, 12, 3),  2,  False, 0, "moderate"),
    ("user_012", 11, date(2024, 2, 15),  22, True,  1, "high"),
    ("user_013", 12, date(2024, 5, 10),  18, True,  0, "moderate"),
    ("user_014", 11, date(2024, 1, 5),   25, True,  4, "high"),
    ("user_015", 11, date(2024, 8, 20),  7,  False, 0, "low"),
    ("user_016", 12, date(2024, 3, 1),   14, False, 0, "moderate"),
    ("user_017", 11, date(2024, 6, 15),  0,  False, 0, "low"),
    ("user_018", 11, date(2024, 9, 1),   4,  False, 0, "moderate"),
]
for uid, osc, rd, mqo, ip, ngp, al in psn_paid_defs:
    USERS.append(User(uid, osc, "PSN Paid", rd, mqo, ip, ngp, al))

# --- Xbox users (10): user_019..028, os=2/21 ---
xbox_defs = [
    ("user_019", 2,  date(2024, 12, 8),  1,  False, 0, "moderate"),
    ("user_020", 2,  date(2024, 2, 1),   20, True,  0, "high"),
    ("user_021", 21, date(2024, 4, 20),  10, False, 0, "moderate"),
    ("user_022", 2,  date(2024, 1, 10),  25, True,  3, "high"),
    ("user_023", 2,  date(2024, 7, 1),   5,  False, 0, "low"),
    ("user_024", 2,  date(2024, 9, 15),  15, True,  0, "moderate"),
    ("user_025", 21, date(2024, 3, 5),   22, False, 0, "high"),
    ("user_026", 2,  date(2024, 10, 1),  3,  False, 0, "moderate"),
    ("user_027", 2,  date(2024, 5, 15),  0,  False, 0, "low"),
    ("user_028", 2,  date(2024, 11, 1),  8,  False, 0, "moderate"),
]
for uid, osc, rd, mqo, ip, ngp, al in xbox_defs:
    USERS.append(User(uid, osc, "Xbox", rd, mqo, ip, ngp, al))

# --- Steam users (14): user_029..042, os=5 ---
steam_defs = [
    ("user_029", 5, date(2024, 12, 10), 0,  False, 0, "moderate"),
    ("user_030", 5, date(2024, 1, 20),  25, True,  6, "high"),
    ("user_031", 5, date(2024, 3, 15),  18, True,  0, "high"),
    ("user_032", 5, date(2024, 1, 5),   12, False, 0, "moderate"),
    ("user_033", 5, date(2024, 8, 10),  7,  False, 0, "low"),
    ("user_034", 5, date(2024, 6, 1),   22, True,  2, "high"),
    ("user_035", 5, date(2024, 2, 28),  3,  False, 0, "moderate"),
    ("user_036", 5, date(2024, 10, 15), 10, False, 0, "moderate"),
    ("user_037", 5, date(2024, 4, 1),   15, True,  0, "moderate"),
    ("user_038", 5, date(2024, 7, 20),  0,  False, 0, "low"),
    ("user_039", 5, date(2024, 5, 10),  21, True,  1, "high"),
    ("user_040", 5, date(2024, 9, 5),   5,  False, 0, "moderate"),
    ("user_041", 5, date(2024, 11, 20), 2,  False, 0, "moderate"),
    ("user_042", 5, date(2024, 12, 20), 1,  False, 0, "low"),
]
for uid, osc, rd, mqo, ip, ngp, al in steam_defs:
    USERS.append(User(uid, osc, "Steam", rd, mqo, ip, ngp, al))

# --- Other users (8): user_043..050, os=3 ---
other_defs = [
    ("user_043", 3, date(2024, 1, 15),  20, True,  0, "high"),
    ("user_044", 3, date(2024, 4, 10),  14, False, 0, "moderate"),
    ("user_045", 3, date(2024, 7, 25),  8,  False, 0, "moderate"),
    ("user_046", 3, date(2024, 10, 5),  3,  False, 0, "low"),
    ("user_047", 3, date(2024, 2, 20),  25, True,  4, "high"),
    ("user_048", 3, date(2024, 6, 15),  11, False, 0, "moderate"),
    ("user_049", 3, date(2024, 9, 1),   0,  False, 0, "low"),
    ("user_050", 3, date(2024, 11, 10), 6,  False, 0, "moderate"),
]
for uid, osc, rd, mqo, ip, ngp, al in other_defs:
    USERS.append(User(uid, osc, "Other", rd, mqo, ip, ngp, al))

# ========================================================================
# 3. Generate activity days (DWD source of truth)
# ========================================================================

GLOBAL_START = date(2024, 1, 1)
GLOBAL_END = date(2026, 1, 24)

KEY_PERIODS = [
    (date(2024, 1, 1),   date(2024, 3, 31)),
    (date(2024, 4, 1),   date(2024, 6, 30)),
    (date(2024, 7, 1),   date(2024, 10, 31)),
    (date(2024, 11, 1),  date(2025, 1, 15)),
    (date(2025, 1, 16),  date(2025, 7, 15)),
    (date(2025, 7, 16),  date(2025, 11, 30)),
    (date(2025, 12, 1),  date(2026, 1, 24)),
]

def generate_activity_days(user):
    active = set()
    activity_rates = {"high": 0.55, "moderate": 0.30, "low": 0.12}
    base_rate = activity_rates[user.activity_level]

    for period_start, period_end in KEY_PERIODS:
        eff_start = max(period_start, user.reg_date)
        if eff_start > period_end:
            continue
        rate = base_rate
        if period_start == date(2024, 11, 1):
            rate = min(rate * 1.4, 0.85)
        if period_start == date(2025, 7, 16):
            rate = min(rate * 1.2, 0.80)
        for d in daterange(eff_start, period_end):
            if random.random() < rate:
                active.add(d)

    active.add(user.reg_date)
    if random.random() < 0.6:
        active.add(user.reg_date + timedelta(days=1))
    if random.random() < 0.4:
        active.add(user.reg_date + timedelta(days=3))
    if random.random() < 0.3:
        active.add(user.reg_date + timedelta(days=7))
    if random.random() < 0.2:
        active.add(user.reg_date + timedelta(days=14))

    event_windows = [
        (date(2024, 11, 6), date(2024, 11, 25)),
        (date(2024, 12, 10), date(2025, 1, 2)),
        (date(2025, 10, 30), date(2025, 11, 20)),
    ]
    for ew_start, ew_end in event_windows:
        if user.reg_date <= ew_end:
            eff_s = max(ew_start, user.reg_date)
            days_in_window = list(daterange(eff_s, ew_end))
            n_active = max(1, int(len(days_in_window) * base_rate))
            for d in random.sample(days_in_window, min(n_active, len(days_in_window))):
                active.add(d)

    return {d for d in active if GLOBAL_START <= d <= GLOBAL_END and d >= user.reg_date}

for u in USERS:
    u.active_days = generate_activity_days(u)

# ========================================================================
# 4. Generate CSV data for each table
# ========================================================================

print("Generating mock CSV data...\n")

# --- dim_quest_objective_info ---
dim_columns = ["quest_order", "quest_id", "eng_quest_name", "alterntive_quest_name",
               "quest_type", "story_part", "objective_id", "obj_name", "obj_order", "remarks"]
dim_rows = []
for q in QUEST_DATA:
    dim_rows.append([
        q["quest_order"], q["quest_id"], q["eng_quest_name"], q["alterntive_quest_name"],
        q["quest_type"], q["story_part"], q["objective_id"], q["obj_name"],
        q["obj_order"], fmt_val(q["remarks"]),
    ])
write_csv(os.path.join(OUTPUT_DIR, "dim_quest_objective_info.csv"), dim_columns, dim_rows)

# --- dl2_ps_plus_players ---
ps_columns = ["userId", "platform", "productId", "createdAt",
              "conversionDate", "purchaseDate", "expirationDate", "entitlementId"]
ps_rows = []
for u in USERS:
    if u.psn_free_purchase_date is None:
        continue
    h, m = random.randint(8, 20), random.randint(0, 59)
    ps_rows.append([
        u.uid, "PS5", "prod_dl2_standard",
        fmt_ts(u.psn_free_purchase_date, 8, 0, 0),
        "",  # conversionDate always NULL
        fmt_ts(u.psn_free_purchase_date, h, m, 0),
        fmt_ts(u.psn_free_purchase_date + timedelta(days=365), 0, 0, 0),
        f"ent_{u.uid}",
    ])
write_csv(os.path.join(OUTPUT_DIR, "dl2_ps_plus_players.csv"), ps_columns, ps_rows)

# --- dwd_dl2_player_active_d ---
dwd_columns = ["game_code", "dtstatdate", "openid", "session", "country_code",
               "os", "lang_type", "level_max", "login_times", "online_time",
               "zone_id", "channelid", "device_id", "client_ip", "role_id"]
dwd_rows = []
countries = ["US", "DE", "PL", "JP", "BR", "GB", "FR"]
for u in USERS:
    for d in sorted(u.active_days):
        if u.activity_level == "high":
            online_time = random.randint(1800, 28800)
        elif u.activity_level == "low":
            online_time = random.randint(300, 7200)
        else:
            online_time = random.randint(600, 14400)
        dwd_rows.append([
            "dl2", fmt_date(d), u.uid, f"session_{u.uid}_{d.isoformat()}",
            random.choice(countries), u.os_code, "en",
            random.randint(1, 9), random.randint(1, 5), online_time,
            1, 0, 1, "127.0.0.1", 1,
        ])

# os=255 aggregate rows for testing exclusion
for u in USERS[:5]:
    d = sorted(u.active_days)[0] if u.active_days else u.reg_date
    dwd_rows.append([
        "dl2", fmt_date(d), u.uid, f"session_agg_{u.uid}",
        "US", 255, "en", 1, 1, 3600, 1, 0, 1, "127.0.0.1", 1,
    ])
write_csv(os.path.join(OUTPUT_DIR, "dwd_dl2_player_active_d.csv"), dwd_columns, dwd_rows)

# --- dwm_dl2_full_register_and_active_d_nologinchannel ---
DWM_SNAPSHOT_DATES = [
    date(2024, 11, 18), date(2024, 11, 20), date(2024, 12, 9),
    date(2024, 12, 31), date(2025, 1, 2), date(2025, 7, 15), date(2025, 11, 20),
]

dwm_columns = ["dtstatdate", "os", "game_code", "openid", "zone_id",
               "login_country_code", "ilevel", "register_date", "lang_type", "user_type",
               "login_count", "online_time", "total_login_count", "total_online_time",
               "total_login_days", "cbitmap", "cbitmap_reverse"]
dwm_rows = []
for snap_date in DWM_SNAPSHOT_DATES:
    for u in USERS:
        if u.reg_date > snap_date:
            continue

        # Build cbitmap: position 1 = snap_date, position N = snap_date - (N-1) days
        cbitmap_chars = []
        for offset in range(180):
            check_date = snap_date - timedelta(days=offset)
            if check_date < u.reg_date:
                cbitmap_chars.append('0')
            elif check_date in u.active_days:
                cbitmap_chars.append('1')
            else:
                cbitmap_chars.append('0')
        cbitmap = ''.join(cbitmap_chars)
        cbitmap_reverse = cbitmap[::-1]

        days_active_before = len([d for d in u.active_days if d <= snap_date])
        total_login_days = days_active_before
        total_login_count = total_login_days * random.randint(1, 3)
        total_online_time = total_login_days * random.randint(1800, 10800)
        login_count = 1 if snap_date in u.active_days else 0
        online_time = random.randint(600, 14400) if snap_date in u.active_days else 0

        dwm_rows.append([
            fmt_date(snap_date), u.os_code, "dl2", u.uid, 1,
            random.choice(["US", "DE", "PL", "JP"]), random.randint(1, 9),
            date_to_int(u.reg_date), "255", "255",
            login_count, online_time, total_login_count, total_online_time,
            total_login_days, cbitmap, cbitmap_reverse,
        ])

        # os=255 aggregate row
        dwm_rows.append([
            fmt_date(snap_date), 255, "dl2", u.uid, 1,
            "US", 1, date_to_int(u.reg_date), "255", "255",
            login_count, online_time, total_login_count, total_online_time,
            total_login_days, cbitmap, cbitmap_reverse,
        ])

# os=0 rows for dedup testing
for u in USERS[:5]:
    for snap_date in DWM_SNAPSHOT_DATES[:3]:
        if u.reg_date > snap_date:
            continue
        cbitmap = '1' + '0' * 179
        dwm_rows.append([
            fmt_date(snap_date), 0, "dl2", u.uid, 1,
            "US", 1, date_to_int(u.reg_date), "255", "255",
            1, 3600, 10, 36000, 10, cbitmap, cbitmap[::-1],
        ])
write_csv(os.path.join(OUTPUT_DIR, "dwm_dl2_full_register_and_active_d_nologinchannel.csv"),
          dwm_columns, dwm_rows)

# --- quests ---
quest_columns = ["version", "user", "platform", "realease_level", "session", "map_name",
                 "timestamp", "timeAbsolute", "timePlayed", "current_version", "file_date",
                 "platform_detail", "day_time", "number_of_players", "category", "quest_name",
                 "quest_id", "objective_name", "objective_id", "state", "file_ts",
                 "event_counter", "timeAbsolute_v2", "timePlayed_v2", "session_id", "timeAbsolute_v3"]
quest_rows = []
maps = ["villedor_center", "villedor_old", "world_map"]
for u in USERS:
    if u.max_quest_order == 0:
        continue
    relevant_quests = [(qo, qid) for qo, qid in QUEST_ID_MAP.items() if qo <= u.max_quest_order]
    for quest_order, quest_id in relevant_quests:
        days_from_reg = int((quest_order / max(u.max_quest_order, 1)) * 60) + random.randint(0, 14)
        event_date = u.reg_date + timedelta(days=days_from_reg)
        if event_date > GLOBAL_END:
            event_date = GLOBAL_END - timedelta(days=random.randint(0, 30))
        h, m, s = random.randint(8, 22), random.randint(0, 59), random.randint(0, 59)
        objectives = [q for q in QUEST_DATA if q["quest_id"] == quest_id]
        for obj in objectives:
            for state in ["started", "completed"]:
                quest_rows.append([
                    random.choice([100, 110, 120]), u.uid,
                    u.platform_group.replace(" ", "_"), "1.0",
                    f"save_{u.uid}_1", random.choice(maps),
                    fmt_ts(event_date, h, m, s),
                    random.randint(1000, 90000), random.randint(100, 50000),
                    120, event_date.isoformat(), "detail_v1",
                    round(random.random(), 2), 1,
                    "Main", obj["eng_quest_name"], quest_id,
                    obj["obj_name"], obj["objective_id"], state,
                    fmt_ts(event_date, h, min(m+1, 59), s),
                    random.randint(1, 1000),
                    round(random.uniform(1000, 90000), 2),
                    round(random.uniform(100, 500000), 2),
                    f"sid_{u.uid}_{event_date.isoformat()}", "",
                ])
write_csv(os.path.join(OUTPUT_DIR, "quests.csv"), quest_columns, quest_rows)

# --- session_created ---
session_columns = ["version", "user", "platform", "realease_level", "session", "map_name",
                   "timestamp", "timeAbsolute", "timePlayed", "current_version", "file_date",
                   "platform_detail", "difficulty", "new_game_plus", "modded_game", "file_ts",
                   "event_counter", "timeAbsolute_v2", "timePlayed_v2", "session_id",
                   "build_CL", "build_stage", "release", "environment", "build_name", "timeAbsolute_v3"]
session_rows = []
for u in USERS:
    active_days_sorted = sorted(u.active_days)
    if not active_days_sorted:
        continue
    n_sessions = min(len(active_days_sorted), random.randint(3, 15))
    session_days = sorted(random.sample(active_days_sorted, n_sessions))
    ngp_assigned = 0
    for d in session_days:
        is_ngp = False
        if u.ngp_count > 0 and ngp_assigned < u.ngp_count:
            remaining = u.ngp_count - ngp_assigned
            remaining_days = len([sd for sd in session_days if sd >= d])
            if remaining_days > 0 and random.random() < remaining / remaining_days:
                is_ngp = True
                ngp_assigned += 1
        h, m, s = random.randint(8, 22), random.randint(0, 59), random.randint(0, 59)
        session_rows.append([
            random.choice([100, 110, 120]), u.uid,
            u.platform_group.replace(" ", "_"), "1.0",
            f"save_{u.uid}_1", random.choice(maps),
            fmt_ts(d, h, m, s),
            random.randint(1000, 90000), random.randint(100, 50000),
            120, d.isoformat(), "detail_v1",
            random.choice([1, 2, 3, 4, 5]),
            fmt_bool(is_ngp), fmt_bool(False),
            fmt_ts(d, h, m, s),
            random.randint(1, 500),
            round(random.uniform(1000, 90000), 2),
            round(random.uniform(100, 500000), 2),
            f"sid_{u.uid}_{d.isoformat()}",
            "", "", "1.15.0", "production", "DL2_Build", "",
        ])
write_csv(os.path.join(OUTPUT_DIR, "session_created.csv"), session_columns, session_rows)

# --- ods_dl2_igc_d ---
igc_columns = ["dtstatdate", "ts_timestamp", "category", "title", "user",
               "transaction_country", "spend_igc", "topup_igc", "free_igc", "topup_usd",
               "bundle_cnt", "igc_cnt", "price", "dt_release_date",
               "acc_spend_igc", "acc_topup_igc", "acc_free_igc", "acc_topup_usd",
               "topup_usd_remove_platform_fee"]
igc_rows = []
payers = [u for u in USERS if u.is_payer]
for u in payers:
    active_days_sorted = sorted(u.active_days)
    if not active_days_sorted:
        continue
    n_payments = random.randint(2, 8)
    payment_days = sorted(random.sample(active_days_sorted, min(n_payments, len(active_days_sorted))))
    acc_topup = 0.0
    for d in payment_days:
        topup_amount = random.choice([0.99, 1.99, 4.99, 9.99, 19.99, 29.99, 49.99])
        acc_topup += topup_amount
        h, m = random.randint(10, 20), random.randint(0, 59)
        igc_rows.append([
            fmt_date(d), fmt_ts(d, h, m, 0),
            "DL Points", f"DL Points Pack {random.choice(['Small', 'Medium', 'Large', 'XL'])}",
            u.uid, random.choice(["US", "DE", "PL", "JP", "BR"]),
            0, int(topup_amount * 100), 0, round(topup_amount, 2),
            0, 1, round(topup_amount, 2), fmt_date(date(2024, 2, 9)),
            0, int(acc_topup * 100), 0, round(acc_topup, 2),
            round(topup_amount * 0.7, 2),
        ])

# Non-DL-Points rows for testing category filter
for u in payers[:3]:
    d = sorted(u.active_days)[0]
    igc_rows.append([
        fmt_date(d), fmt_ts(d, 12, 0, 0),
        "bundle", "Cosmetic Bundle", u.uid, "US",
        500, 0, 0, 0.0, 1, 0, 4.99, fmt_date(date(2024, 2, 9)),
        500, 0, 0, 0.0, 0.0,
    ])
write_csv(os.path.join(OUTPUT_DIR, "ods_dl2_igc_d.csv"), igc_columns, igc_rows)

# ========================================================================
# Summary
# ========================================================================

print(f"\n--- Data Summary ---")
print(f"Users: {len(USERS)} ({sum(1 for u in USERS if u.platform_group == 'PSN Free')} PSN Free, "
      f"{sum(1 for u in USERS if u.platform_group == 'PSN Paid')} PSN Paid, "
      f"{sum(1 for u in USERS if u.platform_group == 'Xbox')} Xbox, "
      f"{sum(1 for u in USERS if u.platform_group == 'Steam')} Steam, "
      f"{sum(1 for u in USERS if u.platform_group == 'Other')} Other)")
print(f"Payers: {len(payers)}")
print(f"NG+ users: {sum(1 for u in USERS if u.ngp_count > 0)}")
print(f"\nCSV files in {OUTPUT_DIR}/")
