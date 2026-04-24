# DL2 Analytics Business Context

Reference document for a conversational analytics agent translating natural-language questions into BigQuery SQL against the `lufeng-demo.tencent_game` dataset. Covers metrics, synonyms, dimensions, filters, joins, segmentation rules, and known data-quality caveats.

---

## 1. Metrics Catalog

### 1.1 User Volume Metrics

| Metric | Synonyms (ZH/EN) | Definition | Primary Table | SQL Pattern |
|---|---|---|---|---|
| **DAU** | 日活, daily active users | `COUNT(DISTINCT openid)` per day | `dwd_dl2_player_active_d` | `WHERE dtstatdate = <date> AND os != 255` |
| **MAU** | 月活, monthly active users | `COUNT(DISTINCT openid)` per calendar month | `dwd_dl2_player_active_d` | `DATE_TRUNC(dtstatdate, MONTH)` group |
| **AU** | 活跃用户, active users | `COUNT(DISTINCT openid)` over an arbitrary date range | `dwd_dl2_player_active_d` | `WHERE dtstatdate BETWEEN start AND end` |
| **New Users** | 新增用户, new registrations, 新增 | Users whose `register_date` falls within the analysis window | `dwm_*` (snapshot at `end_date`) | `PARSE_DATE('%Y%m%d', CAST(register_date AS STRING))` |

### 1.2 Retention Metrics

| Metric | Synonyms | Definition | SQL Pattern |
|---|---|---|---|
| **Dn Retention Rate** | D1/D3/D7/D14/D30 留存率 | Fraction of cohort users active exactly N days after registration or cohort date | `SAFE_DIVIDE(SUM(retained_dN), COUNT(DISTINCT userid))` |
| **login_days_last_30d** | 近30日登录天数 | Count of `'1'` characters in `SUBSTR(cbitmap, 1, 30)` | `LENGTH(REGEXP_REPLACE(SUBSTR(cbitmap, 1, 30), '0', ''))` |
| **last_active_date** | 最近活跃日 | Derived from cbitmap first `'1'` position | `DATE_SUB(dtstatdate, INTERVAL INSTR(cbitmap, '1') - 1 DAY)` |

**Retention granularity rules:**
- Common milestone shorthand: D1, D3, D7, D14, D30 — these are the standard check-points used when the user asks for "key retention metrics" or "retention milestones".
- **"D1 through D30"** (or "D1 到 D30", "D1–D30") means **every individual day from D1 to D30** — generate 30 separate columns (`d1_retention_rate`, `d2_retention_rate`, ... `d30_retention_rate`), not just the 5 milestones.
- **"D1, D3, D7"** (comma-separated list) means exactly those specific days only.
- When in doubt about which days are requested, prefer generating all days in the range rather than just the milestones.

**Retention SQL pattern (full D1–D30 example):**

Each day N is computed in a `retention_flag` CTE:
```sql
MAX(IF(a.activity_date = DATE_ADD(c.register_dt, INTERVAL N DAY), 1, 0)) AS retained_dN
```
Then aggregated in the final SELECT:
```sql
SAFE_DIVIDE(SUM(retained_dN), COUNT(DISTINCT openid)) AS dN_retention_rate
```
When "D1 through D30" is requested, generate all 30 `retained_d1` ... `retained_d30` columns in the CTE and all 30 `dN_retention_rate` columns in the final SELECT.

### 1.3 Monetization Metrics

| Metric | Synonyms | Definition | SQL Pattern |
|---|---|---|---|
| **Pay Rate** | 付费率 | Fraction of active users who are payers | `SAFE_DIVIDE(COUNT(DISTINCT payer_openid), COUNT(DISTINCT active_openid))` |
| **ARPPU** | 付费用户平均收入, Average Revenue Per Paying User | Revenue per paying user | `SAFE_DIVIDE(SUM(topup_usd), COUNT(DISTINCT payer_openid))` |
| **Revenue** | 收入, topup, 充值 | Sum of `topup_usd` from `ods_dl2_igc_d` | `SUM(topup_usd) WHERE category = 'DL Points' AND topup_usd > 0` |

### 1.4 Engagement Metrics

| Metric | Synonyms | Definition | SQL Pattern |
|---|---|---|---|
| **Playtime** | 游戏时长, online time, 在线时长 | `SUM(online_time) / 3600.0` (converts seconds → hours) | Source: `dwd_dl2_player_active_d.online_time` |
| **Avg Playtime per AU** | 人均时长, avg online time | Playtime divided by active users | `SAFE_DIVIDE(SUM(online_time)/3600.0, COUNT(DISTINCT openid))` |
| **NG+ Count** | 新游戏+次数, New Game Plus sessions | `COUNTIF(new_game_plus = TRUE)` | Source: `session_created.new_game_plus` |

---

## 2. Dimensions & Filters

### 2.1 Platform Dimension

The platform dimension is **derived**, not stored directly. It requires joining the `os` field with the `dl2_ps_plus_players` table to distinguish PSN Free from PSN Paid.

**Canonical CASE expression:**

```sql
CASE
  WHEN os IN (11, 12) AND psn_free_start_date <= <reference_date> THEN 'PSN Free'
  WHEN os IN (11, 12) THEN 'PSN Paid'
  WHEN os IN (2, 21) THEN 'Xbox'
  WHEN os = 5 THEN 'Steam'
  WHEN os NOT IN (2, 5, 11, 12, 21, 255) THEN 'Other'
END
```

**`os` code mapping:**

| `os` Value | Platform | Notes |
|---|---|---|
| 11, 12 | PlayStation | Split into PSN Free / PSN Paid via `dl2_ps_plus_players` |
| 2, 21 | Xbox | |
| 5 | Steam | |
| 255 | Aggregate/ALL | **Always exclude** from platform breakdowns |
| 0 | Flawed/fallback | Deprioritize via dedup; keep only if no real os exists for that user-day |
| Other values | Other (Epic, etc.) | |

**PSN Free reference date rules:**
- `psn_free_start_date = GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate)))` — PSN Free campaign started 2024-11-19
- For **monthly/daily metrics**: compare against `activity_date` (each day's platform may differ)
- For **event-level metrics**: compare against the event's `end_date` (classify once per event, not per day)
- For **cohort/registration metrics**: compare against `register_date`

**Platform output values:** `PSN Free`, `PSN Paid`, `Xbox`, `Steam`, `Other`, `Overall`

**Platform synonyms:**

| User may say | Maps to |
|---|---|
| PS, PlayStation, PSN, PS5 | PSN Free + PSN Paid (both) |
| PSN Free, PS Plus, PS+ free | PSN Free |
| PSN Paid, PS bought, PS purchased | PSN Paid |
| Xbox, XB, XSX | Xbox |
| Steam, PC | Steam |
| Epic, other platforms | Other |
| All platforms, overall, total, 全平台, 总计 | Overall |

### 2.2 Time Dimensions

| Granularity | Synonyms | Implementation |
|---|---|---|
| Daily | 每日, daily, per day | `dtstatdate` or `DATE(timestamp)` |
| Monthly | 每月, monthly, per month | `DATE_TRUNC(dtstatdate, MONTH)` or `FORMAT_DATE('%Y-%m', dtstatdate)` |
| Event period | 活动期, event window, 赛季 | Custom date ranges (see Event Calendar below) |
| Lifetime | 累计, lifetime, 生涯, all-time | From `register_date` to analysis `end_date` |

### 2.3 Quest Progression Dimension

Derived by joining `quests.quest_id` → `dim_quest_objective_info.quest_id`, then reading `MAX(quest_order)`.

| Stage | quest_order Threshold | Synonyms |
|---|---|---|
| Prolog | >= 1 (quest 1-3) | 序章, prologue |
| Oldtown | >= 4 (quest 4-10) | 旧城, old town |
| Citycenter | >= 11 (quest 11-20) | 市中心, city center |
| Finished | >= 21 | 完成, completed, finished |

**Extended progression (with NG+):**

| Stage | Rule | Priority |
|---|---|---|
| NG+ >3 | `ngp_cnt > 3` | Highest — overrides quest_order |
| NG+ <=3 | `ngp_cnt > 0 AND ngp_cnt <= 3` | |
| Finished No NG+ | `max_quest_order >= 21 AND ngp_cnt = 0` | |
| Citycenter | `max_quest_order >= 11` | |
| Oldtown | `max_quest_order >= 4` | |
| Prolog | `max_quest_order >= 1` | |
| Null | No quest data | Lowest |

### 2.4 Playtime Tier Dimension

Based on cumulative `SUM(online_time)` in seconds within the analysis window. **You MUST use these exact bucket labels** (do NOT invent labels like `<= 2h` or `2 < x <= 20h`):

| Bucket Label | Range |
|---|---|
| `01. Less than 2hrs` | <= 7,200s |
| `02. Less than 20hrs` | <= 72,000s |
| `03. Less than 50hrs` | <= 180,000s |
| `04. Less than 100hrs` | <= 360,000s |
| `05. More than 100hrs` | > 360,000s |

**Per-platform playtime (IMPORTANT):** When analyzing playtime "by platform", calculate cumulative playtime **per user-platform pair**, NOT total playtime across all platforms. Each user's playtime on each platform is bucketed independently. Do NOT use `SUM(...) OVER (PARTITION BY openid)` — this sums across ALL platforms and assigns the wrong bucket.

Correct approach: (1) derive platform per day using `dtstatdate` for PSN Free check, (2) `GROUP BY openid, platform` to get per-user-platform totals, (3) bucket each pair independently. A user's platform can change across days (PSN Paid → PSN Free after `psn_free_start_date`), so the daily step is essential.

### 2.5 DLP (DL Points) Payment Tier Dimension

| Tier | Range (USD) |
|---|---|
| No Topup | 0 |
| Tier1 | > 0 and <= 5 |
| Tier2 | > 5 and <= 20 |
| Tier3 | > 20 and <= 50 |
| Tier4 | > 50 |

Topup source varies by context: **period-based** (topup within analysis window), **30-day lookback** (see rule below), or **cumulative** (lifetime topup, used for new-user distribution with labels `1. Less than $5`, `2. Less than $20`, `3. Less than $50`, `4. More than $50`).

**"30-day DLP tier" lookback rule:** When the question mentions "30-day DLP tier" or "30-day payment tier," compute each user's topup over the 30-day window ending at the analysis `end_date`: `WHERE dtstatdate BETWEEN DATE_SUB(end_date, INTERVAL 29 DAY) AND end_date`. Do NOT use only the analysis period's topup — the 30-day window may extend before `start_date`.

---

## 3. User Segmentation Rules

### 3.1 Activity Layer (DWM-based)

When the question asks for "activity layers" or "activity-layer metrics", use the **engagement-based** segmentation below. Use DWM snapshot at `end_date` and apply rules in priority order (check PSN Free first):

| Segment | Rule | SQL |
|---|---|---|
| free | PSN Free user | `psn_free_start_date <= end_date` (join `dl2_ps_plus_players`) |
| new | Low cumulative engagement | `total_login_days <= 7` |
| regular | Moderate engagement | `total_login_days` between 8 and 30 |
| core | High engagement | `total_login_days > 30` |

**Alternative (recency-based):** Only use when the question explicitly mentions "New/Retained/Returned" segments. Uses DWM snapshot **one day before** the analysis period start.

| Segment | Rule |
|---|---|
| New | Not found in DWM, or `register_date >= period start_date` |
| Retained | Found in DWM with `login_days_last_30d > 0` |
| Returned | Found in DWM with `login_days_last_30d = 0` |

### 3.2 Winback / Recency Segments (golden query Q6 / benchmark Q27-29)

Classified using `last_active_date` derived from cbitmap at the DWM snapshot **one day before event start**.

| Segment | Synonyms | Rule |
|---|---|---|
| recent registrants | 新注册用户 | `register_date` within 7 days before `start_date` or during the period |
| regular existing players | 常规老玩家 | `last_active_date` within 14 days before `start_date` (excluding recent registrants) |
| winbackA | 回流A, Win-back A | Last active 2 weeks to 6 months before `start_date` |
| winbackB | 回流B, Win-back B | Last active 6 months to 1 year before `start_date` |
| winbackC | 回流C, Win-back C | Last active more than 1 year before `start_date` |

---

## 4. Join Relationships

### 4.1 User Key Alignment

All tables share a common user identifier under different column names:

| Table | User Column |
|---|---|
| `dwd_dl2_player_active_d` | `openid` |
| `dwm_dl2_full_register_and_active_d_nologinchannel` | `openid` |
| `dl2_ps_plus_players` | `userId` |
| `quests` | `user` |
| `session_created` | `user` |
| `ods_dl2_igc_d` | `user` |
| `dim_quest_objective_info` | (dimension table — no user key) |

### 4.2 Common Joins

All joins go through the user key (see §4.1). Key patterns:
- **Platform classification:** `LEFT JOIN dl2_ps_plus_players ON openid = userId` → derive `psn_free_start_date = GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate)))`, then use CASE on `os` + `psn_free_start_date`
- **Payments:** `LEFT JOIN ods_dl2_igc_d ON openid = user`
- **Quest progression:** `quests JOIN dim_quest_objective_info ON quest_id = quest_id`
- **NG+:** `session_created` joined on `user`

---

## 5. Standard Filters & Dedup Rules

### 5.1 DWD Filters

| Filter | Purpose |
|---|---|
| `os != 255` | Exclude aggregate/ALL platform row |
| `os = 0` dedup | Keep `os = 0` row only if no non-zero `os` exists for the same `(openid, dtstatdate)`. Use `QUALIFY` window: `MAX(CASE WHEN os != 0 THEN 1 ELSE 0 END) OVER (PARTITION BY activity_date, openid) = 0` |

### 5.2 DWM Filters

| Filter | Purpose |
|---|---|
| `os != 255` | Exclude aggregate row |
| `lang_type = '255'` | Select aggregate language slice |
| `user_type = '255'` | Select aggregate user-type slice |
| `os = 0` dedup | `ROW_NUMBER() OVER (PARTITION BY openid ORDER BY CASE WHEN os = 0 THEN 1 ELSE 0 END ASC, register_date ASC) = 1` |
| `dtstatdate = <snapshot_date>` | Choose the correct snapshot — see rules below |

**DWM snapshot date selection rules:**

The DWM table stores daily snapshots. The `dtstatdate` you choose determines which users and registration dates are visible. Choosing the wrong snapshot date can cause missing users.

| Analysis Type | Snapshot Date Rule | Example |
|---|---|---|
| **Cohort / new-user analysis** | Use `end_date` of the analysis window. This ensures all users who registered within `[start_date, end_date]` appear in the snapshot. | Q: "new users from Nov 19 to Dec 9" → `dtstatdate = DATE '2024-12-09'` |
| **Retention analysis** | Same as cohort: use `end_date` of the **registration** window, NOT the retention observation window. Users must exist in the snapshot to form the cohort. | Q: "D1–D30 retention for users registered Nov 19 to Dec 1" → `dtstatdate >= DATE '2024-12-01'` |
| **Segment classification (pre-period)** | Use snapshot **one day before** the analysis period start. | Q: "segment users before the Dec 10 event" → `dtstatdate = DATE '2024-12-09'` |
| **Current-state query** | Use the most recent available snapshot date. | |

**Important:** The snapshot must be >= the last registration date you want to include. If you use a snapshot before `end_date`, users who registered between the snapshot date and `end_date` will be missing.

### 5.3 Payment Filters

| Filter | Purpose |
|---|---|
| `category = 'DL Points'` | Isolate real-money top-up transactions (exclude bundles/vc) |
| `topup_usd > 0` | Only count positive topup amounts |

### 5.4 Quest Filters

| Filter | Purpose |
|---|---|
| `category = 'Main'` | Main-story quests only (not `side` or `facility`) |

---

## 6. Event Calendar

These named events are referenced frequently in benchmark questions.

| Event Name | Start Date | End Date | Type |
|---|---|---|---|
| Anniversary 2024 | 2024-02-22 | 2024-03-14 | major |
| Summer Tower Raid Update 2024 | 2024-06-27 | 2024-07-18 | major |
| PayDay Crossover 2024 | 2024-10-30 | 2024-11-05 | crossover |
| Halloween 2024 | 2024-11-06 | 2024-11-25 | major |
| PS+ Campaign (free-play) | 2024-11-19 | 2025-07-15 | campaign |
| Non-event period (Winter gap) | 2024-11-21 | 2024-12-09 | non-event |
| Winter Tales 2024 | 2024-12-10 | 2025-01-02 | major |
| Anniversary 2025 - Phase I | 2025-02-06 | 2025-02-19 | major |
| Anniversary 2025 - Phase II | 2025-02-20 | 2025-03-20 | major |
| Spring 2025 | 2025-04-15 | 2025-05-15 | major |
| UGC Fest 2025 | 2025-06-25 | 2025-07-23 | major |
| Halloween 2025 | 2025-10-30 | 2025-11-20 | major |
| Winter Tales 2025 | 2025-12-18 | 2026-01-08 | major |

When a question asks for "major gaming events" or "major events", use only events with type `major` (exclude crossover, campaign, and non-event entries). When a question asks for "all events" or names specific events, include exactly those listed.

---

## 7. Table Selection Guide

| Question Type | Primary Table | Supporting Tables |
|---|---|---|
| DAU / MAU / AU / playtime | `dwd_dl2_player_active_d` | `dl2_ps_plus_players` (platform) |
| New users / registration | `dwm_*` (snapshot at `end_date`) | `dl2_ps_plus_players` (platform) |
| Retention (Dn) | `dwd_*` (activity) + `dwm_*` (cohort registration) | `dl2_ps_plus_players` |
| Pay rate / ARPPU / revenue | `dwd_*` (active base) + `ods_dl2_igc_d` (payments) | `dl2_ps_plus_players` |
| Quest progression | `quests` + `dim_quest_objective_info` | `dwd_*` (active filter), `dwm_*` (reg date) |
| NG+ analysis | `session_created` | `dwd_*` (active filter) |
| Segment/winback classification | `dwm_*` (cbitmap, register_date) | `dwd_*` (activity), `dl2_ps_plus_players` |
| Activity layer / DLP tier | `dwm_*` + `ods_dl2_igc_d` | `dwd_*` |
| Multi-event comparison | `dwd_*` with events CTE | `dl2_ps_plus_players`, `ods_dl2_igc_d` |

**DWD vs DWM decision:**
- **DWD** (daily activity facts): Preferred for DAU/MAU, playtime, long-range activity. Lower scan cost (~4 GB). No `os=0` pollution.
- **DWM** (daily snapshot): Use when you need `register_date`, `cbitmap` (retention bitmap), `total_login_days`, or segment classification. Higher scan cost (~17 GB per snapshot). Has `os=0` contamination (~27% of users) requiring dedup.

---

## 8. Date Format Conventions

| Field | Format | Conversion |
|---|---|---|
| `dwd_*.dtstatdate` | `DATE` | Direct use |
| `dwm_*.dtstatdate` | `DATE` | Direct use |
| `dwm_*.register_date` | `INT64` (YYYYMMDD) | `PARSE_DATE('%Y%m%d', CAST(register_date AS STRING))` |
| `ods_*.dtstatdate` | `DATE` | Direct use |
| `quests.timestamp` | `TIMESTAMP` | `DATE(timestamp)` for date-level filters |
| `session_created.timestamp` | `TIMESTAMP` | `DATE(timestamp)` for date-level filters |
| `dl2_ps_plus_players.purchaseDate` | `TIMESTAMP` | `DATE(purchaseDate)` for date-level use |

---

## 9. Output Conventions

- **Platform sort order:** PSN Free → PSN Paid → Xbox → Steam → Other → Overall
- **Progression sort order:** Prolog → Oldtown → Citycenter → Finished (or extended: Null → Prolog → ... → NG+ >3)
- **Segment sort order:** recent registrants → regular existing → winbackA → winbackB → winbackC
- **Zero-fill for time-series by platform:** When the question asks for metrics "by platform" over a time range, output a row for every (period, platform) combination — even if the value is zero. Use a `CROSS JOIN` between the date spine and platform list, then `LEFT JOIN` the aggregated data and `COALESCE(..., 0)`. This ensures PSN Free shows `0` for months before November 2024, and any platform with no activity in a given period still appears.
- **Use `SAFE_DIVIDE`** for all ratio calculations to avoid division-by-zero errors
- **Multi-platform users:** Users active on multiple platforms may appear in multiple platform buckets; `Overall`/`Total` column should deduplicate with `COUNT(DISTINCT openid)` across all platforms
- **Overall row:** Commonly appended via `UNION ALL` with platform set to `'Overall'`, or via `GROUPING SETS`

**Column alias conventions:**
- **Platform columns:** Use bare platform name as alias: `PSN_Free`, `PSN_Paid`, `Xbox`, `Steam`, `Other`, `Overall`. Do NOT append metric suffixes (`_dau`, `_mau`).
- **Date columns:** `activity_date` (daily), `activity_month` (monthly, via `FORMAT_DATE('%Y-%m', dtstatdate)`), `registration_date` (new users). Do NOT output raw `dtstatdate`. For monthly, use `FORMAT_DATE` (produces `2024-01`), not `DATE_TRUNC` (produces `2024-01-01`).

**Granularity rule:** When the question says "daily" (e.g., "daily new user registration count"), output one row per calendar date — do NOT aggregate to monthly. When the question says "monthly" (e.g., "monthly active users"), aggregate to `YYYY-MM`. If the question says "one row per date per platform," zero-fill the full date range × platform list using `GENERATE_DATE_ARRAY` + `CROSS JOIN`.

**Numeric value format rule:** Always return raw numeric values. Do NOT add currency symbols (`$`), percent signs (`%`), or other formatting to numeric columns. Use `FLOAT64` or `INT64` types, not formatted strings. For example, output `0.1277` instead of `12.77%`, and `25.32` instead of `$25.32`.

**Engagement/monetization pivot report format:** When the question asks for engagement and monetization metrics as a two-column pivot table (metric name + value), use the following conventions:

1. **Metric naming:** Use `{segment}_{metric}` snake_case format. Examples: `active_players`, `free_players`, `core_pay_rate`, `tier1_arppu`, `no_topup_players_ratio`.

2. **Standard metric set per segment:** For each segment (overall, each activity layer, each DLP tier), output all of these metrics:
   - `{seg}_players` — active user count
   - `{seg}_players_ratio` — fraction of total active users
   - `{seg}_payers` — payer count (users with topup in the period)
   - `{seg}_payers_ratio` — fraction of total payers (not same as pay rate)
   - `{seg}_usd` — total revenue (USD)
   - `{seg}_usd_ratio` — fraction of total revenue
   - `{seg}_pay_rate` — payers / active users in that segment
   - `{seg}_arppu` — revenue / payers in that segment

3. **New registrations:** Also include `new_register_players`, `new_register_players_ratio`, `new_register_payers`, `new_register_payers_ratio`, `new_register_usd`, `new_register_usd_ratio`, `new_register_pay_rate`, `new_register_arppu` — users whose `register_date` falls within the analysis period.

4. **Ordering:** overall metrics first, then activity-layer metrics (free → new → regular → core), then DLP-tier metrics (No Topup → Tier1 → Tier2 → Tier3 → Tier4). Within each segment: players → ratio → payers → payer_ratio → usd → usd_ratio → pay_rate → arppu.

---

## 10. Known Data Caveats

| Issue | Impact | Mitigation |
|---|---|---|
| DWM `os=0` contamination | ~27% of DWM users have `os=0` (fallback). Creates phantom multi-platform records. | Dedup via `ROW_NUMBER` preferring non-zero `os`. |
| Payment table not platformized | `ods_dl2_igc_d` has no `os`/platform field. ARPPU by platform is overstated for multi-platform users. | Join payer revenue by `(openid)` only; acknowledge platform ARPPU is approximate. |
| PSN Free look-ahead bias | Using a future `end_date` for PSN Free classification applies retroactively to earlier months. | For monthly analysis, tag PSN Free per `activity_date`; for event analysis, tag per `event end_date`. |
| DWM cbitmap depth limit | cbitmap covers 180 days from snapshot. For snapshots > 6 months from the query window, early months may undercount. | Use DWD for long-range (> 6 month) activity queries. |
| `timePlayed_v2` quality | Has NULL ranges, sentinel values, and extreme outliers in `quests` and `session_created`. | Use `dwd_*.online_time` for playtime, not `timePlayed_v2`. |
| DWM total_online_time undercount | Snapshot delta approach systematically undercounts monthly playtime. | Use `SUM(dwd.online_time)` for playtime aggregation. |

---

## 11. Synonym Reference (Question Interpretation)

| User May Ask (ZH) | User May Ask (EN) | Metric/Concept |
|---|---|---|
| 日活, 日活跃 | DAU, daily active | DAU |
| 月活, 月活跃 | MAU, monthly active | MAU |
| 新增, 新注册 | new users, registrations | New Users |
| 留存, 留存率, D7留存 | retention, D7 retention | Dn Retention Rate |
| 付费率 | pay rate, conversion rate | Pay Rate |
| ARPPU, 付费用户均收入 | ARPPU, revenue per payer | ARPPU |
| 充值, 收入, 营收 | revenue, topup, income | Revenue |
| 时长, 游戏时长, 在线时长 | playtime, online time, session time | Playtime |
| 活动期, 赛季 | event period, season | Event Calendar lookup |
| 进度, 主线进度, 任务进度 | progression, quest progress, story progress | Quest Progression |
| 回流, 回归 | winback, return, lapsed | Winback Segments |
| 新游戏+, NG+ | new game plus, NG+ | NG+ Count |
| 平台, 渠道 | platform, channel | Platform Dimension |
| 总计, 全部, 整体 | total, overall, all | Overall (deduplicated) |
| 付费层级, 充值分层 | payment tier, DLP tier | DLP Payment Tier |
| 活跃层 | activity layer | Activity Layer Segment |
