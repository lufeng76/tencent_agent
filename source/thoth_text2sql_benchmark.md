# Thoth Text2SQL Benchmark


### 分类标签表

| # | 问题摘要 | 基础指标 | 用户分群 | 时间维度 | 平台维度 |
|---|---|:---:|:---:|:---:|:---:|
| **Q01** | PSN Free 用户每日新增 + D1~D30 留存率 | 新增/留存 | | 活动/指定周期 | PSN Free |
| **Q02** | 各平台每日新增用户数（2024-01 ~ 2026-01） | 新增 | | 长期 | All |
| **Q03** | 各平台每日活跃用户数 DAU（2024-01 ~ 2026-01） | 活跃 | | 长期 | All |
| **Q04** | 各平台月活用户数 MAU（2024-01 ~ 2025-10） | 活跃 | | 长期 | All |
| **Q05** | PS+ 期间活跃用户主线累计进度分布 | 活跃 | 游戏进度(quest, lifetime) | 活动/指定周期 | All |
| **Q06** | 各平台月度游戏时长（2024-01 ~ 2025-10） | 时长 | | 长期 | All |
| **Q07** | 各平台月活用户数 MAU（2024-01 ~ 2025-12） | 活跃 | | 长期 | All |
| **Q08** | 各平台月度付费率（2024-01 ~ 2025-12） | 付费率 | | 长期 | All |
| **Q09** | 各平台月度 ARPPU（2024-01 ~ 2025-12） | ARPPU | | 长期 | All |
| **Q10** | 各赛季活动各平台活跃用户分布 | 活跃 | | 多周期 | All |
| **Q11** | 各赛季活动各平台付费率分布 | 付费率 | | 多周期 | All |
| **Q12** | 各赛季活动各平台 ARPPU 对比 | ARPPU | | 多周期 | All |
| **Q13** | PS+ 期间各平台活跃用户按累计进度分布 | 活跃 | 游戏进度(含NG+, 活动期内) | 活动/指定周期 | All |
| **Q14** | PS+ 期间各平台各进度段付费率 | 付费率 | 游戏进度(含NG+, 活动期内) | 活动/指定周期 | All |
| **Q15** | PS+ 期间各平台各进度段 ARPPU | ARPPU | 游戏进度(含NG+, 活动期内) | 活动/指定周期 | All |
| **Q16** | PS+ 期间各平台活跃用户按累计游戏时长分布 | 活跃/时长 | | 活动/指定周期 | All |
| **Q17** | PS+ 期间各平台各时长段付费率 | 付费率 | 时长分层 | 活动/指定周期 | All |
| **Q18** | PS+ 期间各平台各时长段 ARPPU | ARPPU | 时长分层 | 活动/指定周期 | All |
| **Q19** | PS+ 期间各平台用户累计充值金额分布 | 付费 | 付费分层 新用户(活动期注册) | 活动/指定周期 | All |
| **Q20** | 各平台每日新增用户数（2024-06 ~ 2024-12） | 新增 | | 活动/指定周期 | All |
| **Q21** | 各平台每日活跃用户数 DAU（2024-06 ~ 2024-12） | 活跃 | | 活动/指定周期 | All |
| **Q22** | 各平台用户按游戏进度阶段分布（2024-11-19 ~ 2024-12-18） | 活跃 | 游戏进度(含NG+, lifetime) | 活动/指定周期 | All |
| **Q23** | 各平台每日新增用户多日留存率（2024-11-19 ~ 2024-12-31） | 新增/留存 | | 活动/指定周期 | All |
| **Q24** | 各平台每日活跃用户数 + 付费率 + ARPPU（2024-11-19 ~ 2024-12-31） | 活跃/付费率/ARPPU | | 活动/指定周期 | All |
| **Q25** | PayDay Crossover vs Winter Tales 2024 活跃/付费率/ARPPU（含 Tier 分层） | 活跃/付费率/ARPPU | Tier分层 | 多周期 | All |
| **Q26** | 非活动期各活跃层 × 30日DLP层 活跃/新增/付费率/ARPPU | 活跃/新增/付费率/ARPPU | 活跃层/DLP | 活动/指定周期 | — |
| **Q27** | Winter Tales 2024 各 segment × 平台 独立用户数 + 在线时长 | 活跃/时长 | Segment | 活动/指定周期 | Xbox/Steam/PSN Free/PSN Paid |
| **Q28** | Winter Tales 2024 各 segment + 平台 D1/D3/D7 留存率 | 留存 | Segment | 活动/指定周期 | Xbox/Steam/PSN Free/PSN Paid |
| **Q29** | 各 segment + 平台 D1/D3/D7 留存率（2024-10-30 ~ 2024-11-20） | 留存 | Segment | 活动/指定周期 | Xbox/Steam/PSN Free/PSN Paid |
| **Q30** | 3个赛季活动期 DL2 独立用户数（Summer/Feb/Halloween） | 活跃 | | 多周期 | All |





---



## #1

**File Name**: 1 PSN 留存.xlsx

**Date**: 2/19/26

**Sheet Name**: 工作表1

**Module Number**: 1

### question_standard

What are the daily new user registrations and their retention rates (D1 through D30) for PSN Free users from November 19, 2024 to December 1, 2024? Output one row per registration date, with separate columns for new_registrations and D1 through D30 retention rates.


### sql_standard

```sql
WITH params AS (
  SELECT
    DATE '2024-11-19' AS start_date,
    DATE '2024-12-01' AS end_date
),
psn_free_users AS (
  SELECT
    userId AS openid,
    GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate))) AS psn_free_start_date
  FROM `loyal-polymer-136423.mongo_data_prod.dl2_ps_plus_players`
  GROUP BY 1
),
dwm_user_snapshot AS (
  SELECT
    PARSE_DATE('%Y%m%d', CAST(a.register_date AS STRING)) AS register_dt,
    a.openid,
    a.os
  FROM `techland-tencent.dl2.dwm_dl2_full_register_and_active_d_nologinchannel` a
  CROSS JOIN params p
  WHERE a.dtstatdate = p.end_date
    AND a.os != 255
    AND a.lang_type = '255'
    AND a.user_type = '255'
    AND PARSE_DATE('%Y%m%d', CAST(a.register_date AS STRING)) BETWEEN p.start_date AND p.end_date
  QUALIFY ROW_NUMBER() OVER (
    PARTITION BY a.openid
    ORDER BY CASE WHEN a.os = 0 THEN 1 ELSE 0 END ASC, a.register_date ASC
  ) = 1
),
cohort AS (
  SELECT DISTINCT
    a.register_dt,
    a.openid
  FROM dwm_user_snapshot a
  JOIN psn_free_users b
    ON a.openid = b.openid
   AND b.psn_free_start_date <= a.register_dt
  WHERE a.os IN (11, 12)
),
dwd_active AS (
  SELECT DISTINCT
    dtstatdate AS activity_date,
    openid
  FROM `techland-tencent.dl2.dwd_dl2_player_active_d`
  CROSS JOIN params p
  WHERE dtstatdate BETWEEN p.start_date AND DATE_ADD(p.end_date, INTERVAL 30 DAY)
    AND os != 255
),
retention_flag AS (
  SELECT
    c.register_dt,
    c.openid,
    MAX(IF(a.activity_date = DATE_ADD(c.register_dt, INTERVAL 1 DAY), 1, 0)) AS retained_d1,
    MAX(IF(a.activity_date = DATE_ADD(c.register_dt, INTERVAL 2 DAY), 1, 0)) AS retained_d2,
    MAX(IF(a.activity_date = DATE_ADD(c.register_dt, INTERVAL 3 DAY), 1, 0)) AS retained_d3,
    MAX(IF(a.activity_date = DATE_ADD(c.register_dt, INTERVAL 4 DAY), 1, 0)) AS retained_d4,
    MAX(IF(a.activity_date = DATE_ADD(c.register_dt, INTERVAL 5 DAY), 1, 0)) AS retained_d5,
    MAX(IF(a.activity_date = DATE_ADD(c.register_dt, INTERVAL 6 DAY), 1, 0)) AS retained_d6,
    MAX(IF(a.activity_date = DATE_ADD(c.register_dt, INTERVAL 7 DAY), 1, 0)) AS retained_d7,
    MAX(IF(a.activity_date = DATE_ADD(c.register_dt, INTERVAL 8 DAY), 1, 0)) AS retained_d8,
    MAX(IF(a.activity_date = DATE_ADD(c.register_dt, INTERVAL 9 DAY), 1, 0)) AS retained_d9,
    MAX(IF(a.activity_date = DATE_ADD(c.register_dt, INTERVAL 10 DAY), 1, 0)) AS retained_d10,
    MAX(IF(a.activity_date = DATE_ADD(c.register_dt, INTERVAL 11 DAY), 1, 0)) AS retained_d11,
    MAX(IF(a.activity_date = DATE_ADD(c.register_dt, INTERVAL 12 DAY), 1, 0)) AS retained_d12,
    MAX(IF(a.activity_date = DATE_ADD(c.register_dt, INTERVAL 13 DAY), 1, 0)) AS retained_d13,
    MAX(IF(a.activity_date = DATE_ADD(c.register_dt, INTERVAL 14 DAY), 1, 0)) AS retained_d14,
    MAX(IF(a.activity_date = DATE_ADD(c.register_dt, INTERVAL 15 DAY), 1, 0)) AS retained_d15,
    MAX(IF(a.activity_date = DATE_ADD(c.register_dt, INTERVAL 16 DAY), 1, 0)) AS retained_d16,
    MAX(IF(a.activity_date = DATE_ADD(c.register_dt, INTERVAL 17 DAY), 1, 0)) AS retained_d17,
    MAX(IF(a.activity_date = DATE_ADD(c.register_dt, INTERVAL 18 DAY), 1, 0)) AS retained_d18,
    MAX(IF(a.activity_date = DATE_ADD(c.register_dt, INTERVAL 19 DAY), 1, 0)) AS retained_d19,
    MAX(IF(a.activity_date = DATE_ADD(c.register_dt, INTERVAL 20 DAY), 1, 0)) AS retained_d20,
    MAX(IF(a.activity_date = DATE_ADD(c.register_dt, INTERVAL 21 DAY), 1, 0)) AS retained_d21,
    MAX(IF(a.activity_date = DATE_ADD(c.register_dt, INTERVAL 22 DAY), 1, 0)) AS retained_d22,
    MAX(IF(a.activity_date = DATE_ADD(c.register_dt, INTERVAL 23 DAY), 1, 0)) AS retained_d23,
    MAX(IF(a.activity_date = DATE_ADD(c.register_dt, INTERVAL 24 DAY), 1, 0)) AS retained_d24,
    MAX(IF(a.activity_date = DATE_ADD(c.register_dt, INTERVAL 25 DAY), 1, 0)) AS retained_d25,
    MAX(IF(a.activity_date = DATE_ADD(c.register_dt, INTERVAL 26 DAY), 1, 0)) AS retained_d26,
    MAX(IF(a.activity_date = DATE_ADD(c.register_dt, INTERVAL 27 DAY), 1, 0)) AS retained_d27,
    MAX(IF(a.activity_date = DATE_ADD(c.register_dt, INTERVAL 28 DAY), 1, 0)) AS retained_d28,
    MAX(IF(a.activity_date = DATE_ADD(c.register_dt, INTERVAL 29 DAY), 1, 0)) AS retained_d29,
    MAX(IF(a.activity_date = DATE_ADD(c.register_dt, INTERVAL 30 DAY), 1, 0)) AS retained_d30
  FROM cohort c
  LEFT JOIN dwd_active a
    ON c.openid = a.openid
   AND a.activity_date BETWEEN DATE_ADD(c.register_dt, INTERVAL 1 DAY)
                           AND DATE_ADD(c.register_dt, INTERVAL 30 DAY)
  GROUP BY c.register_dt, c.openid
)
SELECT
  register_dt AS register_date,
  COUNT(DISTINCT openid) AS new_registrations,
  SAFE_DIVIDE(SUM(retained_d1), COUNT(DISTINCT openid)) AS d1_retention_rate,
  SAFE_DIVIDE(SUM(retained_d2), COUNT(DISTINCT openid)) AS d2_retention_rate,
  SAFE_DIVIDE(SUM(retained_d3), COUNT(DISTINCT openid)) AS d3_retention_rate,
  SAFE_DIVIDE(SUM(retained_d4), COUNT(DISTINCT openid)) AS d4_retention_rate,
  SAFE_DIVIDE(SUM(retained_d5), COUNT(DISTINCT openid)) AS d5_retention_rate,
  SAFE_DIVIDE(SUM(retained_d6), COUNT(DISTINCT openid)) AS d6_retention_rate,
  SAFE_DIVIDE(SUM(retained_d7), COUNT(DISTINCT openid)) AS d7_retention_rate,
  SAFE_DIVIDE(SUM(retained_d8), COUNT(DISTINCT openid)) AS d8_retention_rate,
  SAFE_DIVIDE(SUM(retained_d9), COUNT(DISTINCT openid)) AS d9_retention_rate,
  SAFE_DIVIDE(SUM(retained_d10), COUNT(DISTINCT openid)) AS d10_retention_rate,
  SAFE_DIVIDE(SUM(retained_d11), COUNT(DISTINCT openid)) AS d11_retention_rate,
  SAFE_DIVIDE(SUM(retained_d12), COUNT(DISTINCT openid)) AS d12_retention_rate,
  SAFE_DIVIDE(SUM(retained_d13), COUNT(DISTINCT openid)) AS d13_retention_rate,
  SAFE_DIVIDE(SUM(retained_d14), COUNT(DISTINCT openid)) AS d14_retention_rate,
  SAFE_DIVIDE(SUM(retained_d15), COUNT(DISTINCT openid)) AS d15_retention_rate,
  SAFE_DIVIDE(SUM(retained_d16), COUNT(DISTINCT openid)) AS d16_retention_rate,
  SAFE_DIVIDE(SUM(retained_d17), COUNT(DISTINCT openid)) AS d17_retention_rate,
  SAFE_DIVIDE(SUM(retained_d18), COUNT(DISTINCT openid)) AS d18_retention_rate,
  SAFE_DIVIDE(SUM(retained_d19), COUNT(DISTINCT openid)) AS d19_retention_rate,
  SAFE_DIVIDE(SUM(retained_d20), COUNT(DISTINCT openid)) AS d20_retention_rate,
  SAFE_DIVIDE(SUM(retained_d21), COUNT(DISTINCT openid)) AS d21_retention_rate,
  SAFE_DIVIDE(SUM(retained_d22), COUNT(DISTINCT openid)) AS d22_retention_rate,
  SAFE_DIVIDE(SUM(retained_d23), COUNT(DISTINCT openid)) AS d23_retention_rate,
  SAFE_DIVIDE(SUM(retained_d24), COUNT(DISTINCT openid)) AS d24_retention_rate,
  SAFE_DIVIDE(SUM(retained_d25), COUNT(DISTINCT openid)) AS d25_retention_rate,
  SAFE_DIVIDE(SUM(retained_d26), COUNT(DISTINCT openid)) AS d26_retention_rate,
  SAFE_DIVIDE(SUM(retained_d27), COUNT(DISTINCT openid)) AS d27_retention_rate,
  SAFE_DIVIDE(SUM(retained_d28), COUNT(DISTINCT openid)) AS d28_retention_rate,
  SAFE_DIVIDE(SUM(retained_d29), COUNT(DISTINCT openid)) AS d29_retention_rate,
  SAFE_DIVIDE(SUM(retained_d30), COUNT(DISTINCT openid)) AS d30_retention_rate
FROM retention_flag
GROUP BY register_date
ORDER BY register_date
LIMIT 200;
```

---

## #2

**File Name**: 2 PSN Full Review Analysis.xlsx

**Date**: 2/19/26

**Sheet Name**: DL2 Key KPIs

**Module Number**: 1

### question_standard

How many new users registered daily by platform (PSN Free, PSN Paid, Xbox, Steam, and Other platforms) from January 1, 2024 to January 24, 2026? Output one row per date, with separate columns for PSN Free, PSN Paid, Xbox, Steam, Other, and overall.


### sql_standard

```sql
WITH params AS (
  SELECT
    DATE '2024-01-01' AS start_date,
    DATE '2026-01-24' AS end_date
),
psn_free_users AS (
  SELECT
    userId AS openid,
    GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate))) AS psn_free_start_date
  FROM `loyal-polymer-136423.mongo_data_prod.dl2_ps_plus_players`
  GROUP BY 1
),
dwm_user_snapshot AS (
  SELECT
    PARSE_DATE('%Y%m%d', CAST(t.register_date AS STRING)) AS registration_date,
    t.openid,
    t.os
  FROM `techland-tencent.dl2.dwm_dl2_full_register_and_active_d_nologinchannel` t
  CROSS JOIN params p
  WHERE t.dtstatdate = p.end_date
    AND t.os != 255
    AND t.lang_type = '255'
    AND t.user_type = '255'
    AND t.register_date BETWEEN 20240101 AND 20260124
  QUALIFY ROW_NUMBER() OVER (
    PARTITION BY t.openid
    ORDER BY CASE WHEN t.os = 0 THEN 1 ELSE 0 END ASC, t.register_date ASC
  ) = 1
)
SELECT
  t.registration_date,
  COUNT(DISTINCT IF(t.os IN (11, 12) AND f.psn_free_start_date <= t.registration_date, t.openid, NULL)) AS PSN_Free,
  COUNT(DISTINCT IF(t.os IN (11, 12) AND (f.psn_free_start_date IS NULL OR f.psn_free_start_date > t.registration_date), t.openid, NULL)) AS PSN_Paid,
  COUNT(DISTINCT IF(t.os IN (2, 21), t.openid, NULL)) AS Xbox,
  COUNT(DISTINCT IF(t.os = 5, t.openid, NULL)) AS Steam,
  COUNT(DISTINCT IF(t.os NOT IN (2, 5, 11, 12, 21, 255), t.openid, NULL)) AS Other,
  COUNT(DISTINCT t.openid) AS overall
FROM dwm_user_snapshot t
LEFT JOIN psn_free_users f
  ON t.openid = f.openid
GROUP BY t.registration_date
ORDER BY t.registration_date
```

---

## #3

**File Name**: 2 PSN Full Review Analysis.xlsx

**Date**: 2/19/26

**Sheet Name**: DL2 Key KPIs

**Module Number**: 2

### question_standard

What is the daily active user (DAU) count by platform (PSN Free, PSN Paid, Xbox, Steam, Other) from January 1, 2024 to January 24, 2026? Output one row per date, with separate columns for PSN Free, PSN Paid, Xbox, Steam, Other, and overall.


### sql_standard

```sql
WITH params AS (
  SELECT
    DATE '2024-01-01' AS start_date,
    DATE '2026-01-24' AS end_date
),
psn_free_users AS (
  SELECT
    userId AS openid,
    GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate))) AS psn_free_start_date
  FROM `loyal-polymer-136423.mongo_data_prod.dl2_ps_plus_players`
  GROUP BY 1
),
dwd_user_day AS (
  SELECT
    dtstatdate AS activity_date,
    openid,
    os
  FROM `techland-tencent.dl2.dwd_dl2_player_active_d`
  CROSS JOIN params p
  WHERE dtstatdate BETWEEN p.start_date AND p.end_date
    AND os != 255
  GROUP BY 1, 2, 3
  QUALIFY CASE
    WHEN os = 0
      THEN MAX(CASE WHEN os != 0 THEN 1 ELSE 0 END) OVER (PARTITION BY activity_date, openid) = 0
    ELSE TRUE
  END
)
SELECT
  a.activity_date,
  COUNT(DISTINCT IF(a.os IN (11, 12) AND f.psn_free_start_date <= a.activity_date, a.openid, NULL)) AS PSN_Free,
  COUNT(DISTINCT IF(a.os IN (11, 12) AND (f.psn_free_start_date IS NULL OR f.psn_free_start_date > a.activity_date), a.openid, NULL)) AS PSN_Paid,
  COUNT(DISTINCT IF(a.os IN (2, 21), a.openid, NULL)) AS Xbox,
  COUNT(DISTINCT IF(a.os = 5, a.openid, NULL)) AS Steam,
  COUNT(DISTINCT IF(a.os NOT IN (2, 5, 11, 12, 21, 255), a.openid, NULL)) AS Other_Epic_etc,
  COUNT(DISTINCT a.openid) AS overall
FROM dwd_user_day a
LEFT JOIN psn_free_users f
  ON a.openid = f.openid
GROUP BY a.activity_date
ORDER BY a.activity_date
```

---

## #4

**File Name**: 2 PSN Full Review Analysis.xlsx

**Date**: 2/19/26

**Sheet Name**: DL2 In-Game KPIs

**Module Number**: 1

**comment**: MAU。提供两种实现方式：
- **DWD**：扫描 `dwd_dl2_player_active_d` 逐日明细，按月聚合。扫描量约 4 GB，结果更完整，推荐用于长时间范围查询。
- **DWM**：读取单快照 `dwm_dl2_full_register_and_active_d_nologinchannel`（dtstatdate=end_date）+ cbitmap 切片判断月活。扫描量约 17 GB，但对超过约 6 个月的历史数据存在 cbitmap 覆盖深度限制，早期月份（如 2024-11 steam）可能少计约 2,000 人。两种方式结果整体一致，差异 < 0.1%。

### question_standard

What is the monthly active user (MAU) count by platform (PSN Free, PSN Paid, Xbox, Steam, Other) from January 2024 to October 2025? Output one row per month, with separate columns for PSN Free, PSN Paid, Xbox, Steam, Other, and overall.

### sql_standard

```sql
WITH psn_free_users AS (
  SELECT
    userId AS openid,
    GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate))) AS psn_free_start_date
  FROM `loyal-polymer-136423.mongo_data_prod.dl2_ps_plus_players`
  GROUP BY 1
),
dwd_user_day AS (
  SELECT
    dtstatdate AS activity_date,
    FORMAT_DATE('%Y-%m', dtstatdate) AS month_label,
    openid,
    os
  FROM `techland-tencent.dl2.dwd_dl2_player_active_d`
  WHERE dtstatdate BETWEEN DATE '2024-01-01' AND DATE '2025-10-31'
    AND os != 255
  GROUP BY 1, 2, 3, 4
  QUALIFY CASE
    WHEN os = 0
      THEN MAX(CASE WHEN os != 0 THEN 1 ELSE 0 END) OVER (PARTITION BY activity_date, openid) = 0
    ELSE TRUE
  END
),
monthly_user_platform AS (
  SELECT
    a.month_label,
    a.openid,
    CASE
      WHEN a.os IN (11, 12) AND f.psn_free_start_date <= a.activity_date THEN 'PSN Free'
      WHEN a.os IN (11, 12) THEN 'PSN Paid'
      WHEN a.os IN (2, 21) THEN 'Xbox'
      WHEN a.os = 5 THEN 'Steam'
      WHEN a.os NOT IN (2, 5, 11, 12, 21, 255) THEN 'Other'
    END AS platform
  FROM dwd_user_day a
  LEFT JOIN psn_free_users f
    ON a.openid = f.openid
  WHERE CASE
      WHEN a.os IN (11, 12) AND f.psn_free_start_date <= a.activity_date THEN 'PSN Free'
      WHEN a.os IN (11, 12) THEN 'PSN Paid'
      WHEN a.os IN (2, 21) THEN 'Xbox'
      WHEN a.os = 5 THEN 'Steam'
      WHEN a.os NOT IN (2, 5, 11, 12, 21, 255) THEN 'Other'
    END IS NOT NULL
  GROUP BY 1, 2, 3
)
SELECT
  month_label,
  COUNT(DISTINCT CASE WHEN platform = 'PSN Free' THEN openid END) AS psn_free,
  COUNT(DISTINCT CASE WHEN platform = 'PSN Paid' THEN openid END) AS psn_paid,
  COUNT(DISTINCT CASE WHEN platform = 'Xbox' THEN openid END) AS xbox,
  COUNT(DISTINCT CASE WHEN platform = 'Steam' THEN openid END) AS steam,
  COUNT(DISTINCT CASE WHEN platform = 'Other' THEN openid END) AS other,
  COUNT(DISTINCT openid) AS overall
FROM monthly_user_platform
GROUP BY month_label
ORDER BY month_label
;
```

---

## #5

**File Name**: 2 PSN Full Review Analysis.xlsx

**Date**: 2/19/26

**Sheet Name**: DL2 In-Game KPIs

**Module Number**: 2

### question_standard

What is the distribution of active user counts by main-quest progression stages (Prolog quest 1-3, Oldtown quest 4-10, Citycenter quest 11+, Finished) across different platforms (PSN Free, PSN Paid, Xbox, Steam, Other and Total) for active users  during the PS+ campaign period from November 19, 2024 to July 15, 2025? Progression is measured from the player's registration date to the end of the period.


### sql_standard

```sql
WITH params AS (
  SELECT
    DATE '2024-11-19' AS start_date,
    DATE '2025-07-15' AS end_date
),
campaign_active_users AS (
  SELECT
    openid,
    os
  FROM `techland-tencent.dl2.dwd_dl2_player_active_d`
  CROSS JOIN params p
  WHERE dtstatdate BETWEEN p.start_date AND p.end_date
    AND os != 255
  GROUP BY openid, os
  QUALIFY CASE
    WHEN os = 0
      THEN MAX(CASE WHEN os != 0 THEN 1 ELSE 0 END) OVER (PARTITION BY openid) = 0
    ELSE TRUE
  END
),
user_reg AS (
  SELECT
    openid,
    MIN(PARSE_DATE('%Y%m%d', CAST(register_date AS STRING))) AS reg_date
  FROM `techland-tencent.dl2.dwm_dl2_full_register_and_active_d_nologinchannel`
  CROSS JOIN params p
  WHERE dtstatdate = p.end_date
    AND lang_type = '255'
    AND user_type = '255'
  GROUP BY openid
),
psn_free_users AS (
  SELECT
    userId AS openid,
    GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate))) AS psn_free_start_date
  FROM `loyal-polymer-136423.mongo_data_prod.dl2_ps_plus_players`
  GROUP BY 1
),
platform_tag AS (
  SELECT
    a.openid,
    r.reg_date,
    CASE
      WHEN a.os IN (11, 12) AND psn.psn_free_start_date <= p.end_date THEN 'PSN Free'
      WHEN a.os IN (11, 12) THEN 'PSN Paid'
      WHEN a.os IN (2, 21) THEN 'Xbox'
      WHEN a.os = 5 THEN 'Steam'
      WHEN a.os NOT IN (2, 5, 11, 12, 21, 255) THEN 'Other'
    END AS player_tag
  FROM campaign_active_users a
  LEFT JOIN user_reg r
    ON a.openid = r.openid
  LEFT JOIN psn_free_users psn
    ON a.openid = psn.openid
  CROSS JOIN params p
  WHERE r.reg_date IS NOT NULL
),
quest_info AS (
  SELECT
    u.openid,
    MAX(d.quest_order) AS max_quest_order
  FROM platform_tag u
  CROSS JOIN params p
  LEFT JOIN `loyal-polymer-136423.telemetry_dl2_prod.quests` t
    ON t.user = u.openid
   AND t.category = 'Main'
   AND DATE(t.timestamp) BETWEEN u.reg_date AND p.end_date
  LEFT JOIN `techland-tencent.dl2.dim_quest_objective_info` d
    ON t.quest_id = d.quest_id
  GROUP BY u.openid
),
segmented AS (
  SELECT
    p.openid,
    p.player_tag,
    CASE
      WHEN q.max_quest_order >= 21 THEN '4 Finished'
      WHEN q.max_quest_order >= 11 THEN '3 Citycenter (quest 11+)'
      WHEN q.max_quest_order >= 4 THEN '2 Oldtown (quest 4-10)'
      WHEN q.max_quest_order >= 1 THEN '1 Prolog (quest 1-3)'
    END AS progression_segment
  FROM platform_tag p
  LEFT JOIN quest_info q
    ON p.openid = q.openid
)
SELECT
  progression_segment,
  COUNT(DISTINCT IF(player_tag = 'PSN Free', openid, NULL)) AS psn_free,
  COUNT(DISTINCT IF(player_tag = 'PSN Paid', openid, NULL)) AS psn_paid,
  COUNT(DISTINCT IF(player_tag = 'Xbox', openid, NULL)) AS xbox,
  COUNT(DISTINCT IF(player_tag = 'Steam', openid, NULL)) AS steam,
  COUNT(DISTINCT IF(player_tag = 'Other', openid, NULL)) AS other,
  COUNT(DISTINCT openid) AS total_users
FROM segmented
WHERE player_tag IS NOT NULL
  AND progression_segment IS NOT NULL
GROUP BY progression_segment
ORDER BY
  CASE progression_segment
    WHEN '1 Prolog (quest 1-3)' THEN 1
    WHEN '2 Oldtown (quest 4-10)' THEN 2
    WHEN '3 Citycenter (quest 11+)' THEN 3
    WHEN '4 Finished' THEN 4
    ELSE 99
  END;
```

---

## #6

**File Name**: 2 PSN Full Review Analysis.xlsx

**Date**: 2/19/26

**Sheet Name**: DL2 In-Game KPIs

**Module Number**: 3

### question_standard

What is the monthly playtime in hours by platform (PSN Free, PSN Paid, Xbox, Steam, Other) from January 2024 to October 2025? Output one row per month per platform, aggregated over the month.

**comment**:
- Standard answer uses `DWD` as the only benchmark path for monthly playtime.
- It scans daily `online_time` from `techland-tencent.dl2.dwd_dl2_player_active_d` and aggregates to month + platform.
- `DWM total_online_time` snapshot delta is intentionally removed here because it systematically undercounts monthly playtime and is not treated as a benchmark default.

### sql_standard

```sql
WITH params AS (
  SELECT
    DATE '2024-01-01' AS start_date,
    DATE '2025-10-31' AS end_date
),
months AS (
  SELECT
    DATE_TRUNC(d, MONTH) AS month_start
  FROM UNNEST(
    GENERATE_DATE_ARRAY(
      DATE_TRUNC((SELECT start_date FROM params), MONTH),
      DATE_TRUNC((SELECT end_date FROM params), MONTH),
      INTERVAL 1 MONTH
    )
  ) AS d
),
platforms AS (
  SELECT 'PSN Free' AS platform UNION ALL
  SELECT 'PSN Paid' UNION ALL
  SELECT 'Xbox' UNION ALL
  SELECT 'Steam' UNION ALL
  SELECT 'Other'
),
psn_free_users AS (
  SELECT
    userId AS openid,
    GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate))) AS psn_free_start_date
  FROM `loyal-polymer-136423.mongo_data_prod.dl2_ps_plus_players`
  GROUP BY 1
),
dwd_user_day AS (
  SELECT
    a.dtstatdate AS activity_date,
    DATE_TRUNC(a.dtstatdate, MONTH) AS month_start,
    a.openid,
    a.os,
    SUM(a.online_time) / 3600.0 AS playtime_hrs
  FROM `techland-tencent.dl2.dwd_dl2_player_active_d` a
  CROSS JOIN params p
  WHERE a.dtstatdate BETWEEN p.start_date AND p.end_date
    AND a.os != 255
  GROUP BY 1, 2, 3, 4
  QUALIFY CASE
    WHEN a.os = 0
      THEN MAX(CASE WHEN a.os != 0 THEN 1 ELSE 0 END) OVER (PARTITION BY activity_date, openid) = 0
    ELSE TRUE
  END
),
agg AS (
  SELECT
    d.month_start,
    CASE
      WHEN d.os IN (11, 12) AND f.psn_free_start_date <= d.activity_date THEN 'PSN Free'
      WHEN d.os IN (11, 12) THEN 'PSN Paid'
      WHEN d.os IN (2, 21) THEN 'Xbox'
      WHEN d.os = 5 THEN 'Steam'
      WHEN d.os NOT IN (2, 5, 11, 12, 21, 255) THEN 'Other'
    END AS platform,
    SUM(d.playtime_hrs) AS playtime_hrs
  FROM dwd_user_day d
  LEFT JOIN psn_free_users f
    ON d.openid = f.openid
  WHERE CASE
      WHEN d.os IN (11, 12) AND f.psn_free_start_date <= d.activity_date THEN 'PSN Free'
      WHEN d.os IN (11, 12) THEN 'PSN Paid'
      WHEN d.os IN (2, 21) THEN 'Xbox'
      WHEN d.os = 5 THEN 'Steam'
      WHEN d.os NOT IN (2, 5, 11, 12, 21, 255) THEN 'Other'
    END IS NOT NULL
  GROUP BY 1, 2
),
month_platform_grid AS (
  SELECT
    m.month_start,
    p.platform
  FROM months m
  CROSS JOIN platforms p
)
SELECT
  FORMAT_DATE('%b-%y', g.month_start) AS month,
  g.platform,
  COALESCE(a.playtime_hrs, 0) AS playtime_hrs
FROM month_platform_grid g
LEFT JOIN agg a
  ON g.month_start = a.month_start
 AND g.platform = a.platform
ORDER BY
  g.month_start,
  CASE g.platform
    WHEN 'PSN Free' THEN 1
    WHEN 'PSN Paid' THEN 2
    WHEN 'Xbox' THEN 3
    WHEN 'Steam' THEN 4
    WHEN 'Other' THEN 5
    ELSE 99
  END;
```

---

## #7

**File Name**: 2 PSN Full Review Analysis.xlsx

**Date**: 2/19/26

**Sheet Name**: DL2 PSN Free GaaS KPIs

**Module Number**: 1

### question_standard

What is the monthly active user (MAU) count by platform (PSN Free, PSN Paid, Xbox, Steam, Other (Epic, etc.)) from January 2024 to December 2025? Output one row per month, with separate columns for PSN Free, PSN Paid, Xbox, Steam, and Other (Epic, etc.).

**comment**:
- Default answer now uses `DWD` as the long-range MAU source.
- Keep the previous `DWM + cbitmap` answer below as a reference for comparison only.
- Validation on 2026-03-16 with the local BigQuery skill: dry run estimate was about `4.26 GB` for the DWD default vs `17.93 GB` for the historical DWM answer.
- The reference DWM answer below now follows the same platform labels and `PSN Free` definition as the default answer, and is kept only for scan-cost / bitmap-coverage comparison.

### sql_standard

```sql
WITH params AS (
  SELECT
    DATE '2024-01-01' AS start_date,
    DATE '2025-12-31' AS end_date
),
dwd_user_day AS (
  SELECT
    a.dtstatdate AS activity_date,
    DATE_TRUNC(a.dtstatdate, MONTH) AS month_start,
    a.openid,
    a.os
  FROM `techland-tencent.dl2.dwd_dl2_player_active_d` a
  CROSS JOIN params p
  WHERE a.dtstatdate BETWEEN p.start_date AND p.end_date
    AND a.os != 255
  GROUP BY 1, 2, 3, 4
  QUALIFY CASE
    WHEN a.os = 0
      THEN MAX(CASE WHEN a.os != 0 THEN 1 ELSE 0 END) OVER (PARTITION BY activity_date, openid) = 0
    ELSE TRUE
  END
),
psn_free_users AS (
  SELECT
    userId AS openid,
    GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate))) AS psn_free_start_date
  FROM `loyal-polymer-136423.mongo_data_prod.dl2_ps_plus_players`
  GROUP BY 1
),
monthly_user_platform AS (
  SELECT
    a.month_start,
    a.openid,
    CASE
      WHEN a.os IN (11, 12) AND f.psn_free_start_date <= a.activity_date THEN 'PSN Free'
      WHEN a.os IN (11, 12) THEN 'PSN Paid'
      WHEN a.os IN (2, 21) THEN 'Xbox'
      WHEN a.os = 5 THEN 'Steam'
      WHEN a.os NOT IN (2, 5, 11, 12, 21, 255) THEN 'Other'
    END AS platform
  FROM dwd_user_day a
  LEFT JOIN psn_free_users f ON a.openid = f.openid
  WHERE CASE
      WHEN a.os IN (11, 12) AND f.psn_free_start_date <= a.activity_date THEN 'PSN Free'
      WHEN a.os IN (11, 12) THEN 'PSN Paid'
      WHEN a.os IN (2, 21) THEN 'Xbox'
      WHEN a.os = 5 THEN 'Steam'
      WHEN a.os NOT IN (2, 5, 11, 12, 21, 255) THEN 'Other'
    END IS NOT NULL
  GROUP BY 1, 2, 3
)
SELECT
  FORMAT_DATE('%b-%y', month_start) AS month,
  COUNT(DISTINCT IF(platform = 'PSN Free', openid, NULL)) AS psn_free,
  COUNT(DISTINCT IF(platform = 'PSN Paid', openid, NULL)) AS psn_paid,
  COUNT(DISTINCT IF(platform = 'Xbox', openid, NULL)) AS xbox,
  COUNT(DISTINCT IF(platform = 'Steam', openid, NULL)) AS steam,
  COUNT(DISTINCT IF(platform = 'Other', openid, NULL)) AS other
FROM monthly_user_platform
GROUP BY month_start
ORDER BY month_start;
```

---

## #8

**File Name**: 2 PSN Full Review Analysis.xlsx

**Date**: 2/19/26

**Sheet Name**: DL2 PSN Free GaaS KPIs

**Module Number**: 2

### question_standard

What is the pay rate distribution across platforms (PSN Free, PSN Paid, Xbox, Steam, Other (Epic, etc.)) from January 2024 to December 2025? Output one row per month, with separate columns for PSN Free, PSN Paid, Xbox, Steam, and Other (Epic, etc.), aggregated over the month.


### sql_standard

```sql
WITH months AS (
  SELECT month_start
  FROM UNNEST(
    GENERATE_DATE_ARRAY(DATE '2024-01-01', DATE '2025-12-01', INTERVAL 1 MONTH)
  ) AS month_start
),
psn_free_users AS (
  SELECT
    userId AS openid,
    GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate))) AS psn_free_start_date
  FROM `loyal-polymer-136423.mongo_data_prod.dl2_ps_plus_players`
  GROUP BY 1
),
dwd_user_day AS (
  SELECT
    a.dtstatdate AS activity_date,
    DATE_TRUNC(a.dtstatdate, MONTH) AS month_start,
    a.openid,
    a.os
  FROM `techland-tencent.dl2.dwd_dl2_player_active_d` a
  WHERE a.dtstatdate BETWEEN DATE '2024-01-01' AND DATE '2025-12-31'
    AND a.os != 255
  GROUP BY 1, 2, 3, 4
  QUALIFY CASE
    WHEN a.os = 0
      THEN MAX(CASE WHEN a.os != 0 THEN 1 ELSE 0 END) OVER (PARTITION BY activity_date, openid) = 0
    ELSE TRUE
  END
),
monthly_active AS (
  SELECT
    a.month_start,
    a.openid,
    CASE
      WHEN a.os IN (11, 12) AND f.psn_free_start_date <= a.activity_date THEN 'PSN Free'
      WHEN a.os IN (11, 12) THEN 'PSN Paid'
      WHEN a.os IN (2, 21) THEN 'Xbox'
      WHEN a.os = 5 THEN 'Steam'
      WHEN a.os NOT IN (2, 5, 11, 12, 21, 255) THEN 'Other'
    END AS platform
  FROM dwd_user_day a
  LEFT JOIN psn_free_users f ON a.openid = f.openid
  WHERE CASE
      WHEN a.os IN (11, 12) AND f.psn_free_start_date <= a.activity_date THEN 'PSN Free'
      WHEN a.os IN (11, 12) THEN 'PSN Paid'
      WHEN a.os IN (2, 21) THEN 'Xbox'
      WHEN a.os = 5 THEN 'Steam'
      WHEN a.os NOT IN (2, 5, 11, 12, 21, 255) THEN 'Other'
    END IS NOT NULL
  GROUP BY 1, 2, 3
),
monthly_payers AS (
  SELECT DISTINCT
    DATE_TRUNC(t.dtstatdate, MONTH) AS month_start,
    t.user AS openid
  FROM `techland-tencent.analytics_prod.ods_dl2_igc_d` t
  WHERE t.dtstatdate BETWEEN DATE '2024-01-01' AND DATE '2025-12-31'
    AND t.topup_usd > 0
    AND t.category = 'DL Points'
),
pay_rate_base AS (
  SELECT
    a.month_start,
    a.platform,
    COUNT(DISTINCT a.openid) AS active_users,
    COUNT(DISTINCT p.openid) AS payers,
    SAFE_DIVIDE(COUNT(DISTINCT p.openid), COUNT(DISTINCT a.openid)) AS pay_rate
  FROM monthly_active a
  LEFT JOIN monthly_payers p
    ON a.openid = p.openid
   AND a.month_start = p.month_start
  WHERE a.platform IS NOT NULL
  GROUP BY 1, 2
)
SELECT
  FORMAT_DATE('%b-%y', m.month_start) AS month,
  MAX(IF(b.platform = 'PSN Free', b.pay_rate, NULL)) AS psn_free_pay_rate,
  MAX(IF(b.platform = 'PSN Paid', b.pay_rate, NULL)) AS psn_paid_pay_rate,
  MAX(IF(b.platform = 'Xbox', b.pay_rate, NULL)) AS xbox_pay_rate,
  MAX(IF(b.platform = 'Steam', b.pay_rate, NULL)) AS steam_pay_rate,
  MAX(IF(b.platform = 'Other', b.pay_rate, NULL)) AS other_pay_rate
FROM months m
LEFT JOIN pay_rate_base b ON b.month_start = m.month_start
GROUP BY m.month_start
ORDER BY m.month_start;
```

---

## #9

**File Name**: 2 PSN Full Review Analysis.xlsx

**Date**: 2/19/26

**Sheet Name**: DL2 PSN Free GaaS KPIs

**Module Number**: 3

### question_standard

What is the ARPPU (Average Revenue Per Paying User) by platform (PSN Free, PSN Paid, Xbox, Steam, Other (Epic, etc.)) from January 2024 to December 2025? Output one row per month, with separate columns for PSN Free, PSN Paid, Xbox, Steam, and Other (Epic, etc.). DWD version attributes payer revenue by the user's active platform(s) in the same month.

**comment**: ARPPU by platform. Two implementations provided:
- **DWD**: Scans `dwd_dl2_player_active_d` daily records, maps platform per active-month per user. Consistent with Q8 pay-rate denominator source. ~4 GB scan, recommended for long-range queries.
- **DWM**: Reads single snapshot `dwm_dl2_full_register_and_active_d_nologinchannel` (dtstatdate=end_date), uses `nonzero_priority` to resolve `os=0` contamination. Static platform assignment across all months — payer-user-month results have ~20k mismatch / ~$303k revenue gap vs DWD due to `os=0` and cross-platform user collapsing. See notes below.

DWM notes:
- `DWM` `dtstatdate='2025-12-31'` snapshot contains `os=0` for `4,062,194` users (27.27%), originating from `ods_dl2_v_playerloginout` ELSE 0 fallback. DWD has no `os=0` pollution.
- `nonzero_priority` resolves `os=0` by preferring non-zero `os` per openid, but multi-platform users are still collapsed to a single platform by earliest `register_date`.
- `PSN Free` via `purchaseDate <= 2025-12-31` introduces look-ahead bias for earlier months.

### sql_standard

```sql
WITH months AS (
  SELECT month_start
  FROM UNNEST(
    GENERATE_DATE_ARRAY(DATE '2024-01-01', DATE '2025-12-01', INTERVAL 1 MONTH)
  ) AS month_start
),
psn_free_users AS (
  SELECT
    userId AS openid,
    GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate))) AS psn_free_start_date
  FROM `loyal-polymer-136423.mongo_data_prod.dl2_ps_plus_players`
  GROUP BY 1
),
dwd_user_day AS (
  SELECT
    a.dtstatdate AS activity_date,
    DATE_TRUNC(a.dtstatdate, MONTH) AS month_start,
    a.openid,
    a.os
  FROM `techland-tencent.dl2.dwd_dl2_player_active_d` a
  WHERE a.dtstatdate BETWEEN DATE '2024-01-01' AND DATE '2025-12-31'
    AND a.os != 255
  GROUP BY 1, 2, 3, 4
  QUALIFY CASE
    WHEN a.os = 0
      THEN MAX(CASE WHEN a.os != 0 THEN 1 ELSE 0 END) OVER (PARTITION BY activity_date, openid) = 0
    ELSE TRUE
  END
),
monthly_user_platform AS (
  SELECT
    a.month_start,
    a.openid,
    CASE
      WHEN a.os IN (11, 12) AND f.psn_free_start_date <= a.activity_date THEN 'PSN Free'
      WHEN a.os IN (11, 12) THEN 'PSN Paid'
      WHEN a.os IN (2, 21) THEN 'Xbox'
      WHEN a.os = 5 THEN 'Steam'
      WHEN a.os NOT IN (2, 5, 11, 12, 21, 255) THEN 'Other'
    END AS platform
  FROM dwd_user_day a
  LEFT JOIN psn_free_users f ON a.openid = f.openid
  WHERE CASE
      WHEN a.os IN (11, 12) AND f.psn_free_start_date <= a.activity_date THEN 'PSN Free'
      WHEN a.os IN (11, 12) THEN 'PSN Paid'
      WHEN a.os IN (2, 21) THEN 'Xbox'
      WHEN a.os = 5 THEN 'Steam'
      WHEN a.os NOT IN (2, 5, 11, 12, 21, 255) THEN 'Other'
    END IS NOT NULL
  GROUP BY month_start, a.openid, platform
),
payer_revenue AS (
  SELECT
    DATE_TRUNC(t.dtstatdate, MONTH) AS month_start,
    t.user AS openid,
    SUM(t.topup_usd) AS revenue_usd
  FROM `techland-tencent.analytics_prod.ods_dl2_igc_d` t
  WHERE t.dtstatdate BETWEEN DATE '2024-01-01' AND DATE '2025-12-31'
    AND t.topup_usd > 0
    AND t.category = 'DL Points'
  GROUP BY 1, 2
),
arppu_base AS (
  SELECT
    p.month_start,
    a.platform,
    SAFE_DIVIDE(SUM(p.revenue_usd), COUNT(DISTINCT p.openid)) AS arppu
  FROM payer_revenue p
  JOIN monthly_user_platform a
    ON p.openid = a.openid
   AND p.month_start = a.month_start
  WHERE a.platform IS NOT NULL
  GROUP BY 1, 2
)
SELECT
  FORMAT_DATE('%b-%y', m.month_start) AS month,
  MAX(IF(a.platform = 'PSN Free', a.arppu, NULL)) AS arppu_psn_free,
  MAX(IF(a.platform = 'PSN Paid', a.arppu, NULL)) AS arppu_psn_paid,
  MAX(IF(a.platform = 'Xbox', a.arppu, NULL)) AS arppu_xbox,
  MAX(IF(a.platform = 'Steam', a.arppu, NULL)) AS arppu_steam,
  MAX(IF(a.platform = 'Other', a.arppu, NULL)) AS arppu_other
FROM months m
LEFT JOIN arppu_base a
  ON a.month_start = m.month_start
GROUP BY m.month_start
ORDER BY m.month_start;
```

---

## #10

**File Name**: 2 PSN Full Review Analysis.xlsx

**Date**: 2/19/26

**Sheet Name**: DL2 PSN Free GaaS KPIs

**Module Number**: 4

### question_standard

What is the active user base distribution across platforms (PSN Free, PSN Paid, Xbox, Steam, Other (Epic, etc.)) for each major gaming event from Anniversary 2024 through Winter Tales 2025? Output one row per event, with separate columns for PSN Free, PSN Paid, Xbox, Steam, and Other (Epic, etc.), aggregated over each event period.

Anniversary 2024 (2024/02/22 - 2024/03/14)
Summer Tower Raid Update 2024 (2024/06/27 - 2024/07/18)
Halloween 2024  (2024/11/06 - 2024/11/25)
Winter Tales 2024   (2024/12/10 - 2025/01/02)
Anniversary 2025 - Phase I (2025/02/06 - 2025/02/19)
Anniversary 2025 - Phase II (2025/02/20 - 2025/03/20)
Spring 2025 (2025/04/15 - 2025/05/15)
UGC Fest 2025 (2025/06/25 - 2025/07/23)
Halloween 2025 (2025/10/30 - 2025/11/20)
Winter Tales 2025 (2025/12/18 - 2026/01/08)

**comment**:
- Default answer now uses `DWD` as the event-period active source.
- `PSN Free` is tagged per event using `psn_free_start_date <= ev_end` (via `psn_free_by_event` CTE); do not reuse one global `p.end_date` across all events.
- Multi-platform active users are intentionally kept in multiple platform buckets. `os = 255` is excluded, and `os = 0` is kept only when the user has no non-zero `os` row in the same event.
- Validated on 2026-04-10 with the local BigQuery skill; scan size was about `9 GB`.

### sql_standard

```sql
WITH events AS (
  SELECT 1 AS event_order, 'Anniversary 2024' AS event_name, DATE '2024-02-22' AS ev_start, DATE '2024-03-14' AS ev_end UNION ALL
  SELECT 2, 'Summer Tower Raid Update 2024', DATE '2024-06-27', DATE '2024-07-18' UNION ALL
  SELECT 3, 'Halloween 2024', DATE '2024-11-06', DATE '2024-11-25' UNION ALL
  SELECT 4, 'Winter Tales 2024', DATE '2024-12-10', DATE '2025-01-02' UNION ALL
  SELECT 5, 'Anniversary 2025 - Phase I', DATE '2025-02-06', DATE '2025-02-19' UNION ALL
  SELECT 6, 'Anniversary 2025 - Phase II', DATE '2025-02-20', DATE '2025-03-20' UNION ALL
  SELECT 7, 'Spring 2025', DATE '2025-04-15', DATE '2025-05-15' UNION ALL
  SELECT 8, 'UGC Fest 2025', DATE '2025-06-25', DATE '2025-07-23' UNION ALL
  SELECT 9, 'Halloween 2025', DATE '2025-10-30', DATE '2025-11-20' UNION ALL
  SELECT 10, 'Winter Tales 2025', DATE '2025-12-18', DATE '2026-01-08'
),
bounds AS (
  SELECT MIN(ev_start) AS min_event_start, MAX(ev_end) AS max_event_end FROM events
),
psn_free_users AS (
  SELECT
    userId AS openid,
    GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate))) AS psn_free_start_date
  FROM `loyal-polymer-136423.mongo_data_prod.dl2_ps_plus_players`
  GROUP BY 1
),
psn_free_by_event AS (
  SELECT DISTINCT
    e.event_name,
    p.openid
  FROM events e
  JOIN psn_free_users p
    ON p.psn_free_start_date <= e.ev_end
),
event_platform_activity AS (
  SELECT
    e.event_order,
    e.event_name,
    a.openid,
    a.os
  FROM events e
  CROSS JOIN bounds b
  JOIN `techland-tencent.dl2.dwd_dl2_player_active_d` a
    ON a.dtstatdate BETWEEN e.ev_start AND e.ev_end
  WHERE a.dtstatdate BETWEEN b.min_event_start AND b.max_event_end
    AND a.os != 255
  GROUP BY 1, 2, 3, 4
),
platform_users AS (
  SELECT DISTINCT
    a.event_order,
    a.event_name,
    a.openid,
    CASE
      WHEN a.os IN (11, 12) AND p.openid IS NOT NULL THEN 'PSN Free'
      WHEN a.os IN (11, 12) THEN 'PSN Paid'
      WHEN a.os IN (2, 21) THEN 'Xbox'
      WHEN a.os = 5 THEN 'Steam'
      WHEN a.os NOT IN (2, 5, 11, 12, 21, 255) THEN 'Other'
    END AS platform
  FROM event_platform_activity a
  LEFT JOIN psn_free_by_event p
    ON a.event_name = p.event_name
   AND a.openid = p.openid
  QUALIFY CASE
    WHEN a.os = 0
      THEN MAX(CASE WHEN a.os != 0 THEN 1 ELSE 0 END) OVER (PARTITION BY a.event_name, a.openid) = 0
    ELSE TRUE
  END
)
SELECT
  event_name,
  COUNT(DISTINCT IF(platform = 'PSN Free', openid, NULL)) AS psn_free,
  COUNT(DISTINCT IF(platform = 'PSN Paid', openid, NULL)) AS psn_paid,
  COUNT(DISTINCT IF(platform = 'Xbox', openid, NULL)) AS xbox,
  COUNT(DISTINCT IF(platform = 'Steam', openid, NULL)) AS steam,
  COUNT(DISTINCT IF(platform = 'Other', openid, NULL)) AS other
FROM platform_users
WHERE platform IS NOT NULL
GROUP BY event_order, event_name
ORDER BY event_order;
```

---

## #11

**File Name**: 2 PSN Full Review Analysis.xlsx

**Date**: 2/19/26

**Sheet Name**: DL2 PSN Free GaaS KPIs

**Module Number**: 5

### question_standard

What is the pay rate distribution across platforms (PSN Free, PSN Paid, Xbox, Steam, Other (Epic, etc.)) for each seasonal event from Anniversary 2024 through Winter Tales 2025? Output one row per event, with separate columns for PSN Free, PSN Paid, Xbox, Steam, and Other (Epic, etc.), aggregated over each event period.

Anniversary 2024 (2024/02/22 - 2024/03/14)
Summer Tower Raid Update 2024 (2024/06/27 - 2024/07/18)
Halloween 2024  (2024/11/06 - 2024/11/25)
Winter Tales 2024   (2024/12/10 - 2025/01/02)
Anniversary 2025 - Phase I (2025/02/06 - 2025/02/19)
Anniversary 2025 - Phase II (2025/02/20 - 2025/03/20)
Spring 2025 (2025/04/15 - 2025/05/15)
UGC Fest 2025 (2025/06/25 - 2025/07/23)
Halloween 2025 (2025/10/30 - 2025/11/20)
Winter Tales 2025 (2025/12/18 - 2026/01/08)

**comment**:
- Default answer follows the same active-user base as `Q10`: `DWD` + per-event `PSN Free` tagging + multi-platform active attribution.
- Numerator counts distinct event payers with `DL Points` top-up during the event window.
- The payment fact table is not platformized yet, so payer matching is currently done by `(event_name, openid)`, not `(event_name, platform, openid)`.
- Validation on 2026-04-10 showed that pay-rate deltas between multi-platform and exclusive attribution were very small.

### sql_standard

```sql
WITH events AS (
  SELECT 1 AS event_order, 'Anniversary 2024' AS event_name, DATE '2024-02-22' AS ev_start, DATE '2024-03-14' AS ev_end UNION ALL
  SELECT 2, 'Summer Tower Raid Update 2024', DATE '2024-06-27', DATE '2024-07-18' UNION ALL
  SELECT 3, 'Halloween 2024', DATE '2024-11-06', DATE '2024-11-25' UNION ALL
  SELECT 4, 'Winter Tales 2024', DATE '2024-12-10', DATE '2025-01-02' UNION ALL
  SELECT 5, 'Anniversary 2025 - Phase I', DATE '2025-02-06', DATE '2025-02-19' UNION ALL
  SELECT 6, 'Anniversary 2025 - Phase II', DATE '2025-02-20', DATE '2025-03-20' UNION ALL
  SELECT 7, 'Spring 2025', DATE '2025-04-15', DATE '2025-05-15' UNION ALL
  SELECT 8, 'UGC Fest 2025', DATE '2025-06-25', DATE '2025-07-23' UNION ALL
  SELECT 9, 'Halloween 2025', DATE '2025-10-30', DATE '2025-11-20' UNION ALL
  SELECT 10, 'Winter Tales 2025', DATE '2025-12-18', DATE '2026-01-08'
),
bounds AS (
  SELECT MIN(ev_start) AS min_event_start, MAX(ev_end) AS max_event_end FROM events
),
psn_free_users AS (
  SELECT
    userId AS openid,
    GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate))) AS psn_free_start_date
  FROM `loyal-polymer-136423.mongo_data_prod.dl2_ps_plus_players`
  GROUP BY 1
),
psn_free_by_event AS (
  SELECT DISTINCT
    e.event_name,
    p.openid
  FROM events e
  JOIN psn_free_users p
    ON p.psn_free_start_date <= e.ev_end
),
event_platform_activity AS (
  SELECT
    e.event_order,
    e.event_name,
    e.ev_start,
    e.ev_end,
    a.openid,
    a.os
  FROM events e
  CROSS JOIN bounds b
  JOIN `techland-tencent.dl2.dwd_dl2_player_active_d` a
    ON a.dtstatdate BETWEEN e.ev_start AND e.ev_end
  WHERE a.dtstatdate BETWEEN b.min_event_start AND b.max_event_end
    AND a.os != 255
  GROUP BY 1, 2, 3, 4, 5, 6
),
platform_users AS (
  SELECT DISTINCT
    a.event_order,
    a.event_name,
    a.ev_start,
    a.ev_end,
    a.openid,
    CASE
      WHEN a.os IN (11, 12) AND p.openid IS NOT NULL THEN 'PSN Free'
      WHEN a.os IN (11, 12) THEN 'PSN Paid'
      WHEN a.os IN (2, 21) THEN 'Xbox'
      WHEN a.os = 5 THEN 'Steam'
      WHEN a.os NOT IN (2, 5, 11, 12, 21, 255) THEN 'Other'
    END AS platform
  FROM event_platform_activity a
  LEFT JOIN psn_free_by_event p
    ON a.event_name = p.event_name
   AND a.openid = p.openid
  QUALIFY CASE
    WHEN a.os = 0
      THEN MAX(CASE WHEN a.os != 0 THEN 1 ELSE 0 END) OVER (PARTITION BY a.event_name, a.openid) = 0
    ELSE TRUE
  END
),
payers AS (
  SELECT DISTINCT
    e.event_name,
    ig.user AS openid
  FROM events e
  CROSS JOIN bounds b
  JOIN `techland-tencent.analytics_prod.ods_dl2_igc_d` ig
    ON ig.dtstatdate BETWEEN e.ev_start AND e.ev_end
  WHERE ig.dtstatdate BETWEEN b.min_event_start AND b.max_event_end
    AND ig.topup_usd > 0
    AND ig.category = 'DL Points'
)
SELECT
  u.event_name,
  SAFE_DIVIDE(COUNT(DISTINCT IF(platform = 'PSN Free', p.openid, NULL)), COUNT(DISTINCT IF(platform = 'PSN Free', u.openid, NULL))) AS psn_free_pay_rate,
  SAFE_DIVIDE(COUNT(DISTINCT IF(platform = 'PSN Paid', p.openid, NULL)), COUNT(DISTINCT IF(platform = 'PSN Paid', u.openid, NULL))) AS psn_paid_pay_rate,
  SAFE_DIVIDE(COUNT(DISTINCT IF(platform = 'Xbox', p.openid, NULL)), COUNT(DISTINCT IF(platform = 'Xbox', u.openid, NULL))) AS xbox_pay_rate,
  SAFE_DIVIDE(COUNT(DISTINCT IF(platform = 'Steam', p.openid, NULL)), COUNT(DISTINCT IF(platform = 'Steam', u.openid, NULL))) AS steam_pay_rate,
  SAFE_DIVIDE(COUNT(DISTINCT IF(platform = 'Other', p.openid, NULL)), COUNT(DISTINCT IF(platform = 'Other', u.openid, NULL))) AS other_pay_rate
FROM platform_users u
LEFT JOIN payers p
  ON u.event_name = p.event_name
 AND u.openid = p.openid
WHERE u.platform IS NOT NULL
GROUP BY event_order, event_name
ORDER BY event_order;
```

---

## #12

**File Name**: 2 PSN Full Review Analysis.xlsx

**Date**: 2/19/26

**Sheet Name**: DL2 PSN Free GaaS KPIs

**Module Number**: 6

### question_standard

How does ARPPU compare across different platforms (PSN Free, PSN Paid, Xbox, Steam, Other (Epic, etc.)) during each seasonal event from Anniversary 2024 through Winter Tales 2025? Output one row per event, with separate columns for PSN Free, PSN Paid, Xbox, Steam, and Other (Epic, etc.), aggregated over each event period.

Anniversary 2024 (2024/02/22 - 2024/03/14)
Summer Tower Raid Update 2024 (2024/06/27 - 2024/07/18)
Halloween 2024  (2024/11/06 - 2024/11/25)
Winter Tales 2024   (2024/12/10 - 2025/01/02)
Anniversary 2025 - Phase I (2025/02/06 - 2025/02/19)
Anniversary 2025 - Phase II (2025/02/20 - 2025/03/20)
Spring 2025 (2025/04/15 - 2025/05/15)
UGC Fest 2025 (2025/06/25 - 2025/07/23)
Halloween 2025 (2025/10/30 - 2025/11/20)
Winter Tales 2025 (2025/12/18 - 2026/01/08)

**comment**:
- Default answer follows the same active-user base as `Q10/Q11`: `DWD` + per-event `PSN Free` tagging + multi-platform active attribution.
- The payment fact table does not have a platform field yet, so payer revenue is currently joined by `(event_name, openid)` and can be associated with multiple active platforms for the same user.
- As a result, this version can systematically overstate `ARPPU` versus a future platformized-payment implementation.
- Revalidate after payment facts become platform-grained and `(event_name, platform, openid)` joins are possible.

### sql_standard

```sql
WITH events AS (
  SELECT 1 AS event_order, 'Anniversary 2024' AS event_name, DATE '2024-02-22' AS ev_start, DATE '2024-03-14' AS ev_end UNION ALL
  SELECT 2, 'Summer Tower Raid Update 2024', DATE '2024-06-27', DATE '2024-07-18' UNION ALL
  SELECT 3, 'Halloween 2024', DATE '2024-11-06', DATE '2024-11-25' UNION ALL
  SELECT 4, 'Winter Tales 2024', DATE '2024-12-10', DATE '2025-01-02' UNION ALL
  SELECT 5, 'Anniversary 2025 - Phase I', DATE '2025-02-06', DATE '2025-02-19' UNION ALL
  SELECT 6, 'Anniversary 2025 - Phase II', DATE '2025-02-20', DATE '2025-03-20' UNION ALL
  SELECT 7, 'Spring 2025', DATE '2025-04-15', DATE '2025-05-15' UNION ALL
  SELECT 8, 'UGC Fest 2025', DATE '2025-06-25', DATE '2025-07-23' UNION ALL
  SELECT 9, 'Halloween 2025', DATE '2025-10-30', DATE '2025-11-20' UNION ALL
  SELECT 10, 'Winter Tales 2025', DATE '2025-12-18', DATE '2026-01-08'
),
bounds AS (
  SELECT MIN(ev_start) AS min_event_start, MAX(ev_end) AS max_event_end FROM events
),
psn_free_users AS (
  SELECT
    userId AS openid,
    GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate))) AS psn_free_start_date
  FROM `loyal-polymer-136423.mongo_data_prod.dl2_ps_plus_players`
  GROUP BY 1
),
psn_free_by_event AS (
  SELECT DISTINCT
    e.event_name,
    p.openid
  FROM events e
  JOIN psn_free_users p
    ON p.psn_free_start_date <= e.ev_end
),
event_platform_activity AS (
  SELECT
    e.event_order,
    e.event_name,
    e.ev_start,
    e.ev_end,
    a.openid,
    a.os
  FROM events e
  CROSS JOIN bounds b
  JOIN `techland-tencent.dl2.dwd_dl2_player_active_d` a
    ON a.dtstatdate BETWEEN e.ev_start AND e.ev_end
  WHERE a.dtstatdate BETWEEN b.min_event_start AND b.max_event_end
    AND a.os != 255
  GROUP BY 1, 2, 3, 4, 5, 6
),
platform_users AS (
  SELECT DISTINCT
    a.event_order,
    a.event_name,
    a.ev_start,
    a.ev_end,
    a.openid,
    CASE
      WHEN a.os IN (11, 12) AND p.openid IS NOT NULL THEN 'PSN Free'
      WHEN a.os IN (11, 12) THEN 'PSN Paid'
      WHEN a.os IN (2, 21) THEN 'Xbox'
      WHEN a.os = 5 THEN 'Steam'
      WHEN a.os NOT IN (2, 5, 11, 12, 21, 255) THEN 'Other'
    END AS platform
  FROM event_platform_activity a
  LEFT JOIN psn_free_by_event p
    ON a.event_name = p.event_name
   AND a.openid = p.openid
  QUALIFY CASE
    WHEN a.os = 0
      THEN MAX(CASE WHEN a.os != 0 THEN 1 ELSE 0 END) OVER (PARTITION BY a.event_name, a.openid) = 0
    ELSE TRUE
  END
),
payer_revenue AS (
  SELECT
    e.event_name,
    ig.user AS openid,
    SUM(ig.topup_usd) AS revenue_usd
  FROM events e
  CROSS JOIN bounds b
  JOIN `techland-tencent.analytics_prod.ods_dl2_igc_d` ig
    ON ig.dtstatdate BETWEEN e.ev_start AND e.ev_end
  WHERE ig.dtstatdate BETWEEN b.min_event_start AND b.max_event_end
    AND ig.topup_usd > 0
    AND ig.category = 'DL Points'
  GROUP BY 1, 2
)
SELECT
  u.event_name,
  SAFE_DIVIDE(SUM(IF(u.platform = 'PSN Free', pr.revenue_usd, 0)), COUNT(DISTINCT IF(u.platform = 'PSN Free' AND pr.openid IS NOT NULL, u.openid, NULL))) AS psn_free_arppu,
  SAFE_DIVIDE(SUM(IF(u.platform = 'PSN Paid', pr.revenue_usd, 0)), COUNT(DISTINCT IF(u.platform = 'PSN Paid' AND pr.openid IS NOT NULL, u.openid, NULL))) AS psn_paid_arppu,
  SAFE_DIVIDE(SUM(IF(u.platform = 'Xbox', pr.revenue_usd, 0)), COUNT(DISTINCT IF(u.platform = 'Xbox' AND pr.openid IS NOT NULL, u.openid, NULL))) AS xbox_arppu,
  SAFE_DIVIDE(SUM(IF(u.platform = 'Steam', pr.revenue_usd, 0)), COUNT(DISTINCT IF(u.platform = 'Steam' AND pr.openid IS NOT NULL, u.openid, NULL))) AS steam_arppu,
  SAFE_DIVIDE(SUM(IF(u.platform = 'Other', pr.revenue_usd, 0)), COUNT(DISTINCT IF(u.platform = 'Other' AND pr.openid IS NOT NULL, u.openid, NULL))) AS other_arppu
FROM platform_users u
LEFT JOIN payer_revenue pr
  ON u.event_name = pr.event_name
 AND u.openid = pr.openid
WHERE u.platform IS NOT NULL
GROUP BY event_order, u.event_name
ORDER BY event_order;
```

---

## #13

**File Name**: 2 PSN Full Review Analysis.xlsx

**Date**: 2/19/26

### question_standard

What is the distribution of active users by cumulative progression stages (Prolog quest 1-3, Oldtown quest 4-10, Citycenter quest 11+, Finished No NG+, NG+ <=3, NG+ >3) across different platforms (PSN Free, PSN Paid, Xbox, Steam, Other) during the PS+ promotion period from November 19, 2024 to July 15, 2025? Cumulative progression for active users is calculated only within the campaign window and includes New Game Plus activity. Output one row per progression stage per platform.


### sql_standard

```sql
WITH params AS (
  SELECT
    DATE '2024-11-19' AS start_date,
    DATE '2025-07-15' AS end_date
),
campaign_active_users AS (
  SELECT DISTINCT
    openid,
    os
  FROM `techland-tencent.dl2.dwd_dl2_player_active_d`
  CROSS JOIN params p
  WHERE dtstatdate BETWEEN p.start_date AND p.end_date
    AND os != 255
),
campaign_active_user_list AS (
  SELECT DISTINCT openid
  FROM campaign_active_users
),
psn_free_users AS (
  SELECT
    userId AS openid,
    GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate))) AS psn_free_start_date
  FROM `loyal-polymer-136423.mongo_data_prod.dl2_ps_plus_players`
  GROUP BY 1
),
active_user_platform AS (
  SELECT
    a.openid,
    CASE
      WHEN a.os IN (11, 12) AND psn.psn_free_start_date <= p.end_date THEN 'PSN Free'
      WHEN a.os IN (11, 12) THEN 'PSN Paid'
      WHEN a.os IN (2, 21) THEN 'Xbox'
      WHEN a.os = 5 THEN 'Steam'
      WHEN a.os NOT IN (2, 5, 11, 12, 21, 255) THEN 'Other'
    END AS player_tag
  FROM campaign_active_users a
  LEFT JOIN psn_free_users psn
    ON a.openid = psn.openid
  CROSS JOIN params p
),
quest_info AS (
  SELECT
    u.openid,
    MAX(d.quest_order) AS max_quest_order
  FROM campaign_active_user_list u
  CROSS JOIN params p
  LEFT JOIN `loyal-polymer-136423.telemetry_dl2_prod.quests` t
    ON t.user = u.openid
   AND t.category = 'Main'
   AND DATE(t.timestamp) BETWEEN p.start_date AND p.end_date
  LEFT JOIN `techland-tencent.dl2.dim_quest_objective_info` d
    ON t.quest_id = d.quest_id
  GROUP BY u.openid
),
ngp_info AS (
  SELECT
    u.openid,
    COUNTIF(s.new_game_plus = TRUE) AS ngp_cnt
  FROM campaign_active_user_list u
  CROSS JOIN params p
  LEFT JOIN `loyal-polymer-136423.telemetry_dl2_prod.session_created` s
    ON s.user = u.openid
   AND DATE(s.timestamp) BETWEEN p.start_date AND p.end_date
  GROUP BY u.openid
),
progression_bucket AS (
  SELECT
    a.openid,
    a.player_tag,
    CASE
      WHEN COALESCE(n.ngp_cnt, 0) > 3 THEN '6 NG+ >3'
      WHEN COALESCE(n.ngp_cnt, 0) > 0 THEN '5 NG+ <=3'
      WHEN COALESCE(q.max_quest_order, 0) >= 21 THEN '4 Finished No NG+'
      WHEN COALESCE(q.max_quest_order, 0) >= 11 THEN '3 Citycenter (quest 11+)'
      WHEN COALESCE(q.max_quest_order, 0) >= 4 THEN '2 Oldtown (quest 4-10)'
      WHEN COALESCE(q.max_quest_order, 0) >= 1 THEN '1 Prolog (quest 1-3)'
      ELSE '0 null'
    END AS progression_segment
  FROM active_user_platform a
  LEFT JOIN quest_info q
    ON a.openid = q.openid
  LEFT JOIN ngp_info n
    ON a.openid = n.openid
  WHERE a.player_tag IS NOT NULL
)
SELECT
  progression_segment,
  player_tag,
  COUNT(DISTINCT openid) AS user_count
FROM progression_bucket
GROUP BY progression_segment, player_tag
ORDER BY
  CASE player_tag
    WHEN 'PSN Free' THEN 1
    WHEN 'PSN Paid' THEN 2
    WHEN 'Xbox' THEN 3
    WHEN 'Steam' THEN 4
    WHEN 'Other' THEN 5
    ELSE 99
  END,
  CASE progression_segment
    WHEN '0 null' THEN 0
    WHEN '1 Prolog (quest 1-3)' THEN 1
    WHEN '2 Oldtown (quest 4-10)' THEN 2
    WHEN '3 Citycenter (quest 11+)' THEN 3
    WHEN '4 Finished No NG+' THEN 4
    WHEN '5 NG+ <=3' THEN 5
    WHEN '6 NG+ >3' THEN 6
    ELSE 99
  END;
```

---

## #14

**File Name**: 2 PSN Full Review Analysis.xlsx

**Date**: 2/19/26

**Sheet Name**: DL2 PSN Free GaaS KPIs

**Module Number**: 8

### question_standard

What is the pay rate of active users by cumulative progression stages (Prolog quest 1-3, Oldtown quest 4-10, Citycenter quest 11+, Finished No NG+, NG+ <=3, NG+ >3), plus a '0 null' bucket for users who have no progression data within the campaign window, across different platforms (PSN Free, PSN Paid, Xbox, Steam, Other) during the PS+ promotion period from November 19, 2024 to July 15, 2025? Cumulative progression for active users is calculated only within the campaign window and includes New Game Plus activity. The '0 null' bucket refers to users with no progression data within the campaign window. Output one row per progression stage per platform, including the '0 null' bucket.


### sql_standard

```sql
WITH params AS (
  SELECT
    DATE '2024-11-19' AS start_date,
    DATE '2025-07-15' AS end_date
),
campaign_active_users AS (
  SELECT DISTINCT
    openid,
    os
  FROM `techland-tencent.dl2.dwd_dl2_player_active_d`
  CROSS JOIN params p
  WHERE dtstatdate BETWEEN p.start_date AND p.end_date
    AND os != 255
),
campaign_active_user_list AS (
  SELECT DISTINCT openid
  FROM campaign_active_users
),
psn_free_users AS (
  SELECT
    userId AS openid,
    GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate))) AS psn_free_start_date
  FROM `loyal-polymer-136423.mongo_data_prod.dl2_ps_plus_players`
  GROUP BY 1
),
active_user_platform AS (
  SELECT
    a.openid,
    CASE
      WHEN a.os IN (11, 12) AND psn.psn_free_start_date <= p.end_date THEN 'PSN Free'
      WHEN a.os IN (11, 12) THEN 'PSN Paid'
      WHEN a.os IN (2, 21) THEN 'Xbox'
      WHEN a.os = 5 THEN 'Steam'
      WHEN a.os NOT IN (2, 5, 11, 12, 21, 255) THEN 'Other'
    END AS player_tag
  FROM campaign_active_users a
  LEFT JOIN psn_free_users psn
    ON a.openid = psn.openid
  CROSS JOIN params p
),
quest_info AS (
  SELECT
    u.openid,
    MAX(d.quest_order) AS max_quest_order
  FROM campaign_active_user_list u
  CROSS JOIN params p
  LEFT JOIN `loyal-polymer-136423.telemetry_dl2_prod.quests` t
    ON t.user = u.openid
   AND t.category = 'Main'
   AND DATE(t.timestamp) BETWEEN p.start_date AND p.end_date
  LEFT JOIN `techland-tencent.dl2.dim_quest_objective_info` d
    ON t.quest_id = d.quest_id
  GROUP BY u.openid
),
ngp_info AS (
  SELECT
    u.openid,
    COUNTIF(s.new_game_plus = TRUE) AS ngp_cnt
  FROM campaign_active_user_list u
  CROSS JOIN params p
  LEFT JOIN `loyal-polymer-136423.telemetry_dl2_prod.session_created` s
    ON s.user = u.openid
   AND DATE(s.timestamp) BETWEEN p.start_date AND p.end_date
  GROUP BY u.openid
),
progression_bucket AS (
  SELECT
    a.openid,
    a.player_tag,
    CASE
      WHEN COALESCE(n.ngp_cnt, 0) > 3 THEN '6 NG+ >3'
      WHEN COALESCE(n.ngp_cnt, 0) > 0 THEN '5 NG+ <=3'
      WHEN COALESCE(q.max_quest_order, 0) >= 21 THEN '4 Finished No NG+'
      WHEN COALESCE(q.max_quest_order, 0) >= 11 THEN '3 Citycenter (quest 11+)'
      WHEN COALESCE(q.max_quest_order, 0) >= 4 THEN '2 Oldtown (quest 4-10)'
      WHEN COALESCE(q.max_quest_order, 0) >= 1 THEN '1 Prolog (quest 1-3)'
      ELSE '0 null'
    END AS progression_segment
  FROM active_user_platform a
  LEFT JOIN quest_info q
    ON a.openid = q.openid
  LEFT JOIN ngp_info n
    ON a.openid = n.openid
  WHERE a.player_tag IS NOT NULL
),
paid_users AS (
  SELECT
    user AS openid
  FROM `techland-tencent.analytics_prod.ods_dl2_igc_d`
  CROSS JOIN params p
  WHERE dtstatdate BETWEEN p.start_date AND p.end_date
    AND topup_usd > 0
    AND category = 'DL Points'
  GROUP BY user
)
SELECT
  progression_segment,
  player_tag,
  SAFE_DIVIDE(COUNT(DISTINCT p.openid), COUNT(DISTINCT b.openid)) AS pay_rate
FROM progression_bucket b
LEFT JOIN paid_users p
  ON b.openid = p.openid
GROUP BY progression_segment, player_tag
ORDER BY
  CASE player_tag
    WHEN 'PSN Free' THEN 1
    WHEN 'PSN Paid' THEN 2
    WHEN 'Xbox' THEN 3
    WHEN 'Steam' THEN 4
    WHEN 'Other' THEN 5
    ELSE 99
  END,
  CASE progression_segment
    WHEN '0 null' THEN 0
    WHEN '1 Prolog (quest 1-3)' THEN 1
    WHEN '2 Oldtown (quest 4-10)' THEN 2
    WHEN '3 Citycenter (quest 11+)' THEN 3
    WHEN '4 Finished No NG+' THEN 4
    WHEN '5 NG+ <=3' THEN 5
    WHEN '6 NG+ >3' THEN 6
    ELSE 99
  END;
```

---

## #15

**File Name**: 2 PSN Full Review Analysis.xlsx

**Date**: 2/19/26

**Sheet Name**: DL2 PSN Free GaaS KPIs

**Module Number**: 9

### question_standard

What is the ARPPU of active paying users by cumulative progression stages (Prolog quest 1-3, Oldtown quest 4-10, Citycenter quest 11+, Finished No NG+, NG+ <=3, NG+ >3), plus a '0 null' bucket for users who have no progression data within the campaign window, across different platforms (PSN Free, PSN Paid, Xbox, Steam, Other) during the PS+ promotion period from November 19, 2024 to July 15, 2025? Cumulative progression for active users is calculated only within the campaign window and includes New Game Plus activity. The '0 null' bucket refers to users with no progression data within the campaign window. Output one row per progression stage per platform, including the '0 null' bucket.


### sql_standard

```sql
WITH params AS (
  SELECT
    DATE '2024-11-19' AS start_date,
    DATE '2025-07-15' AS end_date
),
campaign_active_users AS (
  SELECT DISTINCT
    openid,
    os
  FROM `techland-tencent.dl2.dwd_dl2_player_active_d`
  CROSS JOIN params p
  WHERE dtstatdate BETWEEN p.start_date AND p.end_date
    AND os != 255
),
campaign_active_user_list AS (
  SELECT DISTINCT openid
  FROM campaign_active_users
),
psn_free_users AS (
  SELECT
    userId AS openid,
    GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate))) AS psn_free_start_date
  FROM `loyal-polymer-136423.mongo_data_prod.dl2_ps_plus_players`
  GROUP BY 1
),
active_user_platform AS (
  SELECT DISTINCT
    a.openid,
    CASE
      WHEN a.os IN (11, 12) AND psn.psn_free_start_date <= p.end_date THEN 'PSN Free'
      WHEN a.os IN (11, 12) THEN 'PSN Paid'
      WHEN a.os IN (2, 21) THEN 'Xbox'
      WHEN a.os = 5 THEN 'Steam'
      WHEN a.os NOT IN (2, 5, 11, 12, 21, 255) THEN 'Other'
    END AS player_tag
  FROM campaign_active_users a
  LEFT JOIN psn_free_users psn
    ON a.openid = psn.openid
  CROSS JOIN params p
),
quest_info AS (
  SELECT
    u.openid,
    MAX(d.quest_order) AS max_quest_order
  FROM campaign_active_user_list u
  CROSS JOIN params p
  LEFT JOIN `loyal-polymer-136423.telemetry_dl2_prod.quests` t
    ON t.user = u.openid
   AND t.category = 'Main'
   AND DATE(t.timestamp) BETWEEN p.start_date AND p.end_date
  LEFT JOIN `techland-tencent.dl2.dim_quest_objective_info` d
    ON t.quest_id = d.quest_id
  GROUP BY u.openid
),
ngp_info AS (
  SELECT
    u.openid,
    COUNTIF(s.new_game_plus = TRUE) AS ngp_cnt
  FROM campaign_active_user_list u
  CROSS JOIN params p
  LEFT JOIN `loyal-polymer-136423.telemetry_dl2_prod.session_created` s
    ON s.user = u.openid
   AND DATE(s.timestamp) BETWEEN p.start_date AND p.end_date
  GROUP BY u.openid
),
progression_bucket AS (
  SELECT
    a.openid,
    a.player_tag,
    CASE
      WHEN COALESCE(n.ngp_cnt, 0) > 3 THEN '6 NG+ >3'
      WHEN COALESCE(n.ngp_cnt, 0) > 0 THEN '5 NG+ <=3'
      WHEN COALESCE(q.max_quest_order, 0) >= 21 THEN '4 Finished No NG+'
      WHEN COALESCE(q.max_quest_order, 0) >= 11 THEN '3 Citycenter (quest 11+)'
      WHEN COALESCE(q.max_quest_order, 0) >= 4 THEN '2 Oldtown (quest 4-10)'
      WHEN COALESCE(q.max_quest_order, 0) >= 1 THEN '1 Prolog (quest 1-3)'
      ELSE '0 null'
    END AS progression_segment
  FROM active_user_platform a
  LEFT JOIN quest_info q
    ON a.openid = q.openid
  LEFT JOIN ngp_info n
    ON a.openid = n.openid
  WHERE a.player_tag IS NOT NULL
),
payer_revenue AS (
  SELECT
    user AS openid,
    SUM(topup_usd) AS topup_usd
  FROM `techland-tencent.analytics_prod.ods_dl2_igc_d`
  CROSS JOIN params p
  WHERE dtstatdate BETWEEN p.start_date AND p.end_date
    AND topup_usd > 0
    AND category = 'DL Points'
  GROUP BY user
)
SELECT
  progression_segment,
  player_tag,
  SAFE_DIVIDE(SUM(p.topup_usd), COUNT(DISTINCT p.openid)) AS arppu
FROM progression_bucket b
LEFT JOIN payer_revenue p
  ON b.openid = p.openid
GROUP BY progression_segment, player_tag
ORDER BY
  CASE player_tag
    WHEN 'PSN Free' THEN 1
    WHEN 'PSN Paid' THEN 2
    WHEN 'Xbox' THEN 3
    WHEN 'Steam' THEN 4
    WHEN 'Other' THEN 5
    ELSE 99
  END,
  CASE progression_segment
    WHEN '0 null' THEN 0
    WHEN '1 Prolog (quest 1-3)' THEN 1
    WHEN '2 Oldtown (quest 4-10)' THEN 2
    WHEN '3 Citycenter (quest 11+)' THEN 3
    WHEN '4 Finished No NG+' THEN 4
    WHEN '5 NG+ <=3' THEN 5
    WHEN '6 NG+ >3' THEN 6
    ELSE 99
  END;
```

---

## #16

**File Name**: 2 PSN Full Review Analysis.xlsx

**Date**: 2/19/26

**Sheet Name**: DL2 PSN Free GaaS KPIs

**Module Number**: 10

### question_standard

What is the distribution of active user base by cumulative playtime across different platforms (PSN Free, PSN Paid, Xbox, Steam, Other) during the PS+ promotion period from November 19, 2024 to July 15, 2025? Platform attribution is based on the observed activity-day OS during the period, so users active on multiple platforms or across a PSN Paid-to-Free transition can appear in multiple platform buckets. Output one row per playtime bucket, with separate columns for PSN Free, PSN Paid, Xbox, Steam, and Other.


### sql_standard

```sql
WITH params AS (
  SELECT DATE '2024-11-19' AS start_date,
    DATE '2025-07-15' AS end_date
),

psn_free_users AS (
  SELECT
    userId AS openid,
    GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate))) AS psn_free_start_date
  FROM `loyal-polymer-136423.mongo_data_prod.dl2_ps_plus_players`
  GROUP BY 1
),

campaign_activity AS (
  SELECT
    a.dtstatdate AS activity_date,
    a.openid,
    CASE
      WHEN a.os IN (11, 12) AND f.psn_free_start_date <= a.dtstatdate THEN 'PSN Free'
      WHEN a.os IN (11, 12) THEN 'PSN Paid'
      WHEN a.os IN (2, 21) THEN 'Xbox'
      WHEN a.os = 5 THEN 'Steam'
      WHEN a.os = 0 THEN NULL
      WHEN a.os NOT IN (2, 5, 11, 12, 21, 255) THEN 'Other'
    END AS platform,
    SUM(a.online_time) AS daily_online_time
  FROM `techland-tencent.dl2.dwd_dl2_player_active_d` a
  CROSS JOIN params p
  LEFT JOIN psn_free_users f
    ON a.openid = f.openid
  WHERE a.dtstatdate BETWEEN p.start_date AND p.end_date
    AND a.os != 255
  GROUP BY 1, 2, 3
),

campaign_user_platform_playtime AS (
  SELECT
    openid,
    platform,
    SUM(daily_online_time) AS online_time
  FROM campaign_activity
  WHERE platform IS NOT NULL
  GROUP BY 1, 2
),

bucketed AS (
  SELECT
    openid,
    platform,
    CASE
      WHEN online_time <= 2 * 3600 THEN '01. Less than 2hrs'
      WHEN online_time <= 20 * 3600 THEN '02. Less than 20hrs'
      WHEN online_time <= 50 * 3600 THEN '03. Less than 50hrs'
      WHEN online_time <= 100 * 3600 THEN '04. Less than 100hrs'
      ELSE '05. More than 100hrs'
    END AS online_time_bucket
  FROM campaign_user_platform_playtime
)

SELECT
  online_time_bucket,
  COUNT(DISTINCT IF(platform = 'PSN Free', openid, NULL)) AS psn_free,
  COUNT(DISTINCT IF(platform = 'PSN Paid', openid, NULL)) AS psn_paid,
  COUNT(DISTINCT IF(platform = 'Xbox', openid, NULL)) AS xbox,
  COUNT(DISTINCT IF(platform = 'Steam', openid, NULL)) AS steam,
  COUNT(DISTINCT IF(platform = 'Other', openid, NULL)) AS other
FROM bucketed
GROUP BY 1
ORDER BY 1;
```

---

## #17

**File Name**: 2 PSN Full Review Analysis.xlsx

**Date**: 2/19/26

**Sheet Name**: DL2 PSN Free GaaS KPIs

**Module Number**: 11

### question_standard

What is the pay rate by cumulative playtime across different platforms (PSN Free, PSN Paid, Xbox, Steam, Other) for the period from November 19, 2024 to July 15, 2025? Platform attribution follows the activity-day OS during the period, while payer status is attached back from period-level payment records. Output one row per playtime bucket, with separate columns for PSN Free, PSN Paid, Xbox, Steam, and Other.


### sql_standard

```sql
WITH params AS (
  SELECT DATE '2024-11-19' AS start_date,
    DATE '2025-07-15' AS end_date
),

psn_free_users AS (
  SELECT
    userId AS openid,
    GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate))) AS psn_free_start_date
  FROM `loyal-polymer-136423.mongo_data_prod.dl2_ps_plus_players`
  GROUP BY 1
),

campaign_activity AS (
  SELECT
    a.dtstatdate AS activity_date,
    a.openid,
    CASE
      WHEN a.os IN (11, 12) AND f.psn_free_start_date <= a.dtstatdate THEN 'PSN Free'
      WHEN a.os IN (11, 12) THEN 'PSN Paid'
      WHEN a.os IN (2, 21) THEN 'Xbox'
      WHEN a.os = 5 THEN 'Steam'
      WHEN a.os = 0 THEN NULL
      WHEN a.os NOT IN (2, 5, 11, 12, 21, 255) THEN 'Other'
    END AS platform,
    SUM(a.online_time) AS daily_online_time
  FROM `techland-tencent.dl2.dwd_dl2_player_active_d` a
  CROSS JOIN params p
  LEFT JOIN psn_free_users f
    ON a.openid = f.openid
  WHERE a.dtstatdate BETWEEN p.start_date AND p.end_date
    AND a.os != 255
  GROUP BY 1, 2, 3
),

campaign_user_platform_playtime AS (
  SELECT
    openid,
    platform,
    SUM(daily_online_time) AS online_time
  FROM campaign_activity
  WHERE platform IS NOT NULL
  GROUP BY 1, 2
),

bucketed AS (
  SELECT
    openid,
    platform,
    CASE
      WHEN online_time <= 2 * 3600 THEN '01. Less than 2hrs'
      WHEN online_time <= 20 * 3600 THEN '02. Less than 20hrs'
      WHEN online_time <= 50 * 3600 THEN '03. Less than 50hrs'
      WHEN online_time <= 100 * 3600 THEN '04. Less than 100hrs'
      ELSE '05. More than 100hrs'
    END AS online_time_bucket
  FROM campaign_user_platform_playtime
),

campaign_payers AS (
  SELECT
    user AS openid,
    SUM(topup_usd) AS total_topup_usd
  FROM `techland-tencent.analytics_prod.ods_dl2_igc_d`
  CROSS JOIN params p
  WHERE dtstatdate BETWEEN p.start_date AND p.end_date
    AND topup_usd > 0
    AND category = 'DL Points'
  GROUP BY 1
),

labeled AS (
  SELECT
    b.online_time_bucket,
    b.platform,
    b.openid,
    IF(p.openid IS NOT NULL, 1, 0) AS is_payer
  FROM bucketed b
  LEFT JOIN campaign_payers p
    ON b.openid = p.openid
)

SELECT
  online_time_bucket,

  SAFE_DIVIDE(
    COUNT(DISTINCT IF(platform = 'PSN Free' AND is_payer = 1, openid, NULL)),
    COUNT(DISTINCT IF(platform = 'PSN Free', openid, NULL))
  ) AS psn_free_pay_rate,

  SAFE_DIVIDE(
    COUNT(DISTINCT IF(platform = 'PSN Paid' AND is_payer = 1, openid, NULL)),
    COUNT(DISTINCT IF(platform = 'PSN Paid', openid, NULL))
  ) AS psn_paid_pay_rate,

  SAFE_DIVIDE(
    COUNT(DISTINCT IF(platform = 'Xbox' AND is_payer = 1, openid, NULL)),
    COUNT(DISTINCT IF(platform = 'Xbox', openid, NULL))
  ) AS xbox_pay_rate,

  SAFE_DIVIDE(
    COUNT(DISTINCT IF(platform = 'Steam' AND is_payer = 1, openid, NULL)),
    COUNT(DISTINCT IF(platform = 'Steam', openid, NULL))
  ) AS steam_pay_rate,

  SAFE_DIVIDE(
    COUNT(DISTINCT IF(platform = 'Other' AND is_payer = 1, openid, NULL)),
    COUNT(DISTINCT IF(platform = 'Other', openid, NULL))
  ) AS other_pay_rate

FROM labeled
GROUP BY 1
ORDER BY 1;
```

---

## #18

**File Name**: 2 PSN Full Review Analysis.xlsx

**Date**: 2/19/26

**Sheet Name**: DL2 PSN Free GaaS KPIs

**Module Number**: 12

### question_standard

What is the Average Revenue Per Paying User (ARPPU) by cumulative playtime segments (<= 2h, 2 < x <= 20h, 20 < x <= 50h, 50 < x <= 100h, > 100h) across different platforms (PSN Free, PSN Paid, Xbox, Steam, Other) during the PS+ campaign period from November 19, 2024 to July 15, 2025? Revenue is attached back from period-level payment facts to activity-derived platform-playtime buckets because the payment fact table itself does not carry platform. Output one row per playtime bucket, with separate columns for PSN Free, PSN Paid, Xbox, Steam, and Other.


### sql_standard

```sql
WITH params AS (
  SELECT DATE '2024-11-19' AS start_date,
    DATE '2025-07-15' AS end_date
),

psn_free_users AS (
  SELECT
    userId AS openid,
    GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate))) AS psn_free_start_date
  FROM `loyal-polymer-136423.mongo_data_prod.dl2_ps_plus_players`
  GROUP BY 1
),

campaign_activity AS (
  SELECT
    a.dtstatdate AS activity_date,
    a.openid,
    CASE
      WHEN a.os IN (11, 12) AND f.psn_free_start_date <= a.dtstatdate THEN 'PSN Free'
      WHEN a.os IN (11, 12) THEN 'PSN Paid'
      WHEN a.os IN (2, 21) THEN 'Xbox'
      WHEN a.os = 5 THEN 'Steam'
      WHEN a.os = 0 THEN NULL
      WHEN a.os NOT IN (2, 5, 11, 12, 21, 255) THEN 'Other'
    END AS platform,
    SUM(a.online_time) AS daily_online_time
  FROM `techland-tencent.dl2.dwd_dl2_player_active_d` a
  CROSS JOIN params p
  LEFT JOIN psn_free_users f
    ON a.openid = f.openid
  WHERE a.dtstatdate BETWEEN p.start_date AND p.end_date
    AND a.os != 255
  GROUP BY 1, 2, 3
),

campaign_user_platform_playtime AS (
  SELECT
    openid,
    platform,
    SUM(daily_online_time) AS online_time
  FROM campaign_activity
  WHERE platform IS NOT NULL
  GROUP BY 1, 2
),

bucketed AS (
  SELECT
    openid,
    platform,
    CASE
      WHEN online_time <= 2 * 3600 THEN '01. Less than 2hrs'
      WHEN online_time <= 20 * 3600 THEN '02. Less than 20hrs'
      WHEN online_time <= 50 * 3600 THEN '03. Less than 50hrs'
      WHEN online_time <= 100 * 3600 THEN '04. Less than 100hrs'
      ELSE '05. More than 100hrs'
    END AS online_time_bucket
  FROM campaign_user_platform_playtime
),

campaign_payers AS (
  SELECT
    user AS openid,
    SUM(topup_usd) AS total_topup_usd
  FROM `techland-tencent.analytics_prod.ods_dl2_igc_d`
  CROSS JOIN params p
  WHERE dtstatdate BETWEEN p.start_date AND p.end_date
    AND topup_usd > 0
    AND category = 'DL Points'
  GROUP BY 1
),

labeled AS (
  SELECT
    b.online_time_bucket,
    b.platform,
    b.openid,
    p.total_topup_usd
  FROM bucketed b
  LEFT JOIN campaign_payers p
    ON b.openid = p.openid
)

SELECT
  online_time_bucket,

  SAFE_DIVIDE(
    SUM(IF(platform = 'PSN Free', total_topup_usd, 0)),
    NULLIF(COUNT(DISTINCT IF(platform = 'PSN Free' AND total_topup_usd > 0, openid, NULL)), 0)
  ) AS psn_free_arppu,

  SAFE_DIVIDE(
    SUM(IF(platform = 'PSN Paid', total_topup_usd, 0)),
    NULLIF(COUNT(DISTINCT IF(platform = 'PSN Paid' AND total_topup_usd > 0, openid, NULL)), 0)
  ) AS psn_paid_arppu,

  SAFE_DIVIDE(
    SUM(IF(platform = 'Xbox', total_topup_usd, 0)),
    NULLIF(COUNT(DISTINCT IF(platform = 'Xbox' AND total_topup_usd > 0, openid, NULL)), 0)
  ) AS xbox_arppu,

  SAFE_DIVIDE(
    SUM(IF(platform = 'Steam', total_topup_usd, 0)),
    NULLIF(COUNT(DISTINCT IF(platform = 'Steam' AND total_topup_usd > 0, openid, NULL)), 0)
  ) AS steam_arppu,

  SAFE_DIVIDE(
    SUM(IF(platform = 'Other', total_topup_usd, 0)),
    NULLIF(COUNT(DISTINCT IF(platform = 'Other' AND total_topup_usd > 0, openid, NULL)), 0)
  ) AS other_arppu

FROM labeled
GROUP BY 1
ORDER BY 1;
```

---

## #19

**File Name**: 2 PSN Full Review Analysis.xlsx

**Date**: 2/19/26

**Sheet Name**: DL2 PSN Free GaaS KPIs

**Module Number**: 13

### question_standard

What is the distribution of cumulative top-up value across different spending ranges (0.00-4.99 USD, 5-19.99 USD, 20-49.99 USD, 50+ USD) for new users acquired during the PS+ campaign period (2024/11/19 - 2025/07/15) by platform (PSN Free, PSN Paid, Xbox, Steam, Other)? Platform attribution follows the registration-day view for each campaign-acquired user. Output one row per platform per spending range.

**Column Specification:** Use column name `topup_usd_bucket` for the spending range classification with the following format:
- '1. Less than $5' (0-4.99 USD)
- '2. Less than $20' (5-19.99 USD)
- '3. Less than $50' (20-49.99 USD)
- '4. More than $50' (50+ USD)


### sql_standard

```sql
WITH params AS (
  SELECT
    DATE '2024-11-19' AS start_date,
    DATE '2025-07-15' AS end_date
),
dwm_new_user_snapshot AS (
  SELECT
    openid,
    PARSE_DATE('%Y%m%d', CAST(register_date AS STRING)) AS reg_date,
    os
  FROM `techland-tencent.dl2.dwm_dl2_full_register_and_active_d_nologinchannel`
  CROSS JOIN params p
  WHERE dtstatdate = p.end_date
    AND register_date BETWEEN CAST(FORMAT_DATE('%Y%m%d', p.start_date) AS INT64)
                          AND CAST(FORMAT_DATE('%Y%m%d', p.end_date) AS INT64)
    AND os != 255
    AND lang_type = '255'
    AND user_type = '255'
  QUALIFY ROW_NUMBER() OVER (
    PARTITION BY openid
    ORDER BY CASE WHEN os = 0 THEN 1 ELSE 0 END ASC,
             register_date ASC
  ) = 1
),
psn_free_users AS (
  SELECT
    userId AS openid,
    GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate))) AS psn_free_start_date
  FROM `loyal-polymer-136423.mongo_data_prod.dl2_ps_plus_players`
  GROUP BY 1
),
campaign_new_users AS (
  SELECT
    a.openid,
    CASE
      WHEN a.os IN (11, 12) AND f.psn_free_start_date <= a.reg_date THEN 'PSN Free'
      WHEN a.os IN (11, 12) THEN 'PSN Paid'
      WHEN a.os IN (2, 21) THEN 'Xbox'
      WHEN a.os = 5 THEN 'Steam'
      WHEN a.os = 0 THEN NULL
      WHEN a.os NOT IN (2, 5, 11, 12, 21, 255) THEN 'Other'
    END AS platform
  FROM dwm_new_user_snapshot a
  LEFT JOIN psn_free_users f
    ON a.openid = f.openid
),
campaign_topup AS (
  SELECT
    user AS openid,
    SUM(topup_usd) AS topup_usd
  FROM `techland-tencent.analytics_prod.ods_dl2_igc_d`
  CROSS JOIN params p
  WHERE dtstatdate BETWEEN p.start_date AND p.end_date
    AND topup_usd > 0
    AND category = 'DL Points'
  GROUP BY 1
)
SELECT
  n.platform AS platform,
  CASE
    WHEN COALESCE(t.topup_usd, 0) < 5 THEN '1. Less than $5'
    WHEN COALESCE(t.topup_usd, 0) < 20 THEN '2. Less than $20'
    WHEN COALESCE(t.topup_usd, 0) < 50 THEN '3. Less than $50'
    ELSE '4. More than $50'
  END AS topup_usd_bucket,
  COUNT(DISTINCT n.openid) AS user_count
FROM campaign_new_users n
LEFT JOIN campaign_topup t
  ON n.openid = t.openid
WHERE n.platform IS NOT NULL
GROUP BY platform, topup_usd_bucket
ORDER BY platform, topup_usd_bucket;
```

---

## #20

**File Name**: 3 PSN report simplified.xlsx

**Date**: 2/19/26

**Sheet Name**: new registration player

**Module Number**: 1

### question_standard

What is the daily new user registration count by platform (PSN Free, PSN Paid, Xbox, Steam, Other, overall) from June 2024 to December 2024? Output one row per date per platform.


### sql_standard

```sql
WITH params AS (
  SELECT
    DATE '2024-06-01' AS start_date,
    DATE '2024-12-31' AS end_date
),
dwm_user_snapshot AS (
  SELECT
    PARSE_DATE('%Y%m%d', CAST(register_date AS STRING)) AS register_date,
    os,
    openid AS userid
  FROM `techland-tencent.dl2.dwm_dl2_full_register_and_active_d_nologinchannel`
  CROSS JOIN params p
  WHERE dtstatdate = p.end_date
    AND register_date BETWEEN CAST(FORMAT_DATE('%Y%m%d', p.start_date) AS INT64)
                          AND CAST(FORMAT_DATE('%Y%m%d', p.end_date) AS INT64)
    AND os != 255
    AND lang_type = '255'
    AND user_type = '255'
  QUALIFY ROW_NUMBER() OVER (
    PARTITION BY openid
    ORDER BY CASE WHEN os = 0 THEN 1 ELSE 0 END ASC, register_date ASC
  ) = 1
),
psn_free_users AS (
  SELECT
    userId AS userid,
    GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate))) AS psn_free_start_date
  FROM `loyal-polymer-136423.mongo_data_prod.dl2_ps_plus_players`
  GROUP BY 1
),
labeled_new_users AS (
  SELECT
    a.register_date,
    a.userid,
    CASE
      WHEN a.os IN (11, 12) AND b.psn_free_start_date <= a.register_date THEN 'PSN Free'
      WHEN a.os IN (11, 12) THEN 'PSN Paid'
      WHEN a.os = 5 THEN 'Steam'
      WHEN a.os IN (2, 21) THEN 'Xbox'
      WHEN a.os NOT IN (2, 5, 11, 12, 21, 255) THEN 'Other'
    END AS platform
  FROM dwm_user_snapshot a
  LEFT JOIN psn_free_users b
    ON a.userid = b.userid
)
SELECT
  platform,
  register_date,
  COUNT(DISTINCT userid) AS user_ucnt
FROM labeled_new_users
WHERE platform IS NOT NULL
GROUP BY ALL
UNION ALL
SELECT
  'overall' AS platform,
  register_date,
  COUNT(DISTINCT userid) AS user_ucnt
FROM dwm_user_snapshot
GROUP BY ALL
ORDER BY register_date, platform
```

---

## #21

**File Name**: 3 PSN report simplified.xlsx

**Date**: 2/19/26

**Sheet Name**: DAU by different platform

**Module Number**: 1

### question_standard

What is the daily active user count by platform (Xbox, Steam, PSN Paid, PSN Free, Other, and overall) from June to December 2024? Output one row per date per platform.


### sql_standard

```sql
WITH params AS (
  SELECT
    DATE '2024-06-01' AS start_date,
    DATE '2024-12-31' AS end_date
),
dwd_user_day AS (
  SELECT
    dtstatdate,
    os,
    openid AS userid
  FROM `techland-tencent.dl2.dwd_dl2_player_active_d`
  CROSS JOIN params p
  WHERE dtstatdate BETWEEN p.start_date AND p.end_date
    AND os != 255
  GROUP BY 1, 2, 3
  QUALIFY CASE
    WHEN os = 0
      THEN MAX(CASE WHEN os != 0 THEN 1 ELSE 0 END) OVER (PARTITION BY dtstatdate, openid) = 0
    ELSE TRUE
  END
),
psn_free_users AS (
  SELECT
    userId AS userid,
    GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate))) AS psn_free_start_date
  FROM `loyal-polymer-136423.mongo_data_prod.dl2_ps_plus_players`
  GROUP BY 1
),
labeled_active_users AS (
  SELECT
    a.dtstatdate,
    a.userid,
    CASE
      WHEN a.os IN (11, 12) AND b.psn_free_start_date <= a.dtstatdate THEN 'PSN Free'
      WHEN a.os IN (11, 12) THEN 'PSN Paid'
      WHEN a.os = 5 THEN 'Steam'
      WHEN a.os IN (2, 21) THEN 'Xbox'
      WHEN a.os NOT IN (2, 5, 11, 12, 21, 255) THEN 'Other'
    END AS platform
  FROM dwd_user_day a
  LEFT JOIN psn_free_users b
    ON a.userid = b.userid
)
SELECT
  platform,
  dtstatdate,
  COUNT(DISTINCT userid) AS user_ucnt
FROM labeled_active_users
WHERE platform IS NOT NULL
GROUP BY ALL
UNION ALL
SELECT
  'overall' AS platform,
  dtstatdate,
  COUNT(DISTINCT userid) AS user_ucnt
FROM dwd_user_day
GROUP BY ALL
ORDER BY dtstatdate, platform;
```



---

## #22

**File Name**: 3 PSN report simplified.xlsx

**Date**: 2/19/26

**Sheet Name**: Progress distribution

**Module Number**: 1

### question_standard

What is the distribution of active user counts by lifetime cumulative progression stages (null, Prolog quest 1-3, Oldtown quest 4-10, Citycenter quest 11+, Finished No NG+, NG+ <=3, NG+ >3) across platforms (PSN Free, PSN Paid, Xbox, Steam, Other) for users active during the period from November 19, 2024 to December 18, 2024? Lifetime progression is measured from each player's registration date to the end of the period and includes New Game Plus activity. Output one row per platform per progression stage.


### sql_standard

```sql
WITH params AS (
  SELECT
    DATE '2024-11-19' AS start_date,
    DATE '2024-12-18' AS end_date
),
campaign_active_users AS (
  SELECT DISTINCT
    openid,
    os
  FROM `techland-tencent.dl2.dwd_dl2_player_active_d`
  CROSS JOIN params p
  WHERE dtstatdate BETWEEN p.start_date AND p.end_date
    AND os != 255
),
user_reg AS (
  SELECT
    openid,
    MIN(PARSE_DATE('%Y%m%d', CAST(register_date AS STRING))) AS register_date
  FROM `techland-tencent.dl2.dwm_dl2_full_register_and_active_d_nologinchannel`
  CROSS JOIN params p
  WHERE dtstatdate = p.end_date
    AND lang_type = '255'
    AND user_type = '255'
  GROUP BY openid
),
psn_free_users AS (
  SELECT
    userId AS openid,
    GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate))) AS psn_free_start_date
  FROM `loyal-polymer-136423.mongo_data_prod.dl2_ps_plus_players`
  GROUP BY 1
),
active_user_platform AS (
  SELECT
    a.openid AS userid,
    r.register_date,
    CASE
      WHEN a.os IN (11, 12) AND psn.psn_free_start_date <= p.end_date THEN 'PSN Free'
      WHEN a.os IN (11, 12) THEN 'PSN Paid'
      WHEN a.os IN (2, 21) THEN 'Xbox'
      WHEN a.os = 5 THEN 'Steam'
      WHEN a.os NOT IN (2, 5, 11, 12, 21, 255) THEN 'Other'
    END AS platform
  FROM campaign_active_users a
  LEFT JOIN user_reg r
    ON a.openid = r.openid
  LEFT JOIN psn_free_users psn
    ON a.openid = psn.openid
  CROSS JOIN params p
  WHERE r.register_date IS NOT NULL
),
active_user_reg AS (
  SELECT DISTINCT
    userid,
    register_date
  FROM active_user_platform
),
quest_info AS (
  SELECT
    u.userid,
    MAX(d.quest_order) AS max_quest_order
  FROM active_user_reg u
  CROSS JOIN params p
  LEFT JOIN `loyal-polymer-136423.telemetry_dl2_prod.quests` t
    ON t.user = u.userid
   AND t.category = 'Main'
   AND DATE(t.timestamp) BETWEEN u.register_date AND p.end_date
  LEFT JOIN `techland-tencent.dl2.dim_quest_objective_info` d
    ON t.quest_id = d.quest_id
  GROUP BY u.userid
),
ngp_info AS (
  SELECT
    u.userid,
    COUNTIF(s.new_game_plus = TRUE) AS ngp_cnt
  FROM active_user_reg u
  CROSS JOIN params p
  LEFT JOIN `loyal-polymer-136423.telemetry_dl2_prod.session_created` s
    ON s.user = u.userid
   AND DATE(s.timestamp) BETWEEN u.register_date AND p.end_date
  GROUP BY u.userid
),
progression_bucket AS (
  SELECT
    u.userid,
    u.platform,
    CASE
      WHEN COALESCE(n.ngp_cnt, 0) > 3 THEN '6 NG+ >3'
      WHEN COALESCE(n.ngp_cnt, 0) > 0 THEN '5 NG+ <=3'
      WHEN COALESCE(q.max_quest_order, 0) >= 21 THEN '4 Finished No NG+'
      WHEN COALESCE(q.max_quest_order, 0) >= 11 THEN '3 Citycenter (quest 11+)'
      WHEN COALESCE(q.max_quest_order, 0) >= 4 THEN '2 Oldtown (quest 4-10)'
      WHEN COALESCE(q.max_quest_order, 0) >= 1 THEN '1 Prolog (quest 1-3)'
      ELSE '0 null'
    END AS progression_segment
  FROM active_user_platform u
  LEFT JOIN quest_info q
    ON u.userid = q.userid
  LEFT JOIN ngp_info n
    ON u.userid = n.userid
  WHERE u.platform IS NOT NULL
)
SELECT
  platform,
  progression_segment AS progression,
  COUNT(DISTINCT userid) AS user_cnt
FROM progression_bucket
GROUP BY platform, progression_segment
ORDER BY
  CASE progression_segment
    WHEN '0 null' THEN 0
    WHEN '1 Prolog (quest 1-3)' THEN 1
    WHEN '2 Oldtown (quest 4-10)' THEN 2
    WHEN '3 Citycenter (quest 11+)' THEN 3
    WHEN '4 Finished No NG+' THEN 4
    WHEN '5 NG+ <=3' THEN 5
    WHEN '6 NG+ >3' THEN 6
    ELSE 99
  END,
  CASE platform
    WHEN 'PSN Free' THEN 1
    WHEN 'PSN Paid' THEN 2
    WHEN 'Xbox' THEN 3
    WHEN 'Steam' THEN 4
    WHEN 'Other' THEN 5
    ELSE 99
  END;
```

---

## #23

**File Name**: 3 PSN report simplified.xlsx

**Date**: 2/19/26

**Sheet Name**: Retention by os

**Module Number**: 1

### question_standard

What are the daily retention rates (D1, D2, D3, D5, D7, D14) for new users by platform from November 19, 2024 to December 31, 2024? Output one row per registration date per platform, with separate columns for D1, D2, D3, D5, D7, and D14 retention rates.


### sql_standard

```sql
WITH params AS (
  SELECT
    DATE '2024-11-19' AS start_date,
    DATE '2024-12-31' AS end_date
),
psn_free_users AS (
  SELECT
    userId AS userid,
    GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate))) AS psn_free_start_date
  FROM `loyal-polymer-136423.mongo_data_prod.dl2_ps_plus_players`
  GROUP BY 1
),
dwm_user_snapshot AS (
  SELECT
    PARSE_DATE('%Y%m%d', CAST(register_date AS STRING)) AS register_date,
    os,
    openid AS userid
  FROM `techland-tencent.dl2.dwm_dl2_full_register_and_active_d_nologinchannel`
  CROSS JOIN params p
  WHERE dtstatdate = p.end_date
    AND register_date BETWEEN CAST(FORMAT_DATE('%Y%m%d', p.start_date) AS INT64)
                          AND CAST(FORMAT_DATE('%Y%m%d', p.end_date) AS INT64)
    AND os != 255
    AND lang_type = '255'
    AND user_type = '255'
  QUALIFY ROW_NUMBER() OVER (
    PARTITION BY openid
    ORDER BY CASE WHEN os = 0 THEN 1 ELSE 0 END ASC, register_date ASC
  ) = 1
),
cohort AS (
  SELECT DISTINCT
    a.register_date,
    a.userid,
    CASE
      WHEN a.os IN (11, 12) AND b.psn_free_start_date <= a.register_date THEN 'PSN Free'
      WHEN a.os IN (11, 12) THEN 'PSN Paid'
      WHEN a.os = 5 THEN 'Steam'
      WHEN a.os IN (2, 21) THEN 'Xbox'
      WHEN a.os NOT IN (2, 5, 11, 12, 21, 255) THEN 'Other'
    END AS platform
  FROM dwm_user_snapshot a
  LEFT JOIN psn_free_users b
    ON a.userid = b.userid
  WHERE CASE
      WHEN a.os IN (11, 12) AND b.psn_free_start_date <= a.register_date THEN 'PSN Free'
      WHEN a.os IN (11, 12) THEN 'PSN Paid'
      WHEN a.os = 5 THEN 'Steam'
      WHEN a.os IN (2, 21) THEN 'Xbox'
      WHEN a.os NOT IN (2, 5, 11, 12, 21, 255) THEN 'Other'
    END IS NOT NULL
),
dwd_active AS (
  SELECT DISTINCT
    dtstatdate AS activity_date,
    openid AS userid
  FROM `techland-tencent.dl2.dwd_dl2_player_active_d`
  CROSS JOIN params p
  WHERE dtstatdate BETWEEN p.start_date AND DATE_ADD(p.end_date, INTERVAL 14 DAY)
    AND os != 255
),
retention_flag AS (
  SELECT
    c.register_date,
    c.platform,
    c.userid,
    MAX(IF(a.activity_date = DATE_ADD(c.register_date, INTERVAL 1 DAY), 1, 0)) AS retained_d1,
    MAX(IF(a.activity_date = DATE_ADD(c.register_date, INTERVAL 2 DAY), 1, 0)) AS retained_d2,
    MAX(IF(a.activity_date = DATE_ADD(c.register_date, INTERVAL 3 DAY), 1, 0)) AS retained_d3,
    MAX(IF(a.activity_date = DATE_ADD(c.register_date, INTERVAL 5 DAY), 1, 0)) AS retained_d5,
    MAX(IF(a.activity_date = DATE_ADD(c.register_date, INTERVAL 7 DAY), 1, 0)) AS retained_d7,
    MAX(IF(a.activity_date = DATE_ADD(c.register_date, INTERVAL 14 DAY), 1, 0)) AS retained_d14
  FROM cohort c
  LEFT JOIN dwd_active a
    ON c.userid = a.userid
   AND a.activity_date BETWEEN DATE_ADD(c.register_date, INTERVAL 1 DAY)
                           AND DATE_ADD(c.register_date, INTERVAL 14 DAY)
  GROUP BY c.register_date, c.platform, c.userid
)
SELECT
  register_date,
  platform,
  SAFE_DIVIDE(SUM(retained_d1), COUNT(DISTINCT userid)) AS d1_retention_rate,
  SAFE_DIVIDE(SUM(retained_d2), COUNT(DISTINCT userid)) AS d2_retention_rate,
  SAFE_DIVIDE(SUM(retained_d3), COUNT(DISTINCT userid)) AS d3_retention_rate,
  SAFE_DIVIDE(SUM(retained_d5), COUNT(DISTINCT userid)) AS d5_retention_rate,
  SAFE_DIVIDE(SUM(retained_d7), COUNT(DISTINCT userid)) AS d7_retention_rate,
  SAFE_DIVIDE(SUM(retained_d14), COUNT(DISTINCT userid)) AS d14_retention_rate
FROM retention_flag
GROUP BY ALL
ORDER BY 1, 2
;
```

---

## #24

**File Name**: 3 PSN report simplified.xlsx

**Date**: 2/19/26

**Sheet Name**: PR&ARPPU by os

**Module Number**: 1

### question_standard

What is the daily Active players, Pay Rate and ARPPU by platform from November 19, 2024 to December 31, 2024? Output one row per date per platform.


### sql_standard

```sql
WITH params AS (
  SELECT
    DATE '2024-11-19' AS start_date,
    DATE '2024-12-31' AS end_date
),
dwd_user_day AS (
  SELECT
    dtstatdate,
    os,
    openid AS userid
  FROM `techland-tencent.dl2.dwd_dl2_player_active_d`
  CROSS JOIN params p
  WHERE dtstatdate BETWEEN p.start_date AND p.end_date
    AND os != 255
  GROUP BY 1, 2, 3
),
psn_free_users AS (
  SELECT
    userId AS userid,
    GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate))) AS psn_free_start_date
  FROM `loyal-polymer-136423.mongo_data_prod.dl2_ps_plus_players`
  GROUP BY 1
),
active_labeled AS (
  SELECT DISTINCT
    a.dtstatdate,
    a.userid,
    CASE
      WHEN a.os IN (11, 12) AND b.psn_free_start_date <= a.dtstatdate THEN 'PSN Free'
      WHEN a.os IN (11, 12) THEN 'PSN Paid'
      WHEN a.os = 5 THEN 'Steam'
      WHEN a.os IN (2, 21) THEN 'Xbox'
      WHEN a.os NOT IN (2, 5, 11, 12, 21, 255) THEN 'Other'
    END AS platform
  FROM dwd_user_day a
  LEFT JOIN psn_free_users b
    ON a.userid = b.userid
),
pay_tab AS (
  SELECT
    dtstatdate,
    CAST(user AS STRING) AS userid,
    SUM(topup_usd) AS total_topup_usd
  FROM `techland-tencent.analytics_prod.ods_dl2_igc_d`
  CROSS JOIN params p
  WHERE dtstatdate BETWEEN p.start_date AND p.end_date
    AND topup_usd > 0
    AND category = 'DL Points'
  GROUP BY dtstatdate, CAST(user AS STRING)
),
daily_platform AS (
  SELECT
    a.dtstatdate,
    a.platform,
    COUNT(DISTINCT a.userid) AS active_players,
    COUNT(DISTINCT IF(p.total_topup_usd > 0, a.userid, NULL)) AS payers,
    SUM(COALESCE(p.total_topup_usd, 0)) AS revenue_usd
  FROM active_labeled a
  LEFT JOIN pay_tab p
    ON a.dtstatdate = p.dtstatdate
   AND a.userid = p.userid
  WHERE a.platform IS NOT NULL
  GROUP BY a.dtstatdate, a.platform
)
SELECT
  dtstatdate,
  platform,
  active_players,
  SAFE_DIVIDE(payers, active_players) AS pay_rate,
  SAFE_DIVIDE(revenue_usd, payers) AS arppu
FROM daily_platform
ORDER BY dtstatdate, platform;
```

---

## #25

**File Name**: 4 KPI Estimation simplified.xlsx

**Date**: 2/19/26

**Sheet Name**: Sheet1

**Module Number**: 1

### question_standard

How do player engagement and monetization metrics (including active players, payer rates, and ARPPU by tier) compare across different game events from PayDay Crossover (2024-10-30 to 2024-11-05) and Winter Tales 2024 (2024/12/10-2025/01/02) across platforms (PSN Free, PSN Paid, Xbox, Steam, Other)? Output one row per event per platform, aggregated over each event period. PSN Free / PSN Paid is evaluated at each event's own end date, while payer tiers and revenue are computed within the same event window and attached back to event-active platforms.

**Column Specification:** Use column name `tier` for the payer tier classification with the following format:
- 'Tier1: <$5' (<5 USD)
- 'Tier2: <$20' (5-19.99 USD)
- 'Tier3: <$50' (20-49.99 USD)
- 'Tier4: >=$50' (≥50 USD)


### sql_standard

```sql
WITH events AS (
  SELECT 'PayDay Crossover 2024' AS event_name, DATE '2024-10-30' AS ev_start, DATE '2024-11-05' AS ev_end UNION ALL
  SELECT 'Winter Tales 2024', DATE '2024-12-10', DATE '2025-01-02'
),
psn_free_users AS (
  SELECT
    userId AS openid,
    GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate))) AS psn_free_start_date
  FROM `loyal-polymer-136423.mongo_data_prod.dl2_ps_plus_players`
  GROUP BY 1
),
event_active AS (
  SELECT DISTINCT
    e.event_name,
    e.ev_start,
    e.ev_end,
    a.openid,
    a.os
  FROM events e
  JOIN `techland-tencent.dl2.dwd_dl2_player_active_d` a
    ON a.dtstatdate BETWEEN e.ev_start AND e.ev_end
  WHERE a.os != 255
),
event_active_platform AS (
  SELECT DISTINCT
    e.event_name,
    e.ev_start,
    e.ev_end,
    e.openid,
    CASE
      WHEN e.os IN (11, 12) AND f.psn_free_start_date <= e.ev_end THEN 'PSN Free'
      WHEN e.os IN (11, 12) THEN 'PSN Paid'
      WHEN e.os IN (2, 21) THEN 'Xbox'
      WHEN e.os = 5 THEN 'Steam'
      WHEN e.os = 0 THEN NULL
      WHEN e.os NOT IN (2, 5, 11, 12, 21, 255) THEN 'Other'
    END AS platform
  FROM event_active e
  LEFT JOIN psn_free_users f
    ON e.openid = f.openid
),
event_user_revenue AS (
  SELECT
    e.event_name,
    ig.user AS openid,
    SUM(ig.topup_usd) AS total_topup_usd
  FROM events e
  JOIN `techland-tencent.analytics_prod.ods_dl2_igc_d` ig
    ON ig.dtstatdate BETWEEN e.ev_start AND e.ev_end
  WHERE ig.topup_usd > 0
    AND ig.category = 'DL Points'
  GROUP BY 1, 2
),
payer_revenue AS (
  SELECT
    a.event_name,
    a.platform,
    a.openid,
    r.total_topup_usd,
    CASE
      WHEN r.total_topup_usd < 5 THEN 'Tier1: <$5'
      WHEN r.total_topup_usd < 20 THEN 'Tier2: <$20'
      WHEN r.total_topup_usd < 50 THEN 'Tier3: <$50'
      WHEN r.total_topup_usd >= 50 THEN 'Tier4: >=$50'
    END AS tier
  FROM event_active_platform a
  LEFT JOIN event_user_revenue r
    ON a.event_name = r.event_name
   AND a.openid = r.openid
  WHERE a.platform IS NOT NULL
)
SELECT
  event_name,
  platform,
  COUNT(DISTINCT openid) AS active_users,
  SAFE_DIVIDE(COUNT(DISTINCT IF(total_topup_usd > 0, openid, NULL)), COUNT(DISTINCT openid)) AS pay_rate,
  SAFE_DIVIDE(SUM(COALESCE(total_topup_usd, 0)), NULLIF(COUNT(DISTINCT IF(total_topup_usd > 0, openid, NULL)), 0)) AS arppu,
  SUM(COALESCE(total_topup_usd, 0)) AS total_revenue,
  COUNT(DISTINCT IF(tier = 'Tier1: <$5', openid, NULL)) AS tier1_payers,
  COUNT(DISTINCT IF(tier = 'Tier2: <$20', openid, NULL)) AS tier2_payers,
  COUNT(DISTINCT IF(tier = 'Tier3: <$50', openid, NULL)) AS tier3_payers,
  COUNT(DISTINCT IF(tier = 'Tier4: >=$50', openid, NULL)) AS tier4_payers
FROM payer_revenue
GROUP BY event_name, platform
ORDER BY event_name, platform;
```

---

## #26

**File Name**: 5 Winter Tales 2024 - simplified.xlsx

**Date**: 2/19/26

**Module Number**: 1

### question_standard

What are the player engagement and monetization metrics for DL2 players active during the non-event period from November 21 to December 9, 2024 (19 days)? Output two columns: `period_stats` in the first column and `Non-event period (2024/11/21-2024/12/09, 19 days)` in the second column. The first column should list the metric item names. Include activity-layer metrics, 30-day DLP-tier metrics, and their related ratios, payer counts, pay rates, and ARPPU.

Activity layer is defined by total historical login days: free = PSN free; new <= 7 total active days; regular = 8-30 total active days; core = >30 total active days.

**Column Specification:** Use column name `s_dlp_30d_layer` for the 30-day DLP tier classification with the following format:
- 'No Topup' (0 USD)
- 'Tier1' (>0 and ≤5 USD)
- 'Tier2' (>5 and ≤20 USD)
- 'Tier3' (>20 and ≤50 USD)
- 'Tier4' (>50 USD)


### sql_standard

```sql
WITH params AS (
  SELECT
    DATE '2024-11-21' AS start_date,
    DATE '2024-12-09' AS end_date
),
active_users AS (
  SELECT
    openid AS s_user,
    MIN(register_date) AS register_date,
    MAX(total_login_days) AS total_login_days
  FROM `techland-tencent.dl2.dwm_dl2_full_register_and_active_d_nologinchannel`
  CROSS JOIN params p
  WHERE dtstatdate = p.end_date
    AND INSTR(SUBSTR(cbitmap, 1, DATE_DIFF(p.end_date, p.start_date, DAY) + 1), '1') > 0
    AND os != 255
    AND lang_type = '255'
    AND user_type = '255'
  GROUP BY openid
),
psn_free_users AS (
  SELECT
    userId AS s_user,
    GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate))) AS psn_free_start_date
  FROM `loyal-polymer-136423.mongo_data_prod.dl2_ps_plus_players`
  GROUP BY 1
),
dlp_30d AS (
  SELECT
    user AS s_user,
    SUM(topup_usd) AS f_topup_usd_30d
  FROM `techland-tencent.analytics_prod.ods_dl2_igc_d`
  CROSS JOIN params p
  WHERE dtstatdate BETWEEN DATE_SUB(p.end_date, INTERVAL 29 DAY) AND p.end_date
    AND topup_usd > 0
    AND category = 'DL Points'
  GROUP BY user
),
period_topup AS (
  SELECT
    user AS s_user,
    SUM(topup_usd) AS f_topup_usd_period
  FROM `techland-tencent.analytics_prod.ods_dl2_igc_d`
  CROSS JOIN params p
  WHERE dtstatdate BETWEEN p.start_date AND p.end_date
    AND topup_usd > 0
    AND category = 'DL Points'
  GROUP BY user
),
player_base AS (
  SELECT
    a.s_user,
    CASE
      WHEN f.psn_free_start_date <= prm.end_date THEN 'free'
      WHEN a.total_login_days <= 7 THEN 'new'
      WHEN a.total_login_days <= 30 THEN 'regular'
      ELSE 'core'
    END AS activity_layer,
    CASE
      WHEN COALESCE(d30.f_topup_usd_30d, 0) = 0 THEN 'No Topup'
      WHEN d30.f_topup_usd_30d <= 5 THEN 'Tier1'
      WHEN d30.f_topup_usd_30d <= 20 THEN 'Tier2'
      WHEN d30.f_topup_usd_30d <= 50 THEN 'Tier3'
      ELSE 'Tier4'
    END AS s_dlp_30d_layer,
    CASE
      WHEN PARSE_DATE('%Y%m%d', CAST(a.register_date AS STRING)) BETWEEN prm.start_date AND prm.end_date THEN 1
      ELSE 0
    END AS is_new_registration,
    COALESCE(pt.f_topup_usd_period, 0) AS f_topup_usd_period
  FROM active_users a
  LEFT JOIN psn_free_users f ON a.s_user = f.s_user
  LEFT JOIN dlp_30d d30 ON a.s_user = d30.s_user
  LEFT JOIN period_topup pt ON a.s_user = pt.s_user
  CROSS JOIN params prm
),
metrics AS (
  SELECT
    CAST(COUNT(DISTINCT s_user) AS FLOAT64) AS active_players,
    CAST(COUNT(DISTINCT IF(is_new_registration = 1, s_user, NULL)) AS FLOAT64) AS new_register_players,
    CAST(COUNT(DISTINCT IF(activity_layer = 'free', s_user, NULL)) AS FLOAT64) AS free_players,
    CAST(COUNT(DISTINCT IF(activity_layer = 'new', s_user, NULL)) AS FLOAT64) AS new_players,
    CAST(COUNT(DISTINCT IF(activity_layer = 'regular', s_user, NULL)) AS FLOAT64) AS regular_players,
    CAST(COUNT(DISTINCT IF(activity_layer = 'core', s_user, NULL)) AS FLOAT64) AS core_players,
    CAST(COUNT(DISTINCT IF(s_dlp_30d_layer = 'No Topup', s_user, NULL)) AS FLOAT64) AS no_topup_players,
    CAST(COUNT(DISTINCT IF(s_dlp_30d_layer = 'Tier1', s_user, NULL)) AS FLOAT64) AS tier1_players,
    CAST(COUNT(DISTINCT IF(s_dlp_30d_layer = 'Tier2', s_user, NULL)) AS FLOAT64) AS tier2_players,
    CAST(COUNT(DISTINCT IF(s_dlp_30d_layer = 'Tier3', s_user, NULL)) AS FLOAT64) AS tier3_players,
    CAST(COUNT(DISTINCT IF(s_dlp_30d_layer = 'Tier4', s_user, NULL)) AS FLOAT64) AS tier4_players,
    SAFE_DIVIDE(COUNT(DISTINCT IF(is_new_registration = 1, s_user, NULL)), COUNT(DISTINCT s_user)) AS new_register_players_ratio,
    SAFE_DIVIDE(COUNT(DISTINCT IF(activity_layer = 'free', s_user, NULL)), COUNT(DISTINCT s_user)) AS free_players_ratio,
    SAFE_DIVIDE(COUNT(DISTINCT IF(activity_layer = 'new', s_user, NULL)), COUNT(DISTINCT s_user)) AS new_players_ratio,
    SAFE_DIVIDE(COUNT(DISTINCT IF(activity_layer = 'regular', s_user, NULL)), COUNT(DISTINCT s_user)) AS regular_players_ratio,
    SAFE_DIVIDE(COUNT(DISTINCT IF(activity_layer = 'core', s_user, NULL)), COUNT(DISTINCT s_user)) AS core_players_ratio,
    SAFE_DIVIDE(COUNT(DISTINCT IF(s_dlp_30d_layer = 'No Topup', s_user, NULL)), COUNT(DISTINCT s_user)) AS no_topup_players_ratio,
    SAFE_DIVIDE(COUNT(DISTINCT IF(s_dlp_30d_layer = 'Tier1', s_user, NULL)), COUNT(DISTINCT s_user)) AS tier1_players_ratio,
    SAFE_DIVIDE(COUNT(DISTINCT IF(s_dlp_30d_layer = 'Tier2', s_user, NULL)), COUNT(DISTINCT s_user)) AS tier2_players_ratio,
    SAFE_DIVIDE(COUNT(DISTINCT IF(s_dlp_30d_layer = 'Tier3', s_user, NULL)), COUNT(DISTINCT s_user)) AS tier3_players_ratio,
    SAFE_DIVIDE(COUNT(DISTINCT IF(s_dlp_30d_layer = 'Tier4', s_user, NULL)), COUNT(DISTINCT s_user)) AS tier4_players_ratio,
    CAST(COUNT(DISTINCT IF(f_topup_usd_period > 0, s_user, NULL)) AS FLOAT64) AS active_payers,
    CAST(COUNT(DISTINCT IF(f_topup_usd_period > 0 AND is_new_registration = 1, s_user, NULL)) AS FLOAT64) AS new_register_payers,
    CAST(COUNT(DISTINCT IF(f_topup_usd_period > 0 AND activity_layer = 'free', s_user, NULL)) AS FLOAT64) AS free_payers,
    CAST(COUNT(DISTINCT IF(f_topup_usd_period > 0 AND activity_layer = 'new', s_user, NULL)) AS FLOAT64) AS new_payers,
    CAST(COUNT(DISTINCT IF(f_topup_usd_period > 0 AND activity_layer = 'regular', s_user, NULL)) AS FLOAT64) AS regular_payers,
    CAST(COUNT(DISTINCT IF(f_topup_usd_period > 0 AND activity_layer = 'core', s_user, NULL)) AS FLOAT64) AS core_payers,
    CAST(COUNT(DISTINCT IF(f_topup_usd_period > 0 AND s_dlp_30d_layer = 'Tier1', s_user, NULL)) AS FLOAT64) AS tier1_payers,
    CAST(COUNT(DISTINCT IF(f_topup_usd_period > 0 AND s_dlp_30d_layer = 'Tier2', s_user, NULL)) AS FLOAT64) AS tier2_payers,
    CAST(COUNT(DISTINCT IF(f_topup_usd_period > 0 AND s_dlp_30d_layer = 'Tier3', s_user, NULL)) AS FLOAT64) AS tier3_payers,
    CAST(COUNT(DISTINCT IF(f_topup_usd_period > 0 AND s_dlp_30d_layer = 'Tier4', s_user, NULL)) AS FLOAT64) AS tier4_payers,
    SAFE_DIVIDE(COUNT(DISTINCT IF(f_topup_usd_period > 0 AND is_new_registration = 1, s_user, NULL)), COUNT(DISTINCT IF(f_topup_usd_period > 0, s_user, NULL))) AS new_register_payers_ratio,
    SAFE_DIVIDE(COUNT(DISTINCT IF(f_topup_usd_period > 0 AND activity_layer = 'free', s_user, NULL)), COUNT(DISTINCT IF(f_topup_usd_period > 0, s_user, NULL))) AS free_payers_ratio,
    SAFE_DIVIDE(COUNT(DISTINCT IF(f_topup_usd_period > 0 AND activity_layer = 'new', s_user, NULL)), COUNT(DISTINCT IF(f_topup_usd_period > 0, s_user, NULL))) AS new_payers_ratio,
    SAFE_DIVIDE(COUNT(DISTINCT IF(f_topup_usd_period > 0 AND activity_layer = 'regular', s_user, NULL)), COUNT(DISTINCT IF(f_topup_usd_period > 0, s_user, NULL))) AS regular_payers_ratio,
    SAFE_DIVIDE(COUNT(DISTINCT IF(f_topup_usd_period > 0 AND activity_layer = 'core', s_user, NULL)), COUNT(DISTINCT IF(f_topup_usd_period > 0, s_user, NULL))) AS core_payers_ratio,
    CAST(SUM(f_topup_usd_period) AS FLOAT64) AS active_usd,
    CAST(SUM(IF(is_new_registration = 1, f_topup_usd_period, 0)) AS FLOAT64) AS new_register_usd,
    CAST(SUM(IF(activity_layer = 'free', f_topup_usd_period, 0)) AS FLOAT64) AS free_usd,
    CAST(SUM(IF(activity_layer = 'new', f_topup_usd_period, 0)) AS FLOAT64) AS new_usd,
    CAST(SUM(IF(activity_layer = 'regular', f_topup_usd_period, 0)) AS FLOAT64) AS regular_usd,
    CAST(SUM(IF(activity_layer = 'core', f_topup_usd_period, 0)) AS FLOAT64) AS core_usd,
    CAST(SUM(IF(s_dlp_30d_layer = 'Tier1', f_topup_usd_period, 0)) AS FLOAT64) AS tier1_usd,
    CAST(SUM(IF(s_dlp_30d_layer = 'Tier2', f_topup_usd_period, 0)) AS FLOAT64) AS tier2_usd,
    CAST(SUM(IF(s_dlp_30d_layer = 'Tier3', f_topup_usd_period, 0)) AS FLOAT64) AS tier3_usd,
    CAST(SUM(IF(s_dlp_30d_layer = 'Tier4', f_topup_usd_period, 0)) AS FLOAT64) AS tier4_usd,
    SAFE_DIVIDE(SUM(IF(is_new_registration = 1, f_topup_usd_period, 0)), SUM(f_topup_usd_period)) AS new_register_usd_ratio,
    SAFE_DIVIDE(SUM(IF(activity_layer = 'free', f_topup_usd_period, 0)), SUM(f_topup_usd_period)) AS free_usd_ratio,
    SAFE_DIVIDE(SUM(IF(activity_layer = 'new', f_topup_usd_period, 0)), SUM(f_topup_usd_period)) AS new_usd_ratio,
    SAFE_DIVIDE(SUM(IF(activity_layer = 'regular', f_topup_usd_period, 0)), SUM(f_topup_usd_period)) AS regular_usd_ratio,
    SAFE_DIVIDE(SUM(IF(activity_layer = 'core', f_topup_usd_period, 0)), SUM(f_topup_usd_period)) AS core_usd_ratio,
    SAFE_DIVIDE(SUM(IF(s_dlp_30d_layer = 'Tier1', f_topup_usd_period, 0)), SUM(f_topup_usd_period)) AS tier1_usd_ratio,
    SAFE_DIVIDE(SUM(IF(s_dlp_30d_layer = 'Tier2', f_topup_usd_period, 0)), SUM(f_topup_usd_period)) AS tier2_usd_ratio,
    SAFE_DIVIDE(SUM(IF(s_dlp_30d_layer = 'Tier3', f_topup_usd_period, 0)), SUM(f_topup_usd_period)) AS tier3_usd_ratio,
    SAFE_DIVIDE(SUM(IF(s_dlp_30d_layer = 'Tier4', f_topup_usd_period, 0)), SUM(f_topup_usd_period)) AS tier4_usd_ratio,
    SAFE_DIVIDE(COUNT(DISTINCT IF(f_topup_usd_period > 0, s_user, NULL)), COUNT(DISTINCT s_user)) AS pay_rate,
    SAFE_DIVIDE(COUNT(DISTINCT IF(f_topup_usd_period > 0 AND is_new_registration = 1, s_user, NULL)), COUNT(DISTINCT IF(is_new_registration = 1, s_user, NULL))) AS new_register_pay_rate,
    SAFE_DIVIDE(COUNT(DISTINCT IF(f_topup_usd_period > 0 AND activity_layer = 'free', s_user, NULL)), COUNT(DISTINCT IF(activity_layer = 'free', s_user, NULL))) AS free_pay_rate,
    SAFE_DIVIDE(COUNT(DISTINCT IF(f_topup_usd_period > 0 AND activity_layer = 'new', s_user, NULL)), COUNT(DISTINCT IF(activity_layer = 'new', s_user, NULL))) AS new_pay_rate,
    SAFE_DIVIDE(COUNT(DISTINCT IF(f_topup_usd_period > 0 AND activity_layer = 'regular', s_user, NULL)), COUNT(DISTINCT IF(activity_layer = 'regular', s_user, NULL))) AS regular_pay_rate,
    SAFE_DIVIDE(COUNT(DISTINCT IF(f_topup_usd_period > 0 AND activity_layer = 'core', s_user, NULL)), COUNT(DISTINCT IF(activity_layer = 'core', s_user, NULL))) AS core_pay_rate,
    SAFE_DIVIDE(COUNT(DISTINCT IF(f_topup_usd_period > 0 AND s_dlp_30d_layer = 'Tier1', s_user, NULL)), COUNT(DISTINCT IF(s_dlp_30d_layer = 'Tier1', s_user, NULL))) AS tier1_pay_rate,
    SAFE_DIVIDE(COUNT(DISTINCT IF(f_topup_usd_period > 0 AND s_dlp_30d_layer = 'Tier2', s_user, NULL)), COUNT(DISTINCT IF(s_dlp_30d_layer = 'Tier2', s_user, NULL))) AS tier2_pay_rate,
    SAFE_DIVIDE(COUNT(DISTINCT IF(f_topup_usd_period > 0 AND s_dlp_30d_layer = 'Tier3', s_user, NULL)), COUNT(DISTINCT IF(s_dlp_30d_layer = 'Tier3', s_user, NULL))) AS tier3_pay_rate,
    SAFE_DIVIDE(COUNT(DISTINCT IF(f_topup_usd_period > 0 AND s_dlp_30d_layer = 'Tier4', s_user, NULL)), COUNT(DISTINCT IF(s_dlp_30d_layer = 'Tier4', s_user, NULL))) AS tier4_pay_rate,
    SAFE_DIVIDE(SUM(f_topup_usd_period), COUNT(DISTINCT IF(f_topup_usd_period > 0, s_user, NULL))) AS active_arppu,
    SAFE_DIVIDE(SUM(IF(is_new_registration = 1, f_topup_usd_period, 0)), COUNT(DISTINCT IF(f_topup_usd_period > 0 AND is_new_registration = 1, s_user, NULL))) AS new_register_arppu,
    SAFE_DIVIDE(SUM(IF(activity_layer = 'free', f_topup_usd_period, 0)), COUNT(DISTINCT IF(f_topup_usd_period > 0 AND activity_layer = 'free', s_user, NULL))) AS free_arppu,
    SAFE_DIVIDE(SUM(IF(activity_layer = 'new', f_topup_usd_period, 0)), COUNT(DISTINCT IF(f_topup_usd_period > 0 AND activity_layer = 'new', s_user, NULL))) AS new_arppu,
    SAFE_DIVIDE(SUM(IF(activity_layer = 'regular', f_topup_usd_period, 0)), COUNT(DISTINCT IF(f_topup_usd_period > 0 AND activity_layer = 'regular', s_user, NULL))) AS regular_arppu,
    SAFE_DIVIDE(SUM(IF(activity_layer = 'core', f_topup_usd_period, 0)), COUNT(DISTINCT IF(f_topup_usd_period > 0 AND activity_layer = 'core', s_user, NULL))) AS core_arppu,
    SAFE_DIVIDE(SUM(IF(s_dlp_30d_layer = 'Tier1', f_topup_usd_period, 0)), COUNT(DISTINCT IF(f_topup_usd_period > 0 AND s_dlp_30d_layer = 'Tier1', s_user, NULL))) AS tier1_arppu,
    SAFE_DIVIDE(SUM(IF(s_dlp_30d_layer = 'Tier2', f_topup_usd_period, 0)), COUNT(DISTINCT IF(f_topup_usd_period > 0 AND s_dlp_30d_layer = 'Tier2', s_user, NULL))) AS tier2_arppu,
    SAFE_DIVIDE(SUM(IF(s_dlp_30d_layer = 'Tier3', f_topup_usd_period, 0)), COUNT(DISTINCT IF(f_topup_usd_period > 0 AND s_dlp_30d_layer = 'Tier3', s_user, NULL))) AS tier3_arppu,
    SAFE_DIVIDE(SUM(IF(s_dlp_30d_layer = 'Tier4', f_topup_usd_period, 0)), COUNT(DISTINCT IF(f_topup_usd_period > 0 AND s_dlp_30d_layer = 'Tier4', s_user, NULL))) AS tier4_arppu
  FROM player_base
),
metric_rows AS (
  SELECT 1 AS ord, 'active_players' AS metric_name, active_players AS metric_value FROM metrics UNION ALL
  SELECT 2, 'new_register_players', new_register_players FROM metrics UNION ALL
  SELECT 3, 'free_players', free_players FROM metrics UNION ALL
  SELECT 4, 'new_players', new_players FROM metrics UNION ALL
  SELECT 5, 'regular_players', regular_players FROM metrics UNION ALL
  SELECT 6, 'core_players', core_players FROM metrics UNION ALL
  SELECT 7, 'no_topup_players', no_topup_players FROM metrics UNION ALL
  SELECT 8, 'tier1_players', tier1_players FROM metrics UNION ALL
  SELECT 9, 'tier2_players', tier2_players FROM metrics UNION ALL
  SELECT 10, 'tier3_players', tier3_players FROM metrics UNION ALL
  SELECT 11, 'tier4_players', tier4_players FROM metrics UNION ALL
  SELECT 12, 'new_register_players_ratio', new_register_players_ratio FROM metrics UNION ALL
  SELECT 13, 'free_players_ratio', free_players_ratio FROM metrics UNION ALL
  SELECT 14, 'new_players_ratio', new_players_ratio FROM metrics UNION ALL
  SELECT 15, 'regular_players_ratio', regular_players_ratio FROM metrics UNION ALL
  SELECT 16, 'core_players_ratio', core_players_ratio FROM metrics UNION ALL
  SELECT 17, 'no_topup_players_ratio', no_topup_players_ratio FROM metrics UNION ALL
  SELECT 18, 'tier1_players_ratio', tier1_players_ratio FROM metrics UNION ALL
  SELECT 19, 'tier2_players_ratio', tier2_players_ratio FROM metrics UNION ALL
  SELECT 20, 'tier3_players_ratio', tier3_players_ratio FROM metrics UNION ALL
  SELECT 21, 'tier4_players_ratio', tier4_players_ratio FROM metrics UNION ALL
  SELECT 22, 'active_payers', active_payers FROM metrics UNION ALL
  SELECT 23, 'new_register_payers', new_register_payers FROM metrics UNION ALL
  SELECT 24, 'free_payers', free_payers FROM metrics UNION ALL
  SELECT 25, 'new_payers', new_payers FROM metrics UNION ALL
  SELECT 26, 'regular_payers', regular_payers FROM metrics UNION ALL
  SELECT 27, 'core_payers', core_payers FROM metrics UNION ALL
  SELECT 28, 'tier1_payers', tier1_payers FROM metrics UNION ALL
  SELECT 29, 'tier2_payers', tier2_payers FROM metrics UNION ALL
  SELECT 30, 'tier3_payers', tier3_payers FROM metrics UNION ALL
  SELECT 31, 'tier4_payers', tier4_payers FROM metrics UNION ALL
  SELECT 32, 'new_register_payers_ratio', new_register_payers_ratio FROM metrics UNION ALL
  SELECT 33, 'free_payers_ratio', free_payers_ratio FROM metrics UNION ALL
  SELECT 34, 'new_payers_ratio', new_payers_ratio FROM metrics UNION ALL
  SELECT 35, 'regular_payers_ratio', regular_payers_ratio FROM metrics UNION ALL
  SELECT 36, 'core_payers_ratio', core_payers_ratio FROM metrics UNION ALL
  SELECT 37, 'active_usd', active_usd FROM metrics UNION ALL
  SELECT 38, 'new_register_usd', new_register_usd FROM metrics UNION ALL
  SELECT 39, 'free_usd', free_usd FROM metrics UNION ALL
  SELECT 40, 'new_usd', new_usd FROM metrics UNION ALL
  SELECT 41, 'regular_usd', regular_usd FROM metrics UNION ALL
  SELECT 42, 'core_usd', core_usd FROM metrics UNION ALL
  SELECT 43, 'tier1_usd', tier1_usd FROM metrics UNION ALL
  SELECT 44, 'tier2_usd', tier2_usd FROM metrics UNION ALL
  SELECT 45, 'tier3_usd', tier3_usd FROM metrics UNION ALL
  SELECT 46, 'tier4_usd', tier4_usd FROM metrics UNION ALL
  SELECT 47, 'new_register_usd_ratio', new_register_usd_ratio FROM metrics UNION ALL
  SELECT 48, 'free_usd_ratio', free_usd_ratio FROM metrics UNION ALL
  SELECT 49, 'new_usd_ratio', new_usd_ratio FROM metrics UNION ALL
  SELECT 50, 'regular_usd_ratio', regular_usd_ratio FROM metrics UNION ALL
  SELECT 51, 'core_usd_ratio', core_usd_ratio FROM metrics UNION ALL
  SELECT 52, 'tier1_usd_ratio', tier1_usd_ratio FROM metrics UNION ALL
  SELECT 53, 'tier2_usd_ratio', tier2_usd_ratio FROM metrics UNION ALL
  SELECT 54, 'tier3_usd_ratio', tier3_usd_ratio FROM metrics UNION ALL
  SELECT 55, 'tier4_usd_ratio', tier4_usd_ratio FROM metrics UNION ALL
  SELECT 56, 'pay_rate', pay_rate FROM metrics UNION ALL
  SELECT 57, 'new_register_pay_rate', new_register_pay_rate FROM metrics UNION ALL
  SELECT 58, 'free_pay_rate', free_pay_rate FROM metrics UNION ALL
  SELECT 59, 'new_pay_rate', new_pay_rate FROM metrics UNION ALL
  SELECT 60, 'regular_pay_rate', regular_pay_rate FROM metrics UNION ALL
  SELECT 61, 'core_pay_rate', core_pay_rate FROM metrics UNION ALL
  SELECT 62, 'tier1_pay_rate', tier1_pay_rate FROM metrics UNION ALL
  SELECT 63, 'tier2_pay_rate', tier2_pay_rate FROM metrics UNION ALL
  SELECT 64, 'tier3_pay_rate', tier3_pay_rate FROM metrics UNION ALL
  SELECT 65, 'tier4_pay_rate', tier4_pay_rate FROM metrics UNION ALL
  SELECT 66, 'active_arppu', active_arppu FROM metrics UNION ALL
  SELECT 67, 'new_register_arppu', new_register_arppu FROM metrics UNION ALL
  SELECT 68, 'free_arppu', free_arppu FROM metrics UNION ALL
  SELECT 69, 'new_arppu', new_arppu FROM metrics UNION ALL
  SELECT 70, 'regular_arppu', regular_arppu FROM metrics UNION ALL
  SELECT 71, 'core_arppu', core_arppu FROM metrics UNION ALL
  SELECT 72, 'tier1_arppu', tier1_arppu FROM metrics UNION ALL
  SELECT 73, 'tier2_arppu', tier2_arppu FROM metrics UNION ALL
  SELECT 74, 'tier3_arppu', tier3_arppu FROM metrics UNION ALL
  SELECT 75, 'tier4_arppu', tier4_arppu FROM metrics
)
SELECT
  metric_name AS period_stats,
  metric_value AS non_event_period
FROM metric_rows
ORDER BY ord;
```

---

## #27

**File Name**: 5 Winter Tales 2024 - simplified.xlsx

**Date**: 2/19/26

**Sheet Name**: DAU&Timeplay

**Module Number**: 1

### question_standard

How many unique users and total online time (in minutes) did each player segment (recent registrants, regular existing players, winbackA, winbackB, winbackC) spend by platform (Xbox, Steam, PSN Free, PSN Paid) during the Winter Tales 2024 event from December 10, 2024 to January 2, 2025? Segment assignment comes from the pre-event DWM profile, while platform attribution is based on each activity day within the event window. Output one row per date per segment per platform.

Win-back players A. players' last active date is between 2 weeks - half years ago
Win-back players B. players' last active date is between  half years - 1 years ago;
Win-back players C. players' last active date is between 1 years ago or above.
Recent registrants. players whose register_date is within 7 days before the event start date or during the event window.
Regular existing players. players whose last active date is within 2 weeks before the event start date, excluding recent registrants


### sql_standard

```sql
WITH params AS (
  SELECT
    DATE '2024-12-10' AS start_date,
    DATE '2025-01-02' AS end_date
),
active_user AS (
  SELECT
    dtstatdate,
    os,
    openid,
    SUM(online_time) AS online_time
  FROM `techland-tencent.dl2.dwd_dl2_player_active_d`
  CROSS JOIN params p
  WHERE dtstatdate BETWEEN p.start_date AND p.end_date
    AND os != 255
  GROUP BY 1, 2, 3
),
dwm_profile AS (
  SELECT
    a.openid,
    CASE
      WHEN a.last_active_date >= DATE_SUB(p.start_date, INTERVAL 6 MONTH)
       AND a.last_active_date <= DATE_SUB(p.start_date, INTERVAL 14 DAY) THEN 'winbackA'
      WHEN a.last_active_date >= DATE_SUB(p.start_date, INTERVAL 1 YEAR)
       AND a.last_active_date <= DATE_SUB(DATE_SUB(p.start_date, INTERVAL 6 MONTH), INTERVAL 1 DAY) THEN 'winbackB'
      WHEN a.last_active_date <= DATE_SUB(DATE_SUB(p.start_date, INTERVAL 1 YEAR), INTERVAL 1 DAY) THEN 'winbackC'
      WHEN a.register_date >= CAST(FORMAT_DATE('%Y%m%d', DATE_SUB(p.start_date, INTERVAL 7 DAY)) AS INT64) THEN 'recent registrants'
      WHEN a.last_active_date >= DATE_SUB(p.start_date, INTERVAL 13 DAY)
       AND a.last_active_date <= p.start_date THEN 'regular existing players'
      ELSE 'others'
    END AS segment
  FROM (
    SELECT
      openid,
      MAX(
        CASE
          WHEN dtstatdate = DATE_SUB(p.start_date, INTERVAL 1 DAY) AND INSTR(cbitmap, '1') > 0
            THEN DATE_SUB(dtstatdate, INTERVAL INSTR(cbitmap, '1') - 1 DAY)
        END
      ) AS last_active_date,
      MIN(register_date) AS register_date
    FROM `techland-tencent.dl2.dwm_dl2_full_register_and_active_d_nologinchannel`
    CROSS JOIN params p
    WHERE (dtstatdate = DATE_SUB(p.start_date, INTERVAL 1 DAY) OR dtstatdate = p.end_date)
      AND os != 255
      AND lang_type = '255'
      AND user_type = '255'
    GROUP BY openid
  ) a
  CROSS JOIN params p
),
psn_free_users AS (
  SELECT
    userId AS openid,
    GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate))) AS psn_free_start_date
  FROM `loyal-polymer-136423.mongo_data_prod.dl2_ps_plus_players`
  GROUP BY 1
),
labeled_activity AS (
  SELECT
    a.dtstatdate,
    COALESCE(d.segment, 'others') AS segment,
    CASE
      WHEN a.os IN (11, 12) AND pfu.psn_free_start_date <= a.dtstatdate THEN 'PSN Free'
      WHEN a.os IN (11, 12) THEN 'PSN Paid'
      WHEN a.os IN (2, 21) THEN 'Xbox'
      WHEN a.os = 5 THEN 'Steam'
      ELSE NULL
    END AS platform,
    a.openid,
    a.online_time / 60.0 AS total_online_time_min
  FROM active_user a
  LEFT JOIN dwm_profile d
    ON a.openid = d.openid
  LEFT JOIN psn_free_users pfu
    ON a.openid = pfu.openid
)
SELECT
  dtstatdate,
  segment,
  platform,
  COUNT(DISTINCT openid) AS user_ucnt,
  SUM(total_online_time_min) AS total_online_time_min
FROM labeled_activity
WHERE segment IN ('recent registrants', 'regular existing players', 'winbackA', 'winbackB', 'winbackC')
  AND platform IS NOT NULL
GROUP BY dtstatdate, segment, platform
ORDER BY dtstatdate, segment, platform;
```

---

## #28

**File Name**: 5 Winter Tales 2024 - simplified.xlsx

**Date**: 2/19/26

**Sheet Name**: retention

**Module Number**: 1

### question_standard

What are daily data for the D1, D3, and D7 retention rates by segment (recent registrants, win-back players A/B/C, regular existing players) and platform from December 10, 2024 to January 2, 2025? Output one row per cohort date per segment per platform.

Win-back players A. players' last active date is between 2 weeks - half years ago
Win-back players B. players' last active date is between  half years - 1 years ago;
Win-back players C. players' last active date is between 1 years ago or above.
Recent registrants. players whose register_date is within 7 days before the event start date or during the event window.
Regular existing players. players whose last active date is within 2 weeks before the event start date, excluding recent registrants


### sql_standard

```sql
WITH params AS (
  SELECT
    DATE '2024-12-10' AS start_date,
    DATE '2025-01-02' AS end_date
),
dwd_active AS (
  SELECT DISTINCT
    dtstatdate AS activity_date,
    openid,
    os
  FROM `techland-tencent.dl2.dwd_dl2_player_active_d`
  CROSS JOIN params p
  WHERE dtstatdate BETWEEN p.start_date AND DATE_ADD(p.end_date, INTERVAL 7 DAY)
    AND os != 255
),
psn_free_users AS (
  SELECT
    userId AS openid,
    GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate))) AS psn_free_start_date
  FROM `loyal-polymer-136423.mongo_data_prod.dl2_ps_plus_players`
  GROUP BY 1
),
dwm_profile_snapshot AS (
  SELECT
    a.openid,
    a.dtstatdate,
    PARSE_DATE('%Y%m%d', CAST(a.register_date AS STRING)) AS register_date,
    DATE_SUB(a.dtstatdate, INTERVAL INSTR(a.cbitmap, '1') - 1 DAY) AS last_active_date
  FROM `techland-tencent.dl2.dwm_dl2_full_register_and_active_d_nologinchannel` a
  CROSS JOIN params p
  WHERE a.dtstatdate IN (DATE_SUB(p.start_date, INTERVAL 1 DAY), p.end_date)
    AND a.os != 255
    AND a.lang_type = '255'
    AND a.user_type = '255'
  QUALIFY ROW_NUMBER() OVER (
    PARTITION BY a.openid, a.dtstatdate
    ORDER BY CASE WHEN a.os = 0 THEN 1 ELSE 0 END ASC, a.register_date ASC
  ) = 1
),
user_profile AS (
  SELECT
    s.openid,
    MIN(s.register_date) AS register_date,
    MAX(CASE WHEN s.dtstatdate = DATE_SUB(p.start_date, INTERVAL 1 DAY) THEN s.last_active_date END) AS last_active_date
  FROM dwm_profile_snapshot s
  CROSS JOIN params p
  GROUP BY s.openid
),
tagged_user AS (
  SELECT
    u.openid,
    CASE
      WHEN u.last_active_date >= DATE_SUB(p.start_date, INTERVAL 6 MONTH)
       AND u.last_active_date <= DATE_SUB(p.start_date, INTERVAL 14 DAY) THEN 'winbackA'
      WHEN u.last_active_date >= DATE_SUB(p.start_date, INTERVAL 1 YEAR)
       AND u.last_active_date < DATE_SUB(p.start_date, INTERVAL 6 MONTH) THEN 'winbackB'
      WHEN u.last_active_date < DATE_SUB(p.start_date, INTERVAL 1 YEAR) THEN 'winbackC'
      WHEN u.register_date >= DATE_SUB(p.start_date, INTERVAL 7 DAY) THEN 'recent registrants'
      WHEN u.last_active_date >= DATE_SUB(p.start_date, INTERVAL 13 DAY)
       AND u.last_active_date <= p.start_date THEN 'regular existing players'
      ELSE 'others'
    END AS segment
  FROM user_profile u
  CROSS JOIN params p
),
cohort AS (
  SELECT DISTINCT
    a.activity_date AS cohort_date,
    a.openid,
    t.segment,
    CASE
      WHEN a.os IN (11, 12) AND psn.psn_free_start_date <= a.activity_date THEN 'PSN Free'
      WHEN a.os IN (11, 12) THEN 'PSN Paid'
      WHEN a.os IN (2, 21) THEN 'Xbox'
      WHEN a.os = 5 THEN 'Steam'
      ELSE 'Other'
    END AS platform
  FROM dwd_active a
  JOIN tagged_user t
    ON a.openid = t.openid
  LEFT JOIN psn_free_users psn
    ON a.openid = psn.openid
  CROSS JOIN params p
  WHERE a.activity_date BETWEEN p.start_date AND p.end_date
    AND t.segment IN ('recent registrants', 'regular existing players', 'winbackA', 'winbackB', 'winbackC')
),
retention_flag AS (
  SELECT
    c.cohort_date,
    c.segment,
    c.platform,
    c.openid,
    MAX(IF(a.activity_date = DATE_ADD(c.cohort_date, INTERVAL 1 DAY), 1, 0)) AS retained_d1,
    MAX(IF(a.activity_date = DATE_ADD(c.cohort_date, INTERVAL 3 DAY), 1, 0)) AS retained_d3,
    MAX(IF(a.activity_date = DATE_ADD(c.cohort_date, INTERVAL 7 DAY), 1, 0)) AS retained_d7
  FROM cohort c
  LEFT JOIN dwd_active a
    ON c.openid = a.openid
   AND a.activity_date BETWEEN DATE_ADD(c.cohort_date, INTERVAL 1 DAY)
                           AND DATE_ADD(c.cohort_date, INTERVAL 7 DAY)
  GROUP BY c.cohort_date, c.segment, c.platform, c.openid
)
SELECT
  cohort_date AS dtstatdate,
  segment,
  platform,
  COUNT(DISTINCT openid) AS cohort_users,
  SAFE_DIVIDE(SUM(retained_d1), COUNT(DISTINCT openid)) AS d1_retention_rate,
  SAFE_DIVIDE(SUM(retained_d3), COUNT(DISTINCT openid)) AS d3_retention_rate,
  SAFE_DIVIDE(SUM(retained_d7), COUNT(DISTINCT openid)) AS d7_retention_rate
FROM retention_flag
GROUP BY ALL
ORDER BY
  dtstatdate,
  CASE platform
    WHEN 'PSN Free' THEN 1
    WHEN 'PSN Paid' THEN 2
    WHEN 'Xbox' THEN 3
    WHEN 'Steam' THEN 4
    WHEN 'Other' THEN 5
    ELSE 99
  END,
  CASE segment
    WHEN 'recent registrants' THEN 1
    WHEN 'regular existing players' THEN 2
    WHEN 'winbackA' THEN 3
    WHEN 'winbackB' THEN 4
    WHEN 'winbackC' THEN 5
    ELSE 99
  END
;
```

---

## #29

**File Name**: 5 Winter Tales 2024 - simplified.xlsx

**Date**: 2/19/26

**Sheet Name**: retention

**Module Number**: 3

### question_standard

What are the D1, D3, and D7 retention rates by player segment (Win-back A, Win-back B, Win-back C, Recent registrants, Regular existing players) and platform from October 30, 2024 to November 20, 2024? Output one row per cohort date per segment per platform.

Win-back players A. players' last active date is between 2 weeks - half years ago
Win-back players B. players' last active date is between  half years - 1 years ago;
Win-back players C. players' last active date is between 1 years ago or above.
Recent registrants. players whose register_date is within 7 days before the event start date or during the event window.
Regular existing players. players whose last active date is within 2 weeks before the event start date, excluding recent registrants


### sql_standard

```sql
WITH params AS (
  SELECT
    DATE '2024-10-30' AS start_date,
    DATE '2024-11-20' AS end_date
),
dwd_active AS (
  SELECT DISTINCT
    dtstatdate AS activity_date,
    openid,
    os
  FROM `techland-tencent.dl2.dwd_dl2_player_active_d`
  CROSS JOIN params p
  WHERE dtstatdate BETWEEN p.start_date AND DATE_ADD(p.end_date, INTERVAL 7 DAY)
    AND os != 255
),
psn_free_users AS (
  SELECT
    userId AS openid,
    GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate))) AS psn_free_start_date
  FROM `loyal-polymer-136423.mongo_data_prod.dl2_ps_plus_players`
  GROUP BY 1
),
dwm_profile_snapshot AS (
  SELECT
    a.openid,
    a.dtstatdate,
    PARSE_DATE('%Y%m%d', CAST(a.register_date AS STRING)) AS register_date,
    DATE_SUB(a.dtstatdate, INTERVAL INSTR(a.cbitmap, '1') - 1 DAY) AS last_active_date
  FROM `techland-tencent.dl2.dwm_dl2_full_register_and_active_d_nologinchannel` a
  CROSS JOIN params p
  WHERE a.dtstatdate IN (DATE_SUB(p.start_date, INTERVAL 1 DAY), p.end_date)
    AND a.os != 255
    AND a.lang_type = '255'
    AND a.user_type = '255'
  QUALIFY ROW_NUMBER() OVER (
    PARTITION BY a.openid, a.dtstatdate
    ORDER BY CASE WHEN a.os = 0 THEN 1 ELSE 0 END ASC, a.register_date ASC
  ) = 1
),
user_profile AS (
  SELECT
    s.openid,
    MIN(s.register_date) AS register_date,
    MAX(CASE WHEN s.dtstatdate = DATE_SUB(p.start_date, INTERVAL 1 DAY) THEN s.last_active_date END) AS last_active_date
  FROM dwm_profile_snapshot s
  CROSS JOIN params p
  GROUP BY s.openid
),
tagged_user AS (
  SELECT
    u.openid,
    CASE
      WHEN u.last_active_date >= DATE_SUB(p.start_date, INTERVAL 6 MONTH)
       AND u.last_active_date <= DATE_SUB(p.start_date, INTERVAL 14 DAY) THEN 'winbackA'
      WHEN u.last_active_date >= DATE_SUB(p.start_date, INTERVAL 1 YEAR)
       AND u.last_active_date < DATE_SUB(p.start_date, INTERVAL 6 MONTH) THEN 'winbackB'
      WHEN u.last_active_date < DATE_SUB(p.start_date, INTERVAL 1 YEAR) THEN 'winbackC'
      WHEN u.register_date >= DATE_SUB(p.start_date, INTERVAL 7 DAY) THEN 'recent registrants'
      WHEN u.last_active_date >= DATE_SUB(p.start_date, INTERVAL 13 DAY)
       AND u.last_active_date <= p.start_date THEN 'regular existing players'
      ELSE 'others'
    END AS segment
  FROM user_profile u
  CROSS JOIN params p
),
cohort AS (
  SELECT DISTINCT
    a.activity_date AS cohort_date,
    a.openid,
    t.segment,
    CASE
      WHEN a.os IN (11, 12) AND psn.psn_free_start_date <= a.activity_date THEN 'PSN Free'
      WHEN a.os IN (11, 12) THEN 'PSN Paid'
      WHEN a.os IN (2, 21) THEN 'Xbox'
      WHEN a.os = 5 THEN 'Steam'
      ELSE 'Other'
    END AS platform
  FROM dwd_active a
  JOIN tagged_user t
    ON a.openid = t.openid
  LEFT JOIN psn_free_users psn
    ON a.openid = psn.openid
  CROSS JOIN params p
  WHERE a.activity_date BETWEEN p.start_date AND p.end_date
    AND t.segment IN ('recent registrants', 'regular existing players', 'winbackA', 'winbackB', 'winbackC')
),
retention_flag AS (
  SELECT
    c.cohort_date,
    c.segment,
    c.platform,
    c.openid,
    MAX(IF(a.activity_date = DATE_ADD(c.cohort_date, INTERVAL 1 DAY), 1, 0)) AS retained_d1,
    MAX(IF(a.activity_date = DATE_ADD(c.cohort_date, INTERVAL 3 DAY), 1, 0)) AS retained_d3,
    MAX(IF(a.activity_date = DATE_ADD(c.cohort_date, INTERVAL 7 DAY), 1, 0)) AS retained_d7
  FROM cohort c
  LEFT JOIN dwd_active a
    ON c.openid = a.openid
   AND a.activity_date BETWEEN DATE_ADD(c.cohort_date, INTERVAL 1 DAY)
                           AND DATE_ADD(c.cohort_date, INTERVAL 7 DAY)
  GROUP BY c.cohort_date, c.segment, c.platform, c.openid
)
SELECT
  cohort_date AS dtstatdate,
  segment,
  platform,
  COUNT(DISTINCT openid) AS cohort_users,
  SAFE_DIVIDE(SUM(retained_d1), COUNT(DISTINCT openid)) AS d1_retention_rate,
  SAFE_DIVIDE(SUM(retained_d3), COUNT(DISTINCT openid)) AS d3_retention_rate,
  SAFE_DIVIDE(SUM(retained_d7), COUNT(DISTINCT openid)) AS d7_retention_rate
FROM retention_flag
GROUP BY ALL
ORDER BY
  dtstatdate,
  CASE platform
    WHEN 'PSN Free' THEN 1
    WHEN 'PSN Paid' THEN 2
    WHEN 'Xbox' THEN 3
    WHEN 'Steam' THEN 4
    WHEN 'Other' THEN 5
    ELSE 99
  END,
  CASE segment
    WHEN 'recent registrants' THEN 1
    WHEN 'regular existing players' THEN 2
    WHEN 'winbackA' THEN 3
    WHEN 'winbackB' THEN 4
    WHEN 'winbackC' THEN 5
    ELSE 99
  END
;
```

---

## #30

**File Name**: adhoc

**comment**: 2 ways

### question_standard

number of unique users for 3 time ranges in DL2:  1) 2025-06-26 to 2025-07-24; 2) 2025-02-06 to 2025-02-26; 3) 2025-10-30 to 2025-11-20. Output one row per time range.

**Column Specification:** Use column name `period` for the time range label with the following format:
- 'Summer Event (2025-06-26 to 2025-07-24)'
- 'Feb Event (2025-02-06 to 2025-02-26)'
- 'Halloween Event (2025-10-30 to 2025-11-20)'

### sql_standard

```sql
WITH params AS (
  SELECT
    DATE '2025-06-26' AS start_date,
    DATE '2025-07-24' AS end_date
)


SELECT 
  'Summer Event (2025-06-26 to 2025-07-24)' AS period,
  COUNT(DISTINCT openid) AS unique_users
FROM `techland-tencent.dl2.dwm_dl2_full_register_and_active_d_nologinchannel`
CROSS JOIN params p
WHERE dtstatdate = p.end_date
  AND os != 255
  AND lang_type = '255'
  AND user_type = '255'
  AND INSTR(
    SUBSTR(cbitmap, 1, DATE_DIFF(p.end_date, p.start_date, DAY) + 1), '1'
  ) > 0

UNION ALL

SELECT 
  'Feb Event (2025-02-06 to 2025-02-26)' AS period,
  COUNT(DISTINCT openid) AS unique_users
FROM `techland-tencent.dl2.dwm_dl2_full_register_and_active_d_nologinchannel`
WHERE dtstatdate = '2025-02-26'
  AND os != 255
  AND lang_type = '255'
  AND user_type = '255'
  AND INSTR(
    SUBSTR(cbitmap, 1, DATE_DIFF(DATE '2025-02-26', DATE '2025-02-06', DAY) + 1), '1'
  ) > 0

UNION ALL

SELECT 
  'Halloween Event (2025-10-30 to 2025-11-20)' AS period,
  COUNT(DISTINCT openid) AS unique_users
FROM `techland-tencent.dl2.dwm_dl2_full_register_and_active_d_nologinchannel`
WHERE dtstatdate = '2025-11-20'
  AND os != 255
  AND lang_type = '255'
  AND user_type = '255'
  AND INSTR(
    SUBSTR(cbitmap, 1, DATE_DIFF(DATE '2025-11-20', DATE '2025-10-30', DAY) + 1), '1'
  ) > 0
;
```

---
