# DL2 Text2SQL Benchmark (Refined)

Validated against `lufeng-demo.tencent_game` BigQuery tables with mock data.

---

## Q01

**Question:** What are the daily new user registrations and their retention rates (D1 through D30) for PSN Free users from November 19, 2024 to December 9, 2024? Output one row per registration date, with separate columns for new_registrations and D1 through D30 retention rates.

```sql
WITH params AS (
  SELECT
    DATE '2024-11-19' AS start_date,
    DATE '2024-12-09' AS end_date
),
psn_free_users AS (
  SELECT
    userId AS openid,
    GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate))) AS psn_free_start_date
  FROM `lufeng-demo.tencent_game.dl2_ps_plus_players`
  GROUP BY 1
),
dwm_user_snapshot AS (
  SELECT
    PARSE_DATE('%Y%m%d', CAST(a.register_date AS STRING)) AS register_dt,
    a.openid,
    a.os
  FROM `lufeng-demo.tencent_game.dwm_dl2_full_register_and_active_d_nologinchannel` a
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
  FROM `lufeng-demo.tencent_game.dwd_dl2_player_active_d`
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

**Result:**

| d10_retention_rate | d11_retention_rate | d12_retention_rate | d13_retention_rate | d14_retention_rate | d15_retention_rate | d16_retention_rate | d17_retention_rate | d18_retention_rate | d19_retention_rate | d1_retention_rate | d20_retention_rate | d21_retention_rate | d22_retention_rate | d23_retention_rate | d24_retention_rate | d25_retention_rate | d26_retention_rate | d27_retention_rate | d28_retention_rate | d29_retention_rate | d2_retention_rate | d30_retention_rate | d3_retention_rate | d4_retention_rate | d5_retention_rate | d6_retention_rate | d7_retention_rate | d8_retention_rate | d9_retention_rate | new_registrations | register_date |
| ------------------ | ------------------ | ------------------ | ------------------ | ------------------ | ------------------ | ------------------ | ------------------ | ------------------ | ------------------ | ----------------- | ------------------ | ------------------ | ------------------ | ------------------ | ------------------ | ------------------ | ------------------ | ------------------ | ------------------ | ------------------ | ----------------- | ------------------ | ----------------- | ----------------- | ----------------- | ----------------- | ----------------- | ----------------- | ----------------- | ----------------- | ------------- |
| 1.0                | 0.0                | 1.0                | 1.0                | 1.0                | 0.0                | 1.0                | 0.0                | 1.0                | 1.0                | 1.0               | 0.0                | 1.0                | 1.0                | 0.0                | 1.0                | 0.0                | 1.0                | 1.0                | 1.0                | 1.0                | 1.0               | 1.0                | 1.0               | 1.0               | 0.0               | 1.0               | 0.0               | 1.0               | 1.0               | 1                 | 2024-11-20    |
| 0.0                | 1.0                | 1.0                | 1.0                | 1.0                | 1.0                | 1.0                | 0.0                | 1.0                | 1.0                | 1.0               | 1.0                | 1.0                | 1.0                | 1.0                | 1.0                | 1.0                | 1.0                | 1.0                | 1.0                | 1.0                | 1.0               | 1.0                | 1.0               | 1.0               | 1.0               | 1.0               | 0.0               | 1.0               | 1.0               | 1                 | 2024-11-25    |
| 1.0                | 0.0                | 1.0                | 1.0                | 1.0                | 1.0                | 0.0                | 1.0                | 0.0                | 0.0                | 1.0               | 0.0                | 1.0                | 1.0                | 1.0                | 0.0                | 1.0                | 1.0                | 0.0                | 0.0                | 1.0                | 1.0               | 1.0                | 1.0               | 0.0               | 1.0               | 1.0               | 1.0               | 0.0               | 0.0               | 1                 | 2024-12-01    |
| 0.0                | 0.0                | 0.0                | 1.0                | 1.0                | 1.0                | 1.0                | 1.0                | 1.0                | 1.0                | 1.0               | 1.0                | 0.0                | 1.0                | 1.0                | 1.0                | 1.0                | 0.0                | 0.0                | 0.0                | 0.0                | 1.0               | 0.0                | 1.0               | 1.0               | 0.0               | 1.0               | 1.0               | 1.0               | 1.0               | 1                 | 2024-12-05    |

---

## Q02

**Question:** How many new users registered daily by platform (PSN Free, PSN Paid, Xbox, Steam, and Other platforms) from January 1, 2024 to November 20, 2025? Output one row per date, with separate columns for PSN Free, PSN Paid, Xbox, Steam, Other, and overall.

```sql
WITH params AS (
  SELECT
    DATE '2024-01-01' AS start_date,
    DATE '2025-11-20' AS end_date
),
psn_free_users AS (
  SELECT
    userId AS openid,
    GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate))) AS psn_free_start_date
  FROM `lufeng-demo.tencent_game.dl2_ps_plus_players`
  GROUP BY 1
),
dwm_user_snapshot AS (
  SELECT
    PARSE_DATE('%Y%m%d', CAST(t.register_date AS STRING)) AS registration_date,
    t.openid,
    t.os
  FROM `lufeng-demo.tencent_game.dwm_dl2_full_register_and_active_d_nologinchannel` t
  CROSS JOIN params p
  WHERE t.dtstatdate = p.end_date
    AND t.os != 255
    AND t.lang_type = '255'
    AND t.user_type = '255'
    AND t.register_date BETWEEN 20240101 AND 20251120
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

**Result:**

| Other | PSN_Free | PSN_Paid | Steam | Xbox | overall | registration_date |
| ----- | -------- | -------- | ----- | ---- | ------- | ----------------- |
| 0     | 0        | 1        | 1     | 0    | 2       | 2024-01-05        |
| 0     | 0        | 0        | 0     | 1    | 1       | 2024-01-10        |
| 1     | 0        | 0        | 0     | 0    | 1       | 2024-01-15        |
| 0     | 0        | 0        | 1     | 0    | 1       | 2024-01-20        |
| 0     | 0        | 0        | 0     | 1    | 1       | 2024-02-01        |
| 0     | 0        | 1        | 0     | 0    | 1       | 2024-02-15        |
| 1     | 0        | 0        | 0     | 0    | 1       | 2024-02-20        |
| 0     | 0        | 0        | 1     | 0    | 1       | 2024-02-28        |
| 0     | 0        | 1        | 0     | 0    | 1       | 2024-03-01        |
| 0     | 0        | 0        | 0     | 1    | 1       | 2024-03-05        |
| 0     | 0        | 1        | 0     | 0    | 1       | 2024-03-10        |
| 0     | 0        | 0        | 1     | 0    | 1       | 2024-03-15        |
| 0     | 0        | 0        | 1     | 0    | 1       | 2024-04-01        |
| 1     | 0        | 0        | 0     | 0    | 1       | 2024-04-10        |
| 0     | 0        | 1        | 0     | 0    | 1       | 2024-04-15        |
| 0     | 0        | 0        | 0     | 1    | 1       | 2024-04-20        |
| 0     | 0        | 1        | 0     | 0    | 1       | 2024-05-01        |
| 0     | 0        | 1        | 1     | 0    | 2       | 2024-05-10        |
| 0     | 0        | 0        | 0     | 1    | 1       | 2024-05-15        |
| 0     | 0        | 0        | 1     | 0    | 1       | 2024-06-01        |
| 1     | 0        | 1        | 0     | 0    | 2       | 2024-06-15        |
| 0     | 0        | 1        | 0     | 0    | 1       | 2024-06-20        |
| 0     | 0        | 0        | 0     | 1    | 1       | 2024-07-01        |
| 0     | 0        | 1        | 0     | 0    | 1       | 2024-07-05        |
| 0     | 0        | 0        | 1     | 0    | 1       | 2024-07-20        |
| 1     | 0        | 0        | 0     | 0    | 1       | 2024-07-25        |
| 0     | 0        | 0        | 1     | 0    | 1       | 2024-08-10        |
| 0     | 0        | 1        | 0     | 0    | 1       | 2024-08-20        |
| 1     | 0        | 1        | 0     | 0    | 2       | 2024-09-01        |
| 0     | 0        | 0        | 1     | 0    | 1       | 2024-09-05        |
| 0     | 0        | 0        | 0     | 1    | 1       | 2024-09-15        |
| 0     | 0        | 0        | 0     | 1    | 1       | 2024-10-01        |
| 1     | 0        | 0        | 0     | 0    | 1       | 2024-10-05        |
| 0     | 0        | 0        | 1     | 0    | 1       | 2024-10-15        |
| 0     | 0        | 0        | 0     | 1    | 1       | 2024-11-01        |
| 1     | 0        | 0        | 0     | 0    | 1       | 2024-11-10        |
| 0     | 1        | 0        | 1     | 0    | 2       | 2024-11-20        |
| 0     | 1        | 0        | 0     | 0    | 1       | 2024-11-25        |
| 0     | 1        | 0        | 0     | 0    | 1       | 2024-12-01        |
| 0     | 0        | 1        | 0     | 0    | 1       | 2024-12-03        |
| 0     | 1        | 0        | 0     | 0    | 1       | 2024-12-05        |
| 0     | 0        | 0        | 0     | 1    | 1       | 2024-12-08        |
| 0     | 0        | 0        | 1     | 0    | 1       | 2024-12-10        |
| 0     | 1        | 0        | 0     | 0    | 1       | 2024-12-15        |
| 0     | 0        | 0        | 1     | 0    | 1       | 2024-12-20        |

---

## Q03

**Question:** What is the daily active user (DAU) count by platform (PSN Free, PSN Paid, Xbox, Steam, Other) from January 1, 2024 to January 24, 2026? Output one row per date, with separate columns for PSN Free, PSN Paid, Xbox, Steam, Other, and overall.

```sql
WITH params AS (
  SELECT DATE '2024-01-01' AS start_date, DATE '2026-01-24' AS end_date
),
date_spine AS (
  SELECT d AS activity_date
  FROM params, UNNEST(GENERATE_DATE_ARRAY(start_date, end_date)) AS d
),
psn_free_users AS (
  SELECT
    userId AS openid,
    GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate))) AS psn_free_start_date
  FROM `lufeng-demo.tencent_game.dl2_ps_plus_players`
  GROUP BY 1
),
dwd_user_day AS (
  SELECT
    dtstatdate AS activity_date,
    openid,
    os
  FROM `lufeng-demo.tencent_game.dwd_dl2_player_active_d`
  CROSS JOIN params p
  WHERE dtstatdate BETWEEN p.start_date AND p.end_date
    AND os != 255
  GROUP BY 1, 2, 3
  QUALIFY CASE
    WHEN os = 0
      THEN MAX(CASE WHEN os != 0 THEN 1 ELSE 0 END) OVER (PARTITION BY activity_date, openid) = 0
    ELSE TRUE
  END
),
agg AS (
  SELECT
    a.activity_date,
    COUNT(DISTINCT IF(a.os IN (11, 12) AND f.psn_free_start_date <= a.activity_date, a.openid, NULL)) AS PSN_Free,
    COUNT(DISTINCT IF(a.os IN (11, 12) AND (f.psn_free_start_date IS NULL OR f.psn_free_start_date > a.activity_date), a.openid, NULL)) AS PSN_Paid,
    COUNT(DISTINCT IF(a.os IN (2, 21), a.openid, NULL)) AS Xbox,
    COUNT(DISTINCT IF(a.os = 5, a.openid, NULL)) AS Steam,
    COUNT(DISTINCT IF(a.os NOT IN (2, 5, 11, 12, 21, 255), a.openid, NULL)) AS Other,
    COUNT(DISTINCT a.openid) AS overall
  FROM dwd_user_day a
  LEFT JOIN psn_free_users f
    ON a.openid = f.openid
  GROUP BY a.activity_date
)
SELECT
  ds.activity_date,
  COALESCE(a.PSN_Free, 0) AS PSN_Free,
  COALESCE(a.PSN_Paid, 0) AS PSN_Paid,
  COALESCE(a.Xbox, 0) AS Xbox,
  COALESCE(a.Steam, 0) AS Steam,
  COALESCE(a.Other, 0) AS Other,
  COALESCE(a.overall, 0) AS overall
FROM date_spine ds
LEFT JOIN agg a ON ds.activity_date = a.activity_date
ORDER BY ds.activity_date
```

**Result:**

| Other | PSN_Free | PSN_Paid | Steam | Xbox | activity_date | overall |
| ----- | -------- | -------- | ----- | ---- | ------------- | ------- |
| 0     | 0        | 0        | 0     | 0    | 2024-01-01    | 0       |
| 0     | 0        | 0        | 0     | 0    | 2024-01-02    | 0       |
| 0     | 0        | 0        | 0     | 0    | 2024-01-03    | 0       |
| 0     | 0        | 0        | 0     | 0    | 2024-01-04    | 0       |
| 0     | 0        | 1        | 1     | 0    | 2024-01-05    | 2       |
| 0     | 0        | 1        | 1     | 0    | 2024-01-06    | 2       |
| 0     | 0        | 0        | 0     | 0    | 2024-01-07    | 0       |
| 0     | 0        | 0        | 0     | 0    | 2024-01-08    | 0       |
| 0     | 0        | 0        | 1     | 0    | 2024-01-09    | 1       |
| 0     | 0        | 1        | 0     | 1    | 2024-01-10    | 2       |
| 0     | 0        | 1        | 1     | 1    | 2024-01-11    | 3       |
| 0     | 0        | 1        | 1     | 0    | 2024-01-12    | 2       |
| 0     | 0        | 1        | 0     | 0    | 2024-01-13    | 1       |
| 0     | 0        | 0        | 1     | 0    | 2024-01-14    | 1       |
| 1     | 0        | 1        | 0     | 1    | 2024-01-15    | 3       |
| 0     | 0        | 1        | 1     | 1    | 2024-01-16    | 3       |
| 1     | 0        | 0        | 0     | 1    | 2024-01-17    | 2       |
| 1     | 0        | 1        | 0     | 1    | 2024-01-18    | 3       |
| 1     | 0        | 0        | 1     | 0    | 2024-01-19    | 2       |
| 1     | 0        | 0        | 1     | 1    | 2024-01-20    | 3       |
| 0     | 0        | 0        | 2     | 1    | 2024-01-21    | 3       |
| 1     | 0        | 1        | 1     | 1    | 2024-01-22    | 4       |
| 1     | 0        | 1        | 1     | 0    | 2024-01-23    | 3       |
| 1     | 0        | 0        | 0     | 1    | 2024-01-24    | 2       |
| 0     | 0        | 1        | 1     | 1    | 2024-01-25    | 3       |
| 0     | 0        | 0        | 1     | 1    | 2024-01-26    | 2       |
| 1     | 0        | 0        | 2     | 0    | 2024-01-27    | 3       |
| 0     | 0        | 0        | 0     | 0    | 2024-01-28    | 0       |
| 0     | 0        | 1        | 0     | 0    | 2024-01-29    | 1       |
| 0     | 0        | 0        | 2     | 0    | 2024-01-30    | 2       |
| 1     | 0        | 1        | 0     | 0    | 2024-01-31    | 2       |
| 1     | 0        | 0        | 0     | 1    | 2024-02-01    | 2       |
| 1     | 0        | 1        | 2     | 1    | 2024-02-02    | 5       |
| 1     | 0        | 0        | 2     | 2    | 2024-02-03    | 5       |
| 1     | 0        | 1        | 1     | 1    | 2024-02-04    | 4       |
| 0     | 0        | 1        | 2     | 2    | 2024-02-05    | 5       |
| 0     | 0        | 0        | 0     | 1    | 2024-02-06    | 1       |
| 1     | 0        | 0        | 0     | 1    | 2024-02-07    | 2       |
| 0     | 0        | 1        | 1     | 1    | 2024-02-08    | 3       |
| 0     | 0        | 1        | 2     | 1    | 2024-02-09    | 4       |
| 0     | 0        | 1        | 1     | 2    | 2024-02-10    | 4       |
| 1     | 0        | 1        | 1     | 1    | 2024-02-11    | 4       |
| 1     | 0        | 1        | 1     | 1    | 2024-02-12    | 4       |
| 0     | 0        | 1        | 0     | 1    | 2024-02-13    | 2       |
| 1     | 0        | 1        | 0     | 1    | 2024-02-14    | 3       |
| 0     | 0        | 1        | 2     | 0    | 2024-02-15    | 3       |
| 1     | 0        | 2        | 1     | 2    | 2024-02-16    | 6       |
| 1     | 0        | 1        | 0     | 2    | 2024-02-17    | 4       |
| 1     | 0        | 1        | 1     | 2    | 2024-02-18    | 5       |
| 1     | 0        | 2        | 0     | 2    | 2024-02-19    | 5       |
| 1     | 0        | 1        | 1     | 1    | 2024-02-20    | 4       |
| 1     | 0        | 1        | 1     | 1    | 2024-02-21    | 4       |
| 1     | 0        | 1        | 1     | 0    | 2024-02-22    | 3       |
| 0     | 0        | 1        | 2     | 2    | 2024-02-23    | 5       |
| 2     | 0        | 0        | 1     | 1    | 2024-02-24    | 4       |
| 0     | 0        | 1        | 1     | 0    | 2024-02-25    | 2       |
| 1     | 0        | 1        | 1     | 1    | 2024-02-26    | 4       |
| 1     | 0        | 0        | 1     | 1    | 2024-02-27    | 3       |
| 1     | 0        | 1        | 2     | 2    | 2024-02-28    | 6       |
| 0     | 0        | 1        | 0     | 2    | 2024-02-29    | 3       |
| 1     | 0        | 3        | 0     | 1    | 2024-03-01    | 5       |
| 0     | 0        | 3        | 1     | 1    | 2024-03-02    | 5       |
| 1     | 0        | 1        | 0     | 1    | 2024-03-03    | 3       |
| 0     | 0        | 2        | 1     | 0    | 2024-03-04    | 3       |
| 2     | 0        | 2        | 1     | 2    | 2024-03-05    | 7       |
| 0     | 0        | 1        | 0     | 2    | 2024-03-06    | 3       |
| 1     | 0        | 3        | 1     | 0    | 2024-03-07    | 5       |
| 2     | 0        | 2        | 1     | 1    | 2024-03-08    | 6       |
| 0     | 0        | 1        | 0     | 2    | 2024-03-09    | 3       |
| 2     | 0        | 1        | 0     | 2    | 2024-03-10    | 5       |
| 1     | 0        | 2        | 1     | 2    | 2024-03-11    | 6       |
| 1     | 0        | 3        | 1     | 2    | 2024-03-12    | 7       |
| 0     | 0        | 0        | 3     | 1    | 2024-03-13    | 4       |
| 0     | 0        | 0        | 2     | 1    | 2024-03-14    | 3       |
| 0     | 0        | 3        | 3     | 1    | 2024-03-15    | 7       |
| 2     | 0        | 2        | 2     | 1    | 2024-03-16    | 7       |
| 1     | 0        | 2        | 2     | 2    | 2024-03-17    | 7       |
| 1     | 0        | 2        | 3     | 2    | 2024-03-18    | 8       |
| 1     | 0        | 2        | 1     | 2    | 2024-03-19    | 6       |
| 0     | 0        | 2        | 4     | 1    | 2024-03-20    | 7       |
| 0     | 0        | 2        | 2     | 2    | 2024-03-21    | 6       |
| 1     | 0        | 1        | 0     | 3    | 2024-03-22    | 5       |
| 1     | 0        | 2        | 3     | 1    | 2024-03-23    | 7       |
| 2     | 0        | 4        | 2     | 2    | 2024-03-24    | 10      |
| 1     | 0        | 3        | 3     | 1    | 2024-03-25    | 8       |
| 0     | 0        | 2        | 2     | 2    | 2024-03-26    | 6       |
| 0     | 0        | 3        | 1     | 1    | 2024-03-27    | 5       |
| 0     | 0        | 1        | 1     | 2    | 2024-03-28    | 4       |
| 1     | 0        | 3        | 0     | 2    | 2024-03-29    | 6       |
| 0     | 0        | 4        | 1     | 2    | 2024-03-30    | 7       |
| 0     | 0        | 4        | 3     | 1    | 2024-03-31    | 8       |
| 1     | 0        | 2        | 1     | 1    | 2024-04-01    | 5       |
| 0     | 0        | 2        | 3     | 0    | 2024-04-02    | 5       |
| 1     | 0        | 2        | 2     | 2    | 2024-04-03    | 7       |
| 2     | 0        | 2        | 0     | 2    | 2024-04-04    | 6       |
| 1     | 0        | 4        | 0     | 3    | 2024-04-05    | 8       |
| 1     | 0        | 2        | 0     | 0    | 2024-04-06    | 3       |
| 2     | 0        | 0        | 2     | 2    | 2024-04-07    | 6       |
| 0     | 0        | 2        | 1     | 2    | 2024-04-08    | 5       |
| 1     | 0        | 2        | 2     | 2    | 2024-04-09    | 7       |
| 2     | 0        | 3        | 2     | 1    | 2024-04-10    | 8       |
| 2     | 0        | 1        | 2     | 3    | 2024-04-11    | 8       |
| 0     | 0        | 1        | 2     | 1    | 2024-04-12    | 4       |
| 2     | 0        | 1        | 2     | 2    | 2024-04-13    | 7       |
| 3     | 0        | 2        | 2     | 2    | 2024-04-14    | 9       |
| 0     | 0        | 3        | 1     | 2    | 2024-04-15    | 6       |
| 1     | 0        | 2        | 2     | 1    | 2024-04-16    | 6       |
| 1     | 0        | 2        | 4     | 0    | 2024-04-17    | 7       |
| 1     | 0        | 5        | 1     | 1    | 2024-04-18    | 8       |
| 1     | 0        | 2        | 1     | 1    | 2024-04-19    | 5       |
| 1     | 0        | 5        | 3     | 1    | 2024-04-20    | 10      |
| 1     | 0        | 2        | 1     | 2    | 2024-04-21    | 6       |
| 1     | 0        | 2        | 2     | 3    | 2024-04-22    | 8       |
| 1     | 0        | 3        | 4     | 2    | 2024-04-23    | 10      |
| 2     | 0        | 4        | 2     | 1    | 2024-04-24    | 9       |
| 2     | 0        | 2        | 1     | 4    | 2024-04-25    | 9       |
| 2     | 0        | 3        | 1     | 2    | 2024-04-26    | 8       |
| 3     | 0        | 4        | 3     | 2    | 2024-04-27    | 12      |
| 0     | 0        | 2        | 2     | 2    | 2024-04-28    | 6       |
| 1     | 0        | 2        | 0     | 2    | 2024-04-29    | 5       |
| 1     | 0        | 1        | 3     | 1    | 2024-04-30    | 6       |
| 1     | 0        | 3        | 2     | 0    | 2024-05-01    | 6       |
| 2     | 0        | 3        | 2     | 4    | 2024-05-02    | 11      |
| 2     | 0        | 2        | 2     | 3    | 2024-05-03    | 9       |
| 1     | 0        | 4        | 2     | 1    | 2024-05-04    | 8       |
| 0     | 0        | 3        | 1     | 2    | 2024-05-05    | 6       |
| 2     | 0        | 0        | 3     | 0    | 2024-05-06    | 5       |
| 0     | 0        | 3        | 1     | 3    | 2024-05-07    | 7       |
| 1     | 0        | 2        | 1     | 2    | 2024-05-08    | 6       |
| 2     | 0        | 4        | 1     | 3    | 2024-05-09    | 10      |
| 1     | 0        | 2        | 3     | 1    | 2024-05-10    | 7       |
| 0     | 0        | 3        | 2     | 3    | 2024-05-11    | 8       |
| 2     | 0        | 1        | 5     | 2    | 2024-05-12    | 10      |
| 2     | 0        | 4        | 3     | 2    | 2024-05-13    | 11      |
| 2     | 0        | 5        | 3     | 2    | 2024-05-14    | 12      |
| 3     | 0        | 3        | 3     | 4    | 2024-05-15    | 13      |
| 2     | 0        | 2        | 1     | 2    | 2024-05-16    | 7       |
| 0     | 0        | 4        | 2     | 2    | 2024-05-17    | 8       |
| 2     | 0        | 2        | 4     | 2    | 2024-05-18    | 10      |
| 2     | 0        | 3        | 1     | 3    | 2024-05-19    | 9       |
| 2     | 0        | 5        | 2     | 2    | 2024-05-20    | 11      |
| 1     | 0        | 1        | 3     | 3    | 2024-05-21    | 8       |
| 2     | 0        | 1        | 2     | 4    | 2024-05-22    | 9       |
| 2     | 0        | 4        | 3     | 2    | 2024-05-23    | 11      |
| 1     | 0        | 3        | 1     | 3    | 2024-05-24    | 8       |
| 2     | 0        | 4        | 4     | 1    | 2024-05-25    | 11      |
| 0     | 0        | 0        | 2     | 1    | 2024-05-26    | 3       |
| 1     | 0        | 2        | 3     | 1    | 2024-05-27    | 7       |
| 0     | 0        | 3        | 1     | 1    | 2024-05-28    | 5       |
| 3     | 0        | 2        | 1     | 3    | 2024-05-29    | 9       |
| 0     | 0        | 4        | 2     | 3    | 2024-05-30    | 9       |
| 2     | 0        | 4        | 2     | 3    | 2024-05-31    | 11      |
| 1     | 0        | 1        | 6     | 1    | 2024-06-01    | 9       |
| 2     | 0        | 3        | 2     | 2    | 2024-06-02    | 9       |
| 0     | 0        | 3        | 4     | 2    | 2024-06-03    | 9       |
| 1     | 0        | 3        | 3     | 2    | 2024-06-04    | 9       |
| 2     | 0        | 2        | 3     | 2    | 2024-06-05    | 9       |
| 1     | 0        | 3        | 4     | 4    | 2024-06-06    | 12      |
| 2     | 0        | 5        | 5     | 2    | 2024-06-07    | 14      |
| 1     | 0        | 3        | 2     | 2    | 2024-06-08    | 8       |
| 0     | 0        | 3        | 3     | 2    | 2024-06-09    | 8       |
| 1     | 0        | 2        | 5     | 3    | 2024-06-10    | 11      |
| 2     | 0        | 4        | 1     | 3    | 2024-06-11    | 10      |
| 0     | 0        | 3        | 2     | 3    | 2024-06-12    | 8       |
| 0     | 0        | 3        | 4     | 2    | 2024-06-13    | 9       |
| 2     | 0        | 3        | 3     | 3    | 2024-06-14    | 11      |
| 1     | 0        | 2        | 5     | 0    | 2024-06-15    | 8       |
| 3     | 0        | 3        | 2     | 2    | 2024-06-16    | 10      |
| 1     | 0        | 3        | 2     | 2    | 2024-06-17    | 8       |
| 2     | 0        | 4        | 1     | 3    | 2024-06-18    | 10      |
| 3     | 0        | 2        | 2     | 3    | 2024-06-19    | 10      |
| 1     | 0        | 5        | 5     | 1    | 2024-06-20    | 12      |
| 3     | 0        | 4        | 5     | 3    | 2024-06-21    | 15      |
| 2     | 0        | 4        | 4     | 1    | 2024-06-22    | 11      |
| 1     | 0        | 2        | 3     | 1    | 2024-06-23    | 7       |
| 1     | 0        | 4        | 5     | 1    | 2024-06-24    | 11      |
| 3     | 0        | 4        | 2     | 3    | 2024-06-25    | 12      |
| 1     | 0        | 1        | 3     | 3    | 2024-06-26    | 8       |
| 2     | 0        | 3        | 5     | 2    | 2024-06-27    | 12      |
| 0     | 0        | 2        | 1     | 1    | 2024-06-28    | 4       |
| 3     | 0        | 4        | 2     | 3    | 2024-06-29    | 12      |
| 2     | 0        | 2        | 4     | 2    | 2024-06-30    | 10      |
| 2     | 0        | 2        | 2     | 4    | 2024-07-01    | 10      |
| 2     | 0        | 2        | 5     | 5    | 2024-07-02    | 14      |
| 1     | 0        | 3        | 1     | 4    | 2024-07-03    | 9       |
| 1     | 0        | 6        | 4     | 2    | 2024-07-04    | 13      |
| 1     | 0        | 4        | 1     | 4    | 2024-07-05    | 10      |
| 1     | 0        | 3        | 3     | 0    | 2024-07-06    | 7       |
| 0     | 0        | 2        | 3     | 2    | 2024-07-07    | 7       |
| 2     | 0        | 5        | 1     | 3    | 2024-07-08    | 11      |
| 1     | 0        | 5        | 4     | 3    | 2024-07-09    | 13      |
| 3     | 0        | 3        | 2     | 2    | 2024-07-10    | 10      |
| 3     | 0        | 5        | 4     | 2    | 2024-07-11    | 14      |
| 1     | 0        | 3        | 4     | 1    | 2024-07-12    | 9       |
| 0     | 0        | 5        | 5     | 4    | 2024-07-13    | 14      |
| 2     | 0        | 2        | 5     | 3    | 2024-07-14    | 12      |
| 1     | 0        | 5        | 3     | 4    | 2024-07-15    | 13      |
| 1     | 0        | 3        | 3     | 3    | 2024-07-16    | 10      |
| 0     | 0        | 3        | 1     | 1    | 2024-07-17    | 5       |
| 1     | 0        | 2        | 3     | 2    | 2024-07-18    | 8       |
| 3     | 0        | 3        | 5     | 1    | 2024-07-19    | 12      |
| 3     | 0        | 4        | 2     | 3    | 2024-07-20    | 12      |
| 2     | 0        | 1        | 4     | 4    | 2024-07-21    | 11      |
| 2     | 0        | 3        | 1     | 2    | 2024-07-22    | 8       |
| 1     | 0        | 3        | 4     | 3    | 2024-07-23    | 11      |
| 1     | 0        | 3        | 2     | 3    | 2024-07-24    | 9       |
| 3     | 0        | 4        | 1     | 2    | 2024-07-25    | 10      |
| 4     | 0        | 6        | 4     | 1    | 2024-07-26    | 15      |
| 1     | 0        | 4        | 4     | 1    | 2024-07-27    | 10      |
| 2     | 0        | 5        | 4     | 2    | 2024-07-28    | 13      |
| 3     | 0        | 5        | 4     | 2    | 2024-07-29    | 14      |
| 5     | 0        | 4        | 3     | 3    | 2024-07-30    | 15      |
| 4     | 0        | 3        | 5     | 2    | 2024-07-31    | 14      |
| 1     | 0        | 3        | 2     | 2    | 2024-08-01    | 8       |
| 2     | 0        | 5        | 0     | 3    | 2024-08-02    | 10      |
| 0     | 0        | 6        | 3     | 3    | 2024-08-03    | 12      |
| 2     | 0        | 7        | 3     | 1    | 2024-08-04    | 13      |
| 2     | 0        | 6        | 4     | 4    | 2024-08-05    | 16      |
| 2     | 0        | 4        | 4     | 1    | 2024-08-06    | 11      |
| 3     | 0        | 2        | 3     | 0    | 2024-08-07    | 8       |
| 1     | 0        | 8        | 2     | 3    | 2024-08-08    | 14      |
| 1     | 0        | 6        | 3     | 2    | 2024-08-09    | 12      |
| 1     | 0        | 4        | 4     | 3    | 2024-08-10    | 12      |
| 3     | 0        | 5        | 5     | 1    | 2024-08-11    | 14      |
| 3     | 0        | 2        | 1     | 3    | 2024-08-12    | 9       |
| 2     | 0        | 4        | 4     | 0    | 2024-08-13    | 10      |
| 4     | 0        | 4        | 4     | 3    | 2024-08-14    | 15      |
| 3     | 0        | 4        | 4     | 3    | 2024-08-15    | 14      |
| 3     | 0        | 4        | 6     | 3    | 2024-08-16    | 16      |
| 1     | 0        | 5        | 6     | 4    | 2024-08-17    | 16      |
| 0     | 0        | 2        | 4     | 2    | 2024-08-18    | 8       |
| 3     | 0        | 4        | 5     | 4    | 2024-08-19    | 16      |
| 3     | 0        | 6        | 3     | 2    | 2024-08-20    | 14      |
| 1     | 0        | 2        | 2     | 3    | 2024-08-21    | 8       |
| 3     | 0        | 5        | 6     | 2    | 2024-08-22    | 16      |
| 2     | 0        | 6        | 3     | 1    | 2024-08-23    | 12      |
| 3     | 0        | 4        | 2     | 1    | 2024-08-24    | 10      |
| 2     | 0        | 3        | 3     | 4    | 2024-08-25    | 12      |
| 3     | 0        | 4        | 3     | 2    | 2024-08-26    | 12      |
| 3     | 0        | 4        | 3     | 1    | 2024-08-27    | 11      |
| 1     | 0        | 5        | 3     | 1    | 2024-08-28    | 10      |
| 1     | 0        | 2        | 3     | 4    | 2024-08-29    | 10      |
| 3     | 0        | 6        | 5     | 2    | 2024-08-30    | 16      |
| 2     | 0        | 5        | 4     | 3    | 2024-08-31    | 14      |
| 3     | 0        | 5        | 3     | 2    | 2024-09-01    | 13      |
| 3     | 0        | 4        | 3     | 3    | 2024-09-02    | 13      |
| 2     | 0        | 0        | 3     | 1    | 2024-09-03    | 6       |
| 1     | 0        | 3        | 5     | 2    | 2024-09-04    | 11      |
| 3     | 0        | 6        | 5     | 0    | 2024-09-05    | 14      |
| 2     | 0        | 4        | 3     | 4    | 2024-09-06    | 13      |
| 0     | 0        | 4        | 5     | 4    | 2024-09-07    | 13      |
| 2     | 0        | 4        | 3     | 2    | 2024-09-08    | 11      |
| 1     | 0        | 6        | 4     | 3    | 2024-09-09    | 14      |
| 2     | 0        | 3        | 2     | 2    | 2024-09-10    | 9       |
| 4     | 0        | 3        | 3     | 1    | 2024-09-11    | 11      |
| 2     | 0        | 2        | 4     | 3    | 2024-09-12    | 11      |
| 1     | 0        | 8        | 5     | 4    | 2024-09-13    | 18      |
| 4     | 0        | 2        | 4     | 4    | 2024-09-14    | 14      |
| 0     | 0        | 4        | 3     | 3    | 2024-09-15    | 10      |
| 3     | 0        | 5        | 4     | 3    | 2024-09-16    | 15      |
| 1     | 0        | 5        | 1     | 4    | 2024-09-17    | 11      |
| 1     | 0        | 6        | 5     | 4    | 2024-09-18    | 16      |
| 3     | 0        | 1        | 4     | 1    | 2024-09-19    | 9       |
| 1     | 0        | 2        | 4     | 4    | 2024-09-20    | 11      |
| 3     | 0        | 4        | 2     | 3    | 2024-09-21    | 12      |
| 1     | 0        | 5        | 3     | 2    | 2024-09-22    | 11      |
| 3     | 0        | 4        | 6     | 4    | 2024-09-23    | 17      |
| 4     | 0        | 2        | 3     | 2    | 2024-09-24    | 11      |
| 0     | 0        | 3        | 3     | 4    | 2024-09-25    | 10      |
| 2     | 0        | 6        | 3     | 2    | 2024-09-26    | 13      |
| 2     | 0        | 5        | 4     | 5    | 2024-09-27    | 16      |
| 1     | 0        | 5        | 3     | 3    | 2024-09-28    | 12      |
| 2     | 0        | 5        | 5     | 3    | 2024-09-29    | 15      |
| 2     | 0        | 2        | 5     | 2    | 2024-09-30    | 11      |
| 2     | 0        | 7        | 1     | 4    | 2024-10-01    | 14      |
| 2     | 0        | 6        | 5     | 3    | 2024-10-02    | 16      |
| 3     | 0        | 4        | 2     | 2    | 2024-10-03    | 11      |
| 3     | 0        | 5        | 2     | 2    | 2024-10-04    | 12      |
| 3     | 0        | 4        | 5     | 3    | 2024-10-05    | 15      |
| 3     | 0        | 5        | 4     | 4    | 2024-10-06    | 16      |
| 2     | 0        | 2        | 1     | 2    | 2024-10-07    | 7       |
| 2     | 0        | 5        | 3     | 6    | 2024-10-08    | 16      |
| 2     | 0        | 6        | 2     | 4    | 2024-10-09    | 14      |
| 2     | 0        | 6        | 6     | 2    | 2024-10-10    | 16      |
| 1     | 0        | 5        | 5     | 4    | 2024-10-11    | 15      |
| 3     | 0        | 7        | 6     | 1    | 2024-10-12    | 17      |
| 3     | 0        | 6        | 4     | 2    | 2024-10-13    | 15      |
| 3     | 0        | 6        | 3     | 4    | 2024-10-14    | 16      |
| 3     | 0        | 4        | 5     | 3    | 2024-10-15    | 15      |
| 4     | 0        | 2        | 2     | 4    | 2024-10-16    | 12      |
| 2     | 0        | 5        | 3     | 5    | 2024-10-17    | 15      |
| 3     | 0        | 5        | 4     | 1    | 2024-10-18    | 13      |
| 3     | 0        | 3        | 1     | 2    | 2024-10-19    | 9       |
| 2     | 0        | 1        | 1     | 5    | 2024-10-20    | 9       |
| 1     | 0        | 5        | 4     | 3    | 2024-10-21    | 13      |
| 3     | 0        | 3        | 4     | 3    | 2024-10-22    | 13      |
| 3     | 0        | 3        | 1     | 3    | 2024-10-23    | 10      |
| 1     | 0        | 4        | 6     | 5    | 2024-10-24    | 16      |
| 2     | 0        | 4        | 4     | 1    | 2024-10-25    | 11      |
| 3     | 0        | 5        | 3     | 3    | 2024-10-26    | 14      |
| 2     | 0        | 2        | 5     | 2    | 2024-10-27    | 11      |
| 1     | 0        | 3        | 10    | 1    | 2024-10-28    | 15      |
| 1     | 0        | 2        | 5     | 1    | 2024-10-29    | 9       |
| 3     | 0        | 3        | 5     | 0    | 2024-10-30    | 11      |
| 5     | 0        | 5        | 6     | 2    | 2024-10-31    | 18      |
| 2     | 0        | 6        | 6     | 4    | 2024-11-01    | 18      |
| 2     | 0        | 8        | 3     | 4    | 2024-11-02    | 17      |
| 4     | 0        | 6        | 7     | 6    | 2024-11-03    | 23      |
| 4     | 0        | 7        | 6     | 5    | 2024-11-04    | 22      |
| 4     | 0        | 5        | 5     | 3    | 2024-11-05    | 17      |
| 3     | 0        | 8        | 9     | 5    | 2024-11-06    | 25      |
| 5     | 0        | 9        | 7     | 6    | 2024-11-07    | 27      |
| 3     | 0        | 9        | 6     | 4    | 2024-11-08    | 22      |
| 4     | 0        | 5        | 7     | 6    | 2024-11-09    | 22      |
| 5     | 0        | 8        | 5     | 5    | 2024-11-10    | 23      |
| 5     | 0        | 7        | 6     | 7    | 2024-11-11    | 25      |
| 5     | 0        | 8        | 8     | 5    | 2024-11-12    | 26      |
| 6     | 0        | 7        | 8     | 5    | 2024-11-13    | 26      |
| 4     | 0        | 9        | 8     | 6    | 2024-11-14    | 27      |
| 2     | 0        | 8        | 6     | 5    | 2024-11-15    | 21      |
| 6     | 0        | 5        | 7     | 3    | 2024-11-16    | 21      |
| 6     | 0        | 6        | 7     | 6    | 2024-11-17    | 25      |
| 8     | 0        | 8        | 9     | 6    | 2024-11-18    | 31      |
| 5     | 1        | 4        | 8     | 3    | 2024-11-19    | 21      |
| 5     | 2        | 6        | 6     | 7    | 2024-11-20    | 26      |
| 4     | 2        | 8        | 7     | 6    | 2024-11-21    | 27      |
| 4     | 4        | 5        | 10    | 5    | 2024-11-22    | 28      |
| 3     | 3        | 4        | 9     | 7    | 2024-11-23    | 26      |
| 5     | 2        | 4        | 6     | 4    | 2024-11-24    | 21      |
| 5     | 3        | 6        | 9     | 6    | 2024-11-25    | 29      |
| 7     | 4        | 1        | 6     | 6    | 2024-11-26    | 24      |
| 6     | 2        | 1        | 6     | 5    | 2024-11-27    | 20      |
| 5     | 4        | 2        | 5     | 7    | 2024-11-28    | 23      |
| 4     | 4        | 2        | 6     | 4    | 2024-11-29    | 20      |
| 3     | 4        | 3        | 8     | 6    | 2024-11-30    | 24      |
| 4     | 5        | 4        | 6     | 4    | 2024-12-01    | 23      |
| 4     | 6        | 4        | 6     | 3    | 2024-12-02    | 23      |
| 5     | 5        | 5        | 4     | 5    | 2024-12-03    | 24      |
| 3     | 5        | 4        | 5     | 2    | 2024-12-04    | 19      |
| 3     | 3        | 3        | 5     | 2    | 2024-12-05    | 16      |
| 3     | 7        | 6        | 3     | 4    | 2024-12-06    | 23      |
| 3     | 4        | 1        | 6     | 7    | 2024-12-07    | 21      |
| 4     | 8        | 6        | 5     | 6    | 2024-12-08    | 29      |
| 4     | 5        | 4        | 5     | 2    | 2024-12-09    | 20      |
| 4     | 6        | 5        | 10    | 4    | 2024-12-10    | 29      |
| 5     | 7        | 6        | 8     | 6    | 2024-12-11    | 32      |
| 4     | 5        | 7        | 4     | 8    | 2024-12-12    | 28      |
| 3     | 6        | 5        | 8     | 7    | 2024-12-13    | 29      |
| 6     | 9        | 7        | 10    | 5    | 2024-12-14    | 37      |
| 6     | 5        | 3        | 12    | 8    | 2024-12-15    | 34      |
| 4     | 6        | 5        | 11    | 4    | 2024-12-16    | 30      |
| 4     | 6        | 6        | 10    | 6    | 2024-12-17    | 32      |
| 4     | 8        | 5        | 7     | 8    | 2024-12-18    | 32      |
| 4     | 9        | 4        | 10    | 5    | 2024-12-19    | 32      |
| 4     | 5        | 5        | 11    | 7    | 2024-12-20    | 32      |
| 5     | 6        | 3        | 8     | 6    | 2024-12-21    | 28      |
| 7     | 8        | 4        | 7     | 5    | 2024-12-22    | 31      |
| 6     | 8        | 3        | 9     | 9    | 2024-12-23    | 35      |
| 4     | 7        | 4        | 11    | 6    | 2024-12-24    | 32      |
| 5     | 5        | 5        | 8     | 4    | 2024-12-25    | 27      |
| 5     | 5        | 4        | 10    | 5    | 2024-12-26    | 29      |
| 6     | 7        | 6        | 7     | 7    | 2024-12-27    | 33      |
| 4     | 7        | 5        | 11    | 6    | 2024-12-28    | 33      |
| 5     | 7        | 6        | 5     | 5    | 2024-12-29    | 28      |
| 6     | 8        | 6        | 7     | 6    | 2024-12-30    | 33      |
| 5     | 5        | 5        | 6     | 7    | 2024-12-31    | 28      |
| 5     | 6        | 4        | 10    | 6    | 2025-01-01    | 31      |
| 6     | 9        | 5        | 10    | 5    | 2025-01-02    | 35      |
| 5     | 6        | 4        | 7     | 4    | 2025-01-03    | 26      |
| 2     | 5        | 1        | 7     | 3    | 2025-01-04    | 18      |
| 2     | 6        | 5        | 4     | 7    | 2025-01-05    | 24      |
| 3     | 6        | 3        | 6     | 6    | 2025-01-06    | 24      |
| 5     | 5        | 4        | 6     | 3    | 2025-01-07    | 23      |
| 2     | 7        | 3        | 7     | 5    | 2025-01-08    | 24      |
| 6     | 5        | 1        | 6     | 4    | 2025-01-09    | 22      |
| 5     | 4        | 3        | 7     | 3    | 2025-01-10    | 22      |
| 3     | 3        | 5        | 9     | 4    | 2025-01-11    | 24      |
| 4     | 5        | 5        | 6     | 4    | 2025-01-12    | 24      |
| 2     | 6        | 3        | 7     | 6    | 2025-01-13    | 24      |
| 4     | 5        | 3        | 6     | 6    | 2025-01-14    | 24      |
| 5     | 4        | 2        | 8     | 4    | 2025-01-15    | 23      |
| 2     | 4        | 2        | 5     | 5    | 2025-01-16    | 18      |
| 3     | 3        | 3        | 3     | 4    | 2025-01-17    | 16      |
| 5     | 2        | 1        | 5     | 2    | 2025-01-18    | 15      |
| 2     | 2        | 3        | 4     | 4    | 2025-01-19    | 15      |
| 2     | 2        | 2        | 3     | 3    | 2025-01-20    | 12      |
| 2     | 8        | 2        | 5     | 0    | 2025-01-21    | 17      |
| 2     | 5        | 3        | 8     | 3    | 2025-01-22    | 21      |
| 3     | 4        | 2        | 3     | 4    | 2025-01-23    | 16      |
| 2     | 6        | 5        | 6     | 4    | 2025-01-24    | 23      |
| 6     | 5        | 1        | 7     | 5    | 2025-01-25    | 24      |
| 3     | 4        | 2        | 5     | 5    | 2025-01-26    | 19      |
| 3     | 3        | 2        | 5     | 3    | 2025-01-27    | 16      |
| 1     | 1        | 2        | 5     | 1    | 2025-01-28    | 10      |
| 4     | 5        | 4        | 4     | 2    | 2025-01-29    | 19      |
| 2     | 3        | 3        | 4     | 4    | 2025-01-30    | 16      |
| 4     | 1        | 3        | 6     | 2    | 2025-01-31    | 16      |
| 4     | 3        | 5        | 4     | 2    | 2025-02-01    | 18      |
| 3     | 3        | 3        | 4     | 4    | 2025-02-02    | 17      |
| 1     | 2        | 2        | 7     | 3    | 2025-02-03    | 15      |
| 1     | 5        | 2        | 2     | 3    | 2025-02-04    | 13      |
| 2     | 3        | 1        | 7     | 3    | 2025-02-05    | 16      |
| 1     | 1        | 1        | 6     | 3    | 2025-02-06    | 12      |
| 1     | 4        | 4        | 5     | 2    | 2025-02-07    | 16      |
| 4     | 6        | 1        | 7     | 3    | 2025-02-08    | 21      |
| 1     | 3        | 1        | 8     | 4    | 2025-02-09    | 17      |
| 5     | 4        | 3        | 6     | 5    | 2025-02-10    | 23      |
| 3     | 3        | 4        | 0     | 3    | 2025-02-11    | 13      |
| 5     | 3        | 5        | 7     | 2    | 2025-02-12    | 22      |
| 4     | 4        | 3        | 5     | 2    | 2025-02-13    | 18      |
| 3     | 4        | 3        | 5     | 2    | 2025-02-14    | 17      |
| 1     | 3        | 4        | 3     | 1    | 2025-02-15    | 12      |
| 1     | 3        | 1        | 5     | 3    | 2025-02-16    | 13      |
| 3     | 4        | 0        | 9     | 3    | 2025-02-17    | 19      |
| 2     | 3        | 4        | 3     | 5    | 2025-02-18    | 17      |
| 3     | 7        | 4        | 4     | 4    | 2025-02-19    | 22      |
| 4     | 0        | 1        | 4     | 3    | 2025-02-20    | 12      |
| 4     | 3        | 1        | 5     | 3    | 2025-02-21    | 16      |
| 1     | 2        | 4        | 7     | 3    | 2025-02-22    | 17      |
| 3     | 3        | 4        | 2     | 5    | 2025-02-23    | 17      |
| 2     | 4        | 4        | 6     | 3    | 2025-02-24    | 19      |
| 4     | 5        | 2        | 5     | 3    | 2025-02-25    | 19      |
| 3     | 7        | 3        | 8     | 2    | 2025-02-26    | 23      |
| 2     | 5        | 2        | 3     | 1    | 2025-02-27    | 13      |
| 4     | 6        | 3        | 3     | 5    | 2025-02-28    | 21      |
| 2     | 2        | 2        | 5     | 3    | 2025-03-01    | 14      |
| 3     | 2        | 3        | 3     | 5    | 2025-03-02    | 16      |
| 2     | 9        | 3        | 7     | 2    | 2025-03-03    | 23      |
| 3     | 4        | 3        | 3     | 2    | 2025-03-04    | 15      |
| 4     | 2        | 2        | 6     | 2    | 2025-03-05    | 16      |
| 1     | 6        | 3        | 5     | 3    | 2025-03-06    | 18      |
| 3     | 1        | 3        | 6     | 4    | 2025-03-07    | 17      |
| 3     | 6        | 2        | 2     | 3    | 2025-03-08    | 16      |
| 1     | 0        | 4        | 2     | 3    | 2025-03-09    | 10      |
| 3     | 2        | 2        | 4     | 4    | 2025-03-10    | 15      |
| 1     | 2        | 1        | 3     | 3    | 2025-03-11    | 10      |
| 3     | 6        | 3        | 5     | 4    | 2025-03-12    | 21      |
| 2     | 4        | 1        | 5     | 4    | 2025-03-13    | 16      |
| 4     | 3        | 3        | 4     | 4    | 2025-03-14    | 18      |
| 4     | 4        | 1        | 6     | 3    | 2025-03-15    | 18      |
| 2     | 3        | 4        | 3     | 4    | 2025-03-16    | 16      |
| 2     | 5        | 5        | 2     | 5    | 2025-03-17    | 19      |
| 6     | 3        | 3        | 4     | 4    | 2025-03-18    | 20      |
| 2     | 3        | 5        | 3     | 3    | 2025-03-19    | 16      |
| 2     | 3        | 5        | 5     | 4    | 2025-03-20    | 19      |
| 4     | 3        | 3        | 5     | 3    | 2025-03-21    | 18      |
| 2     | 3        | 2        | 4     | 0    | 2025-03-22    | 11      |
| 3     | 5        | 1        | 3     | 5    | 2025-03-23    | 17      |
| 1     | 2        | 3        | 2     | 5    | 2025-03-24    | 13      |
| 3     | 6        | 1        | 2     | 2    | 2025-03-25    | 14      |
| 1     | 5        | 3        | 3     | 4    | 2025-03-26    | 16      |
| 1     | 5        | 3        | 6     | 3    | 2025-03-27    | 18      |
| 1     | 4        | 2        | 8     | 4    | 2025-03-28    | 19      |
| 2     | 5        | 2        | 4     | 3    | 2025-03-29    | 16      |
| 4     | 2        | 1        | 3     | 1    | 2025-03-30    | 11      |
| 2     | 3        | 2        | 3     | 3    | 2025-03-31    | 13      |
| 2     | 4        | 4        | 4     | 3    | 2025-04-01    | 17      |
| 2     | 6        | 5        | 2     | 3    | 2025-04-02    | 18      |
| 3     | 4        | 3        | 5     | 5    | 2025-04-03    | 20      |
| 2     | 4        | 3        | 7     | 2    | 2025-04-04    | 18      |
| 1     | 4        | 4        | 2     | 2    | 2025-04-05    | 13      |
| 1     | 4        | 4        | 3     | 4    | 2025-04-06    | 16      |
| 3     | 2        | 3        | 5     | 3    | 2025-04-07    | 16      |
| 3     | 2        | 1        | 3     | 5    | 2025-04-08    | 14      |
| 3     | 4        | 1        | 3     | 5    | 2025-04-09    | 16      |
| 1     | 6        | 4        | 6     | 4    | 2025-04-10    | 21      |
| 2     | 4        | 4        | 6     | 5    | 2025-04-11    | 21      |
| 0     | 3        | 5        | 5     | 2    | 2025-04-12    | 15      |
| 1     | 4        | 4        | 3     | 2    | 2025-04-13    | 14      |
| 2     | 4        | 2        | 3     | 1    | 2025-04-14    | 12      |
| 3     | 4        | 2        | 2     | 4    | 2025-04-15    | 15      |
| 2     | 3        | 3        | 2     | 4    | 2025-04-16    | 14      |
| 2     | 2        | 2        | 5     | 6    | 2025-04-17    | 17      |
| 3     | 3        | 2        | 5     | 3    | 2025-04-18    | 16      |
| 3     | 5        | 3        | 7     | 5    | 2025-04-19    | 23      |
| 3     | 1        | 2        | 8     | 3    | 2025-04-20    | 17      |
| 5     | 3        | 3        | 6     | 2    | 2025-04-21    | 19      |
| 2     | 3        | 4        | 6     | 2    | 2025-04-22    | 17      |
| 2     | 4        | 2        | 3     | 4    | 2025-04-23    | 15      |
| 2     | 4        | 2        | 4     | 3    | 2025-04-24    | 15      |
| 2     | 5        | 1        | 5     | 4    | 2025-04-25    | 17      |
| 2     | 3        | 2        | 4     | 6    | 2025-04-26    | 17      |
| 3     | 4        | 0        | 6     | 4    | 2025-04-27    | 17      |
| 0     | 3        | 0        | 6     | 1    | 2025-04-28    | 10      |
| 2     | 3        | 5        | 5     | 5    | 2025-04-29    | 20      |
| 2     | 5        | 4        | 2     | 1    | 2025-04-30    | 14      |
| 3     | 5        | 2        | 9     | 1    | 2025-05-01    | 20      |
| 4     | 4        | 4        | 5     | 2    | 2025-05-02    | 19      |
| 2     | 2        | 5        | 5     | 3    | 2025-05-03    | 17      |
| 3     | 7        | 3        | 7     | 4    | 2025-05-04    | 24      |
| 0     | 4        | 0        | 4     | 6    | 2025-05-05    | 14      |
| 2     | 1        | 2        | 4     | 3    | 2025-05-06    | 12      |
| 4     | 2        | 1        | 5     | 3    | 2025-05-07    | 15      |
| 3     | 3        | 3        | 6     | 3    | 2025-05-08    | 18      |
| 2     | 4        | 2        | 3     | 1    | 2025-05-09    | 12      |
| 2     | 5        | 2        | 4     | 4    | 2025-05-10    | 17      |
| 3     | 3        | 2        | 6     | 4    | 2025-05-11    | 18      |
| 3     | 3        | 1        | 4     | 3    | 2025-05-12    | 14      |
| 5     | 5        | 2        | 5     | 3    | 2025-05-13    | 20      |
| 4     | 5        | 2        | 4     | 5    | 2025-05-14    | 20      |
| 2     | 3        | 3        | 7     | 4    | 2025-05-15    | 19      |
| 4     | 6        | 3        | 8     | 5    | 2025-05-16    | 26      |
| 4     | 3        | 1        | 5     | 3    | 2025-05-17    | 16      |
| 2     | 4        | 2        | 6     | 4    | 2025-05-18    | 18      |
| 3     | 5        | 1        | 5     | 7    | 2025-05-19    | 21      |
| 2     | 3        | 2        | 5     | 3    | 2025-05-20    | 15      |
| 3     | 4        | 4        | 5     | 1    | 2025-05-21    | 17      |
| 1     | 4        | 3        | 5     | 4    | 2025-05-22    | 17      |
| 2     | 3        | 3        | 5     | 3    | 2025-05-23    | 16      |
| 1     | 4        | 4        | 5     | 5    | 2025-05-24    | 19      |
| 4     | 3        | 2        | 2     | 3    | 2025-05-25    | 14      |
| 2     | 4        | 4        | 3     | 3    | 2025-05-26    | 16      |
| 2     | 4        | 3        | 7     | 5    | 2025-05-27    | 21      |
| 2     | 5        | 2        | 7     | 2    | 2025-05-28    | 18      |
| 4     | 4        | 3        | 6     | 1    | 2025-05-29    | 18      |
| 2     | 5        | 3        | 5     | 3    | 2025-05-30    | 18      |
| 6     | 5        | 2        | 3     | 1    | 2025-05-31    | 17      |
| 4     | 6        | 3        | 6     | 3    | 2025-06-01    | 22      |
| 3     | 2        | 3        | 7     | 3    | 2025-06-02    | 18      |
| 3     | 5        | 1        | 7     | 3    | 2025-06-03    | 19      |
| 1     | 4        | 2        | 6     | 4    | 2025-06-04    | 17      |
| 1     | 5        | 4        | 5     | 3    | 2025-06-05    | 18      |
| 0     | 3        | 4        | 4     | 2    | 2025-06-06    | 13      |
| 3     | 3        | 2        | 8     | 5    | 2025-06-07    | 21      |
| 1     | 3        | 3        | 5     | 4    | 2025-06-08    | 16      |
| 2     | 3        | 2        | 3     | 4    | 2025-06-09    | 14      |
| 1     | 3        | 3        | 4     | 2    | 2025-06-10    | 13      |
| 2     | 2        | 1        | 8     | 5    | 2025-06-11    | 18      |
| 4     | 4        | 2        | 3     | 3    | 2025-06-12    | 16      |
| 3     | 4        | 5        | 5     | 4    | 2025-06-13    | 21      |
| 2     | 5        | 2        | 3     | 3    | 2025-06-14    | 15      |
| 2     | 5        | 1        | 4     | 4    | 2025-06-15    | 16      |
| 3     | 2        | 5        | 5     | 4    | 2025-06-16    | 19      |
| 2     | 4        | 3        | 3     | 5    | 2025-06-17    | 17      |
| 2     | 3        | 2        | 2     | 4    | 2025-06-18    | 13      |
| 5     | 4        | 3        | 6     | 2    | 2025-06-19    | 20      |
| 4     | 0        | 3        | 6     | 4    | 2025-06-20    | 17      |
| 6     | 4        | 1        | 5     | 3    | 2025-06-21    | 19      |
| 2     | 3        | 2        | 5     | 3    | 2025-06-22    | 15      |
| 4     | 4        | 4        | 6     | 2    | 2025-06-23    | 20      |
| 2     | 4        | 2        | 4     | 4    | 2025-06-24    | 16      |
| 0     | 4        | 1        | 4     | 4    | 2025-06-25    | 13      |
| 1     | 4        | 2        | 3     | 4    | 2025-06-26    | 14      |
| 3     | 4        | 0        | 5     | 1    | 2025-06-27    | 13      |
| 3     | 2        | 4        | 3     | 4    | 2025-06-28    | 16      |
| 1     | 4        | 2        | 5     | 4    | 2025-06-29    | 16      |
| 2     | 4        | 1        | 6     | 2    | 2025-06-30    | 15      |
| 2     | 1        | 2        | 5     | 2    | 2025-07-01    | 12      |
| 1     | 6        | 0        | 4     | 2    | 2025-07-02    | 13      |
| 3     | 3        | 2        | 5     | 5    | 2025-07-03    | 18      |
| 4     | 1        | 6        | 6     | 5    | 2025-07-04    | 22      |
| 0     | 5        | 2        | 5     | 7    | 2025-07-05    | 19      |
| 2     | 4        | 2        | 6     | 4    | 2025-07-06    | 18      |
| 2     | 6        | 2        | 5     | 3    | 2025-07-07    | 18      |
| 3     | 2        | 2        | 6     | 3    | 2025-07-08    | 16      |
| 1     | 2        | 3        | 5     | 5    | 2025-07-09    | 16      |
| 2     | 1        | 3        | 3     | 5    | 2025-07-10    | 14      |
| 4     | 4        | 3        | 4     | 5    | 2025-07-11    | 20      |
| 3     | 4        | 2        | 3     | 3    | 2025-07-12    | 15      |
| 1     | 4        | 3        | 5     | 1    | 2025-07-13    | 14      |
| 3     | 5        | 1        | 7     | 6    | 2025-07-14    | 22      |
| 3     | 3        | 4        | 5     | 4    | 2025-07-15    | 19      |
| 2     | 3        | 3        | 5     | 6    | 2025-07-16    | 19      |
| 1     | 6        | 2        | 4     | 5    | 2025-07-17    | 18      |
| 2     | 5        | 3        | 3     | 5    | 2025-07-18    | 18      |
| 3     | 3        | 4        | 2     | 2    | 2025-07-19    | 14      |
| 2     | 2        | 4        | 3     | 4    | 2025-07-20    | 15      |
| 4     | 4        | 4        | 5     | 4    | 2025-07-21    | 21      |
| 1     | 4        | 2        | 5     | 5    | 2025-07-22    | 17      |
| 1     | 7        | 2        | 5     | 2    | 2025-07-23    | 17      |
| 4     | 4        | 1        | 5     | 5    | 2025-07-24    | 19      |
| 2     | 3        | 3        | 6     | 5    | 2025-07-25    | 19      |
| 5     | 2        | 5        | 6     | 5    | 2025-07-26    | 23      |
| 6     | 4        | 1        | 4     | 4    | 2025-07-27    | 19      |
| 1     | 5        | 2        | 5     | 3    | 2025-07-28    | 16      |
| 1     | 2        | 3        | 2     | 5    | 2025-07-29    | 13      |
| 4     | 3        | 1        | 5     | 4    | 2025-07-30    | 17      |
| 5     | 4        | 4        | 3     | 4    | 2025-07-31    | 20      |
| 0     | 5        | 4        | 6     | 4    | 2025-08-01    | 19      |
| 3     | 2        | 4        | 8     | 7    | 2025-08-02    | 24      |
| 3     | 5        | 0        | 4     | 4    | 2025-08-03    | 16      |
| 5     | 3        | 4        | 6     | 5    | 2025-08-04    | 23      |
| 4     | 4        | 2        | 4     | 3    | 2025-08-05    | 17      |
| 3     | 5        | 2        | 6     | 5    | 2025-08-06    | 21      |
| 5     | 5        | 2        | 7     | 5    | 2025-08-07    | 24      |
| 3     | 6        | 7        | 3     | 3    | 2025-08-08    | 22      |
| 3     | 6        | 3        | 4     | 3    | 2025-08-09    | 19      |
| 4     | 3        | 2        | 5     | 4    | 2025-08-10    | 18      |
| 3     | 4        | 1        | 5     | 4    | 2025-08-11    | 17      |
| 5     | 4        | 1        | 5     | 4    | 2025-08-12    | 19      |
| 4     | 3        | 3        | 5     | 3    | 2025-08-13    | 18      |
| 5     | 5        | 0        | 5     | 3    | 2025-08-14    | 18      |
| 3     | 3        | 1        | 4     | 4    | 2025-08-15    | 15      |
| 1     | 4        | 4        | 7     | 6    | 2025-08-16    | 22      |
| 2     | 5        | 2        | 5     | 7    | 2025-08-17    | 21      |
| 6     | 6        | 3        | 8     | 5    | 2025-08-18    | 28      |
| 3     | 3        | 2        | 8     | 3    | 2025-08-19    | 19      |
| 1     | 5        | 4        | 6     | 5    | 2025-08-20    | 21      |
| 5     | 7        | 3        | 6     | 5    | 2025-08-21    | 26      |
| 4     | 6        | 3        | 7     | 6    | 2025-08-22    | 26      |
| 1     | 5        | 3        | 4     | 2    | 2025-08-23    | 15      |
| 3     | 3        | 3        | 2     | 5    | 2025-08-24    | 16      |
| 2     | 3        | 4        | 4     | 5    | 2025-08-25    | 18      |
| 3     | 5        | 3        | 8     | 3    | 2025-08-26    | 22      |
| 2     | 4        | 4        | 5     | 6    | 2025-08-27    | 21      |
| 1     | 5        | 2        | 3     | 5    | 2025-08-28    | 16      |
| 2     | 3        | 3        | 6     | 3    | 2025-08-29    | 17      |
| 2     | 2        | 2        | 6     | 8    | 2025-08-30    | 20      |
| 3     | 6        | 3        | 4     | 3    | 2025-08-31    | 19      |
| 4     | 5        | 2        | 7     | 3    | 2025-09-01    | 21      |
| 3     | 5        | 3        | 7     | 4    | 2025-09-02    | 22      |
| 3     | 4        | 4        | 6     | 5    | 2025-09-03    | 22      |
| 3     | 3        | 2        | 7     | 5    | 2025-09-04    | 20      |
| 2     | 4        | 4        | 5     | 3    | 2025-09-05    | 18      |
| 3     | 5        | 4        | 5     | 4    | 2025-09-06    | 21      |
| 2     | 3        | 3        | 8     | 3    | 2025-09-07    | 19      |
| 5     | 5        | 5        | 7     | 4    | 2025-09-08    | 26      |
| 2     | 5        | 5        | 9     | 6    | 2025-09-09    | 27      |
| 4     | 5        | 3        | 6     | 5    | 2025-09-10    | 23      |
| 5     | 3        | 2        | 4     | 3    | 2025-09-11    | 17      |
| 5     | 4        | 4        | 2     | 4    | 2025-09-12    | 19      |
| 0     | 4        | 3        | 4     | 4    | 2025-09-13    | 15      |
| 4     | 3        | 3        | 5     | 4    | 2025-09-14    | 19      |
| 1     | 4        | 4        | 5     | 3    | 2025-09-15    | 17      |
| 4     | 3        | 5        | 5     | 5    | 2025-09-16    | 22      |
| 4     | 3        | 3        | 4     | 3    | 2025-09-17    | 17      |
| 4     | 4        | 4        | 7     | 2    | 2025-09-18    | 21      |
| 5     | 7        | 3        | 7     | 5    | 2025-09-19    | 27      |
| 2     | 3        | 3        | 4     | 5    | 2025-09-20    | 17      |
| 1     | 3        | 4        | 6     | 3    | 2025-09-21    | 17      |
| 6     | 5        | 3        | 4     | 3    | 2025-09-22    | 21      |
| 2     | 6        | 2        | 4     | 4    | 2025-09-23    | 18      |
| 4     | 4        | 3        | 5     | 5    | 2025-09-24    | 21      |
| 5     | 2        | 4        | 4     | 4    | 2025-09-25    | 19      |
| 4     | 1        | 2        | 3     | 3    | 2025-09-26    | 13      |
| 5     | 5        | 2        | 7     | 5    | 2025-09-27    | 24      |
| 6     | 3        | 2        | 4     | 3    | 2025-09-28    | 18      |
| 3     | 4        | 3        | 2     | 6    | 2025-09-29    | 18      |
| 5     | 2        | 2        | 7     | 4    | 2025-09-30    | 20      |
| 3     | 4        | 5        | 6     | 5    | 2025-10-01    | 23      |
| 5     | 1        | 3        | 8     | 3    | 2025-10-02    | 20      |
| 3     | 4        | 4        | 9     | 5    | 2025-10-03    | 25      |
| 3     | 7        | 5        | 5     | 4    | 2025-10-04    | 24      |
| 3     | 2        | 5        | 6     | 7    | 2025-10-05    | 23      |
| 3     | 4        | 6        | 8     | 3    | 2025-10-06    | 24      |
| 2     | 4        | 3        | 7     | 4    | 2025-10-07    | 20      |
| 2     | 3        | 3        | 6     | 3    | 2025-10-08    | 17      |
| 3     | 4        | 4        | 7     | 9    | 2025-10-09    | 27      |
| 4     | 2        | 2        | 6     | 2    | 2025-10-10    | 16      |
| 4     | 4        | 3        | 5     | 3    | 2025-10-11    | 19      |
| 3     | 4        | 3        | 4     | 4    | 2025-10-12    | 18      |
| 4     | 2        | 3        | 7     | 4    | 2025-10-13    | 20      |
| 3     | 5        | 3        | 5     | 2    | 2025-10-14    | 18      |
| 3     | 4        | 3        | 6     | 5    | 2025-10-15    | 21      |
| 3     | 5        | 4        | 4     | 4    | 2025-10-16    | 20      |
| 5     | 5        | 4        | 8     | 3    | 2025-10-17    | 25      |
| 3     | 1        | 5        | 7     | 2    | 2025-10-18    | 18      |
| 1     | 4        | 2        | 5     | 5    | 2025-10-19    | 17      |
| 3     | 3        | 2        | 4     | 5    | 2025-10-20    | 17      |
| 1     | 5        | 2        | 7     | 6    | 2025-10-21    | 21      |
| 3     | 4        | 7        | 7     | 6    | 2025-10-22    | 27      |
| 2     | 3        | 3        | 5     | 4    | 2025-10-23    | 17      |
| 3     | 6        | 3        | 3     | 4    | 2025-10-24    | 19      |
| 4     | 4        | 1        | 4     | 5    | 2025-10-25    | 18      |
| 3     | 6        | 5        | 6     | 2    | 2025-10-26    | 22      |
| 0     | 6        | 5        | 6     | 3    | 2025-10-27    | 20      |
| 4     | 5        | 4        | 3     | 3    | 2025-10-28    | 19      |
| 3     | 3        | 3        | 2     | 3    | 2025-10-29    | 14      |
| 4     | 6        | 6        | 5     | 6    | 2025-10-30    | 27      |
| 5     | 7        | 3        | 7     | 5    | 2025-10-31    | 27      |
| 3     | 4        | 5        | 5     | 5    | 2025-11-01    | 22      |
| 2     | 6        | 4        | 4     | 9    | 2025-11-02    | 25      |
| 5     | 4        | 3        | 9     | 4    | 2025-11-03    | 25      |
| 4     | 6        | 3        | 7     | 8    | 2025-11-04    | 28      |
| 5     | 6        | 3        | 8     | 8    | 2025-11-05    | 30      |
| 4     | 7        | 3        | 8     | 4    | 2025-11-06    | 26      |
| 4     | 7        | 4        | 9     | 4    | 2025-11-07    | 28      |
| 3     | 7        | 2        | 7     | 6    | 2025-11-08    | 25      |
| 6     | 6        | 6        | 4     | 7    | 2025-11-09    | 29      |
| 3     | 7        | 6        | 7     | 4    | 2025-11-10    | 27      |
| 3     | 5        | 5        | 7     | 5    | 2025-11-11    | 25      |
| 2     | 4        | 5        | 10    | 6    | 2025-11-12    | 27      |
| 4     | 5        | 4        | 9     | 0    | 2025-11-13    | 22      |
| 4     | 7        | 5        | 8     | 6    | 2025-11-14    | 30      |
| 4     | 4        | 5        | 5     | 5    | 2025-11-15    | 23      |
| 4     | 6        | 4        | 7     | 8    | 2025-11-16    | 29      |
| 7     | 5        | 4        | 5     | 7    | 2025-11-17    | 28      |
| 4     | 7        | 4        | 9     | 6    | 2025-11-18    | 30      |
| 5     | 6        | 4        | 9     | 3    | 2025-11-19    | 27      |
| 6     | 6        | 2        | 8     | 7    | 2025-11-20    | 29      |
| 2     | 2        | 1        | 5     | 3    | 2025-11-21    | 13      |
| 2     | 3        | 4        | 8     | 5    | 2025-11-22    | 22      |
| 3     | 6        | 3        | 9     | 4    | 2025-11-23    | 25      |
| 2     | 7        | 4        | 7     | 5    | 2025-11-24    | 25      |
| 3     | 5        | 2        | 4     | 3    | 2025-11-25    | 17      |
| 2     | 4        | 2        | 5     | 3    | 2025-11-26    | 16      |
| 2     | 7        | 3        | 4     | 3    | 2025-11-27    | 19      |
| 3     | 4        | 0        | 6     | 5    | 2025-11-28    | 18      |
| 2     | 4        | 3        | 8     | 8    | 2025-11-29    | 25      |
| 3     | 1        | 3        | 6     | 2    | 2025-11-30    | 15      |
| 3     | 1        | 3        | 5     | 6    | 2025-12-01    | 18      |
| 3     | 3        | 4        | 5     | 4    | 2025-12-02    | 19      |
| 2     | 1        | 2        | 4     | 7    | 2025-12-03    | 16      |
| 0     | 4        | 3        | 2     | 5    | 2025-12-04    | 14      |
| 1     | 4        | 3        | 5     | 5    | 2025-12-05    | 18      |
| 2     | 2        | 3        | 6     | 3    | 2025-12-06    | 16      |
| 2     | 7        | 1        | 5     | 6    | 2025-12-07    | 21      |
| 1     | 3        | 4        | 4     | 0    | 2025-12-08    | 12      |
| 2     | 2        | 3        | 4     | 2    | 2025-12-09    | 13      |
| 4     | 2        | 0        | 4     | 2    | 2025-12-10    | 12      |
| 0     | 5        | 2        | 8     | 3    | 2025-12-11    | 18      |
| 2     | 1        | 2        | 5     | 5    | 2025-12-12    | 15      |
| 3     | 5        | 1        | 6     | 3    | 2025-12-13    | 18      |
| 2     | 6        | 2        | 5     | 4    | 2025-12-14    | 19      |
| 1     | 2        | 5        | 3     | 4    | 2025-12-15    | 15      |
| 4     | 2        | 3        | 6     | 3    | 2025-12-16    | 18      |
| 3     | 4        | 1        | 4     | 4    | 2025-12-17    | 16      |
| 0     | 2        | 1        | 3     | 2    | 2025-12-18    | 8       |
| 2     | 6        | 4        | 5     | 5    | 2025-12-19    | 22      |
| 2     | 3        | 4        | 4     | 1    | 2025-12-20    | 14      |
| 2     | 3        | 0        | 3     | 5    | 2025-12-21    | 13      |
| 3     | 4        | 3        | 4     | 3    | 2025-12-22    | 17      |
| 2     | 1        | 5        | 6     | 3    | 2025-12-23    | 17      |
| 1     | 3        | 3        | 4     | 2    | 2025-12-24    | 13      |
| 5     | 4        | 4        | 4     | 4    | 2025-12-25    | 21      |
| 3     | 4        | 3        | 2     | 2    | 2025-12-26    | 14      |
| 5     | 3        | 1        | 5     | 3    | 2025-12-27    | 17      |
| 4     | 4        | 1        | 6     | 6    | 2025-12-28    | 21      |
| 1     | 5        | 3        | 7     | 4    | 2025-12-29    | 20      |
| 1     | 4        | 4        | 3     | 4    | 2025-12-30    | 16      |
| 1     | 4        | 1        | 5     | 6    | 2025-12-31    | 17      |
| 1     | 4        | 4        | 6     | 4    | 2026-01-01    | 19      |
| 5     | 3        | 3        | 5     | 6    | 2026-01-02    | 22      |
| 2     | 4        | 2        | 2     | 5    | 2026-01-03    | 15      |
| 5     | 2        | 4        | 7     | 0    | 2026-01-04    | 18      |
| 2     | 2        | 2        | 4     | 4    | 2026-01-05    | 14      |
| 3     | 5        | 4        | 3     | 4    | 2026-01-06    | 19      |
| 1     | 3        | 2        | 4     | 3    | 2026-01-07    | 13      |
| 2     | 3        | 2        | 6     | 2    | 2026-01-08    | 15      |
| 1     | 5        | 2        | 5     | 2    | 2026-01-09    | 15      |
| 5     | 4        | 3        | 4     | 0    | 2026-01-10    | 16      |
| 1     | 2        | 0        | 4     | 2    | 2026-01-11    | 9       |
| 1     | 5        | 6        | 5     | 1    | 2026-01-12    | 18      |
| 3     | 5        | 3        | 6     | 3    | 2026-01-13    | 20      |
| 1     | 3        | 1        | 4     | 3    | 2026-01-14    | 12      |
| 1     | 4        | 2        | 7     | 5    | 2026-01-15    | 19      |
| 2     | 3        | 3        | 3     | 2    | 2026-01-16    | 13      |
| 1     | 2        | 3        | 5     | 2    | 2026-01-17    | 13      |
| 2     | 3        | 2        | 5     | 3    | 2026-01-18    | 15      |
| 2     | 5        | 4        | 3     | 5    | 2026-01-19    | 19      |
| 3     | 3        | 3        | 2     | 4    | 2026-01-20    | 15      |
| 3     | 4        | 3        | 6     | 4    | 2026-01-21    | 20      |
| 2     | 3        | 4        | 3     | 5    | 2026-01-22    | 17      |
| 0     | 3        | 3        | 5     | 4    | 2026-01-23    | 15      |
| 3     | 3        | 4        | 6     | 4    | 2026-01-24    | 20      |

---
## Q04

**Question:** What is the monthly active user (MAU) count by platform (PSN Free, PSN Paid, Xbox, Steam, Other) from January 2024 to October 2025? Output one row per month, with separate columns for PSN Free, PSN Paid, Xbox, Steam, Other, and overall.

```sql
WITH psn_free_users AS (
  SELECT
    userId AS openid,
    GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate))) AS psn_free_start_date
  FROM `lufeng-demo.tencent_game.dl2_ps_plus_players`
  GROUP BY 1
),
dwd_user_day AS (
  SELECT
    dtstatdate AS activity_date,
    FORMAT_DATE('%Y-%m', dtstatdate) AS activity_month,
    openid,
    os
  FROM `lufeng-demo.tencent_game.dwd_dl2_player_active_d`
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
    a.activity_month,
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
  activity_month,
  COUNT(DISTINCT CASE WHEN platform = 'PSN Free' THEN openid END) AS PSN_Free,
  COUNT(DISTINCT CASE WHEN platform = 'PSN Paid' THEN openid END) AS PSN_Paid,
  COUNT(DISTINCT CASE WHEN platform = 'Xbox' THEN openid END) AS Xbox,
  COUNT(DISTINCT CASE WHEN platform = 'Steam' THEN openid END) AS Steam,
  COUNT(DISTINCT CASE WHEN platform = 'Other' THEN openid END) AS Other,
  COUNT(DISTINCT openid) AS overall
FROM monthly_user_platform
GROUP BY activity_month
ORDER BY activity_month
;
```

**Result:**

| activity_month | PSN_Free | PSN_Paid | Xbox | Steam | Other | overall |
| -------------- | -------- | -------- | ---- | ----- | ----- | ------- |
| 2024-01 | 0 | 1 | 1 | 2 | 1 | 5 |
| 2024-02 | 0 | 2 | 2 | 3 | 2 | 9 |
| 2024-03 | 0 | 4 | 3 | 4 | 2 | 13 |
| 2024-04 | 0 | 5 | 4 | 5 | 3 | 17 |
| 2024-05 | 0 | 7 | 5 | 6 | 3 | 21 |
| 2024-06 | 0 | 9 | 5 | 7 | 4 | 25 |
| 2024-07 | 0 | 10 | 6 | 8 | 5 | 29 |
| 2024-08 | 0 | 11 | 6 | 9 | 5 | 31 |
| 2024-09 | 0 | 12 | 7 | 10 | 6 | 35 |
| 2024-10 | 0 | 12 | 8 | 11 | 7 | 38 |
| 2024-11 | 6 | 12 | 9 | 12 | 8 | 43 |
| 2024-12 | 10 | 8 | 10 | 14 | 8 | 50 |
| 2025-01 | 10 | 8 | 10 | 14 | 8 | 50 |
| 2025-02 | 10 | 8 | 10 | 14 | 8 | 50 |
| 2025-03 | 10 | 8 | 10 | 14 | 8 | 50 |
| 2025-04 | 10 | 8 | 10 | 13 | 8 | 49 |
| 2025-05 | 10 | 8 | 10 | 14 | 8 | 50 |
| 2025-06 | 10 | 7 | 10 | 14 | 8 | 49 |
| 2025-07 | 10 | 8 | 10 | 14 | 8 | 50 |
| 2025-08 | 10 | 8 | 10 | 14 | 8 | 50 |
| 2025-09 | 10 | 8 | 10 | 14 | 8 | 50 |
| 2025-10 | 10 | 8 | 10 | 14 | 8 | 50 |

---

## Q05

**Question:** What is the distribution of active user counts by main-quest progression stages (Prolog quest 1-3, Oldtown quest 4-10, Citycenter quest 11+, Finished) across different platforms (PSN Free, PSN Paid, Xbox, Steam, Other and Total) for active users  during the PS+ campaign period from November 19, 2024 to July 15, 2025? Progression is measured from the player's registration date to the end of the period.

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
  FROM `lufeng-demo.tencent_game.dwd_dl2_player_active_d`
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
  FROM `lufeng-demo.tencent_game.dwm_dl2_full_register_and_active_d_nologinchannel`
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
  FROM `lufeng-demo.tencent_game.dl2_ps_plus_players`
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
  LEFT JOIN `lufeng-demo.tencent_game.quests` t
    ON t.user = u.openid
   AND t.category = 'Main'
   AND DATE(t.timestamp) BETWEEN u.reg_date AND p.end_date
  LEFT JOIN `lufeng-demo.tencent_game.dim_quest_objective_info` d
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

**Result:**

| other | progression_segment      | psn_free | psn_paid | steam | total_users | xbox |
| ----- | ------------------------ | -------- | -------- | ----- | ----------- | ---- |
| 1     | 1 Prolog (quest 1-3)     | 2        | 1        | 3     | 9           | 2    |
| 2     | 2 Oldtown (quest 4-10)   | 3        | 2        | 3     | 13          | 3    |
| 3     | 3 Citycenter (quest 11+) | 2        | 2        | 3     | 12          | 2    |
| 1     | 4 Finished               | 2        | 2        | 3     | 10          | 2    |

---

## Q06

**Question:** What is the monthly playtime in hours by platform (PSN Free, PSN Paid, Xbox, Steam, Other) from January 2024 to October 2025? Output one row per month per platform, aggregated over the month.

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
  FROM `lufeng-demo.tencent_game.dl2_ps_plus_players`
  GROUP BY 1
),
dwd_user_day AS (
  SELECT
    a.dtstatdate AS activity_date,
    DATE_TRUNC(a.dtstatdate, MONTH) AS month_start,
    a.openid,
    a.os,
    SUM(a.online_time) / 3600.0 AS playtime_hrs
  FROM `lufeng-demo.tencent_game.dwd_dl2_player_active_d` a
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
  FORMAT_DATE('%Y-%m', g.month_start) AS activity_month,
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

**Result:**

| activity_month | platform | playtime_hrs       |
| -------------- | -------- | ------------------ |
| 2024-01 | PSN Free | 0.0                |
| 2024-01 | PSN Paid | 53.11333333333333  |
| 2024-01 | Xbox     | 32.89694444444444  |
| 2024-01 | Steam    | 54.56222222222223  |
| 2024-01 | Other    | 42.68333333333333  |
| 2024-02 | PSN Free | 0.0                |
| 2024-02 | PSN Paid | 119.18055555555554 |
| 2024-02 | Xbox     | 159.10555555555553 |
| 2024-02 | Steam    | 115.48472222222222 |
| 2024-02 | Other    | 88.36416666666668  |
| 2024-03 | PSN Free | 0.0                |
| 2024-03 | PSN Paid | 226.91666666666663 |
| 2024-03 | Xbox     | 190.63250000000002 |
| 2024-03 | Steam    | 141.34194444444447 |
| 2024-03 | Other    | 94.60388888888886  |
| 2024-04 | PSN Free | 0.0                |
| 2024-04 | PSN Paid | 276.77750000000003 |
| 2024-04 | Xbox     | 200.0566666666667  |
| 2024-04 | Steam    | 174.99972222222226 |
| 2024-04 | Other    | 133.5547222222222  |
| 2024-05 | PSN Free | 0.0                |
| 2024-05 | PSN Paid | 331.5425           |
| 2024-05 | Xbox     | 279.37222222222215 |
| 2024-05 | Steam    | 250.5063888888889  |
| 2024-05 | Other    | 144.56666666666666 |
| 2024-06 | PSN Free | 0.0                |
| 2024-06 | PSN Paid | 345.7969444444444  |
| 2024-06 | Xbox     | 262.3755555555556  |
| 2024-06 | Steam    | 351.7297222222221  |
| 2024-06 | Other    | 140.30444444444447 |
| 2024-07 | PSN Free | 0.0                |
| 2024-07 | PSN Paid | 358.7855555555555  |
| 2024-07 | Xbox     | 293.02777777777777 |
| 2024-07 | Steam    | 303.78277777777765 |
| 2024-07 | Other    | 172.36833333333337 |
| 2024-08 | PSN Free | 0.0                |
| 2024-08 | PSN Paid | 471.6655555555555  |
| 2024-08 | Xbox     | 246.46083333333337 |
| 2024-08 | Steam    | 327.49027777777764 |
| 2024-08 | Other    | 211.65555555555557 |
| 2024-09 | PSN Free | 0.0                |
| 2024-09 | PSN Paid | 336.5297222222223  |
| 2024-09 | Xbox     | 302.6519444444445  |
| 2024-09 | Steam    | 347.4111111111111  |
| 2024-09 | Other    | 195.8108333333333  |
| 2024-10 | PSN Free | 0.0                |
| 2024-10 | PSN Paid | 436.8613888888887  |
| 2024-10 | Xbox     | 278.39222222222224 |
| 2024-10 | Steam    | 378.86944444444435 |
| 2024-10 | Other    | 251.02944444444447 |
| 2024-11 | PSN Free | 118.59416666666667 |
| 2024-11 | PSN Paid | 519.7386111111111  |
| 2024-11 | Xbox     | 467.856388888889   |
| 2024-11 | Steam    | 590.9474999999999  |
| 2024-11 | Other    | 375.5491666666667  |
| 2024-12 | PSN Free | 611.9274999999998  |
| 2024-12 | PSN Paid | 402.6561111111112  |
| 2024-12 | Xbox     | 512.0494444444445  |
| 2024-12 | Steam    | 729.7555555555556  |
| 2024-12 | Other    | 403.447777777778   |
| 2025-01 | PSN Free | 456.50416666666683 |
| 2025-01 | PSN Paid | 252.095            |
| 2025-01 | Xbox     | 378.87861111111096 |
| 2025-01 | Steam    | 541.3866666666667  |
| 2025-01 | Other    | 313.71416666666664 |
| 2025-02 | PSN Free | 356.108888888889   |
| 2025-02 | PSN Paid | 220.37249999999997 |
| 2025-02 | Xbox     | 255.79194444444437 |
| 2025-02 | Steam    | 437.02111111111105 |
| 2025-02 | Other    | 194.4988888888889  |
| 2025-03 | PSN Free | 376.5780555555554  |
| 2025-03 | PSN Paid | 203.58277777777778 |
| 2025-03 | Xbox     | 294.2425           |
| 2025-03 | Steam    | 376.57944444444445 |
| 2025-03 | Other    | 227.15972222222217 |
| 2025-04 | PSN Free | 389.0819444444444  |
| 2025-04 | PSN Paid | 247.76000000000002 |
| 2025-04 | Xbox     | 298.4508333333333  |
| 2025-04 | Steam    | 411.63444444444445 |
| 2025-04 | Other    | 195.82361111111112 |
| 2025-05 | PSN Free | 400.325            |
| 2025-05 | PSN Paid | 207.155            |
| 2025-05 | Xbox     | 341.75722222222214 |
| 2025-05 | Steam    | 484.54916666666657 |
| 2025-05 | Other    | 242.04999999999998 |
| 2025-06 | PSN Free | 387.8649999999999  |
| 2025-06 | PSN Paid | 229.09666666666664 |
| 2025-06 | Xbox     | 323.568888888889   |
| 2025-06 | Steam    | 445.99805555555537 |
| 2025-06 | Other    | 210.8016666666667  |
| 2025-07 | PSN Free | 385.42222222222216 |
| 2025-07 | PSN Paid | 209.63166666666672 |
| 2025-07 | Xbox     | 388.0163888888889  |
| 2025-07 | Steam    | 444.26499999999993 |
| 2025-07 | Other    | 206.12111111111116 |
| 2025-08 | PSN Free | 472.5602777777778  |
| 2025-08 | PSN Paid | 254.7291666666666  |
| 2025-08 | Xbox     | 380.15166666666676 |
| 2025-08 | Steam    | 501.556388888889   |
| 2025-08 | Other    | 270.39916666666664 |
| 2025-09 | PSN Free | 398.8858333333334  |
| 2025-09 | PSN Paid | 301.458611111111   |
| 2025-09 | Xbox     | 356.1213888888888  |
| 2025-09 | Steam    | 456.6911111111112  |
| 2025-09 | Other    | 309.76194444444457 |
| 2025-10 | PSN Free | 448.171111111111   |
| 2025-10 | PSN Paid | 338.9766666666667  |
| 2025-10 | Xbox     | 389.2016666666667  |
| 2025-10 | Steam    | 522.5280555555557  |
| 2025-10 | Other    | 289.3172222222223  |

---

## Q07

**Question:** What is the monthly active user (MAU) count by platform (PSN Free, PSN Paid, Xbox, Steam, Other (Epic, etc.)) from January 2024 to December 2025? Output one row per month, with separate columns for PSN Free, PSN Paid, Xbox, Steam, and Other (Epic, etc.).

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
  FROM `lufeng-demo.tencent_game.dwd_dl2_player_active_d` a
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
  FROM `lufeng-demo.tencent_game.dl2_ps_plus_players`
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
  FORMAT_DATE('%Y-%m', month_start) AS activity_month,
  COUNT(DISTINCT IF(platform = 'PSN Free', openid, NULL)) AS psn_free,
  COUNT(DISTINCT IF(platform = 'PSN Paid', openid, NULL)) AS psn_paid,
  COUNT(DISTINCT IF(platform = 'Xbox', openid, NULL)) AS xbox,
  COUNT(DISTINCT IF(platform = 'Steam', openid, NULL)) AS steam,
  COUNT(DISTINCT IF(platform = 'Other', openid, NULL)) AS other
FROM monthly_user_platform
GROUP BY month_start
ORDER BY month_start;
```

**Result:**

| activity_month | other | psn_free | psn_paid | steam | xbox |
| -------------- | ----- | -------- | -------- | ----- | ---- |
| 2024-01 | 1     | 0        | 1        | 2     | 1    |
| 2024-02 | 2     | 0        | 2        | 3     | 2    |
| 2024-03 | 2     | 0        | 4        | 4     | 3    |
| 2024-04 | 3     | 0        | 5        | 5     | 4    |
| 2024-05 | 3     | 0        | 7        | 6     | 5    |
| 2024-06 | 4     | 0        | 9        | 7     | 5    |
| 2024-07 | 5     | 0        | 10       | 8     | 6    |
| 2024-08 | 5     | 0        | 11       | 9     | 6    |
| 2024-09 | 6     | 0        | 12       | 10    | 7    |
| 2024-10 | 7     | 0        | 12       | 11    | 8    |
| 2024-11 | 8     | 6        | 12       | 12    | 9    |
| 2024-12 | 8     | 10       | 8        | 14    | 10   |
| 2025-01 | 8     | 10       | 8        | 14    | 10   |
| 2025-02 | 8     | 10       | 8        | 14    | 10   |
| 2025-03 | 8     | 10       | 8        | 14    | 10   |
| 2025-04 | 8     | 10       | 8        | 13    | 10   |
| 2025-05 | 8     | 10       | 8        | 14    | 10   |
| 2025-06 | 8     | 10       | 7        | 14    | 10   |
| 2025-07 | 8     | 10       | 8        | 14    | 10   |
| 2025-08 | 8     | 10       | 8        | 14    | 10   |
| 2025-09 | 8     | 10       | 8        | 14    | 10   |
| 2025-10 | 8     | 10       | 8        | 14    | 10   |
| 2025-11 | 8     | 10       | 8        | 14    | 10   |
| 2025-12 | 8     | 10       | 8        | 14    | 10   |

---

## Q08

**Question:** What is the pay rate distribution across platforms (PSN Free, PSN Paid, Xbox, Steam, Other (Epic, etc.)) from January 2024 to December 2025? Output one row per month, with separate columns for PSN Free, PSN Paid, Xbox, Steam, and Other (Epic, etc.), aggregated over the month.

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
  FROM `lufeng-demo.tencent_game.dl2_ps_plus_players`
  GROUP BY 1
),
dwd_user_day AS (
  SELECT
    a.dtstatdate AS activity_date,
    DATE_TRUNC(a.dtstatdate, MONTH) AS month_start,
    a.openid,
    a.os
  FROM `lufeng-demo.tencent_game.dwd_dl2_player_active_d` a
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
  FROM `lufeng-demo.tencent_game.ods_dl2_igc_d` t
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
  FORMAT_DATE('%Y-%m', m.month_start) AS activity_month,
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

**Result:**

| activity_month | other_pay_rate      | psn_free_pay_rate | psn_paid_pay_rate   | steam_pay_rate      | xbox_pay_rate       |
| -------------- | ------------------- | ----------------- | ------------------- | ------------------- | ------------------- |
| 2024-01 | 0.0                 | NULL              | 0.0                 | 0.0                 | 0.0                 |
| 2024-02 | 0.0                 | NULL              | 0.0                 | 0.0                 | 1.0                 |
| 2024-03 | 0.5                 | NULL              | 0.25                | 0.0                 | 0.0                 |
| 2024-04 | 0.0                 | NULL              | 0.0                 | 0.2                 | 0.0                 |
| 2024-05 | 0.3333333333333333  | NULL              | 0.2857142857142857  | 0.0                 | 0.0                 |
| 2024-06 | 0.0                 | NULL              | 0.0                 | 0.14285714285714285 | 0.0                 |
| 2024-07 | 0.0                 | NULL              | 0.1                 | 0.0                 | 0.3333333333333333  |
| 2024-08 | 0.0                 | NULL              | 0.2727272727272727  | 0.1111111111111111  | 0.16666666666666666 |
| 2024-09 | 0.0                 | NULL              | 0.08333333333333333 | 0.1                 | 0.0                 |
| 2024-10 | 0.14285714285714285 | NULL              | 0.0                 | 0.09090909090909091 | 0.125               |
| 2024-11 | 0.125               | 0.0               | 0.08333333333333333 | 0.25                | 0.2222222222222222  |
| 2024-12 | 0.125               | 0.0               | 0.25                | 0.14285714285714285 | 0.0                 |
| 2025-01 | 0.0                 | 0.1               | 0.125               | 0.14285714285714285 | 0.0                 |
| 2025-02 | 0.0                 | 0.0               | 0.0                 | 0.14285714285714285 | 0.1                 |
| 2025-03 | 0.0                 | 0.2               | 0.0                 | 0.0                 | 0.0                 |
| 2025-04 | 0.0                 | 0.0               | 0.125               | 0.07692307692307693 | 0.1                 |
| 2025-05 | 0.0                 | 0.1               | 0.0                 | 0.07142857142857142 | 0.0                 |
| 2025-06 | 0.0                 | 0.0               | 0.2857142857142857  | 0.07142857142857142 | 0.0                 |
| 2025-07 | 0.0                 | 0.0               | 0.0                 | 0.14285714285714285 | 0.2                 |
| 2025-08 | 0.125               | 0.0               | 0.125               | 0.0                 | 0.0                 |
| 2025-09 | 0.0                 | 0.2               | 0.125               | 0.07142857142857142 | 0.1                 |
| 2025-10 | 0.0                 | 0.0               | 0.125               | 0.0                 | 0.0                 |
| 2025-11 | 0.0                 | 0.0               | 0.125               | 0.35714285714285715 | 0.1                 |
| 2025-12 | 0.0                 | 0.0               | 0.0                 | 0.07142857142857142 | 0.0                 |

---

## Q09

**Question:** What is the ARPPU (Average Revenue Per Paying User) by platform (PSN Free, PSN Paid, Xbox, Steam, Other (Epic, etc.)) from January 2024 to December 2025? Output one row per month, with separate columns for PSN Free, PSN Paid, Xbox, Steam, and Other (Epic, etc.). DWD version attributes payer revenue by the user's active platform(s) in the same month.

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
  FROM `lufeng-demo.tencent_game.dl2_ps_plus_players`
  GROUP BY 1
),
dwd_user_day AS (
  SELECT
    a.dtstatdate AS activity_date,
    DATE_TRUNC(a.dtstatdate, MONTH) AS month_start,
    a.openid,
    a.os
  FROM `lufeng-demo.tencent_game.dwd_dl2_player_active_d` a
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
  FROM `lufeng-demo.tencent_game.ods_dl2_igc_d` t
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
  FORMAT_DATE('%Y-%m', m.month_start) AS activity_month,
  MAX(IF(a.platform = 'PSN Free', a.arppu, NULL)) AS PSN_Free,
  MAX(IF(a.platform = 'PSN Paid', a.arppu, NULL)) AS PSN_Paid,
  MAX(IF(a.platform = 'Xbox', a.arppu, NULL)) AS Xbox,
  MAX(IF(a.platform = 'Steam', a.arppu, NULL)) AS Steam,
  MAX(IF(a.platform = 'Other', a.arppu, NULL)) AS Other
FROM months m
LEFT JOIN arppu_base a
  ON a.month_start = m.month_start
GROUP BY m.month_start
ORDER BY m.month_start;
```

**Result:**

| activity_month | PSN_Free | PSN_Paid           | Xbox               | Steam              | Other |
| -------------- | -------- | ------------------ | ------------------ | ------------------ | ----- |
| 2024-01        | NULL     | NULL               | NULL               | NULL               | NULL  |
| 2024-02        | NULL     | NULL               | 14.989999999999998 | NULL               | NULL  |
| 2024-03        | NULL     | 29.99              | NULL               | NULL               | 19.99 |
| 2024-04        | NULL     | NULL               | NULL               | 0.99               | NULL  |
| 2024-05        | NULL     | 49.985             | NULL               | NULL               | 4.99  |
| 2024-06        | NULL     | NULL               | NULL               | 9.99               | NULL  |
| 2024-07        | NULL     | 4.99               | 11.484999999999998 | NULL               | NULL  |
| 2024-08        | NULL     | 20.32              | 29.99              | 19.99              | NULL  |
| 2024-09        | NULL     | 1.99               | NULL               | 0.99               | NULL  |
| 2024-10        | NULL     | NULL               | 51.980000000000004 | 49.99              | 19.99 |
| 2024-11        | NULL     | 29.99              | 29.990000000000002 | 4.656666666666667  | 29.99 |
| 2024-12        | NULL     | 32.485             | NULL               | 14.985             | 29.99 |
| 2025-01        | 29.99    | 0.99               | NULL               | 5.99               | NULL  |
| 2025-02        | NULL     | NULL               | 0.99               | 5.99               | NULL  |
| 2025-03        | 19.99    | NULL               | NULL               | NULL               | NULL  |
| 2025-04        | NULL     | 19.99              | 1.99               | 29.99              | NULL  |
| 2025-05        | 19.99    | NULL               | NULL               | 49.99              | NULL  |
| 2025-06        | NULL     | 10.989999999999998 | NULL               | 19.99              | NULL  |
| 2025-07        | NULL     | NULL               | 9.99               | 27.490000000000002 | NULL  |
| 2025-08        | NULL     | 0.99               | NULL               | NULL               | 0.99  |
| 2025-09        | 64.985   | 0.99               | 4.99               | 4.99               | NULL  |
| 2025-10        | NULL     | 5.98               | NULL               | NULL               | NULL  |
| 2025-11        | NULL     | 4.99               | 1.99               | 12.19              | NULL  |
| 2025-12        | NULL     | NULL               | NULL               | 20.979999999999997 | NULL  |

---

## Q10

**Question:** What is the active user base distribution across platforms (PSN Free, PSN Paid, Xbox, Steam, Other (Epic, etc.)) for each major gaming event from Anniversary 2024 through Winter Tales 2025? Output one row per event, with separate columns for PSN Free, PSN Paid, Xbox, Steam, and Other (Epic, etc.), aggregated over each event period.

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
  FROM `lufeng-demo.tencent_game.dl2_ps_plus_players`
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
  JOIN `lufeng-demo.tencent_game.dwd_dl2_player_active_d` a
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

**Result:**

| event_name                    | other | psn_free | psn_paid | steam | xbox |
| ----------------------------- | ----- | -------- | -------- | ----- | ---- |
| Anniversary 2024              | 2     | 0        | 4        | 3     | 3    |
| Summer Tower Raid Update 2024 | 4     | 0        | 10       | 7     | 6    |
| Halloween 2024                | 8     | 6        | 8        | 12    | 9    |
| Winter Tales 2024             | 8     | 10       | 8        | 14    | 10   |
| Anniversary 2025 - Phase I    | 8     | 10       | 8        | 13    | 10   |
| Anniversary 2025 - Phase II   | 8     | 10       | 8        | 14    | 10   |
| Spring 2025                   | 8     | 10       | 8        | 14    | 10   |
| UGC Fest 2025                 | 8     | 10       | 8        | 13    | 10   |
| Halloween 2025                | 8     | 10       | 8        | 14    | 10   |
| Winter Tales 2025             | 8     | 10       | 8        | 14    | 10   |

---

## Q11

**Question:** What is the pay rate distribution across platforms (PSN Free, PSN Paid, Xbox, Steam, Other (Epic, etc.)) for each seasonal event from Anniversary 2024 through Winter Tales 2025? Output one row per event, with separate columns for PSN Free, PSN Paid, Xbox, Steam, and Other (Epic, etc.), aggregated over each event period.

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
  FROM `lufeng-demo.tencent_game.dl2_ps_plus_players`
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
  JOIN `lufeng-demo.tencent_game.dwd_dl2_player_active_d` a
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
  JOIN `lufeng-demo.tencent_game.ods_dl2_igc_d` ig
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

**Result:**

| event_name                    | other_pay_rate | psn_free_pay_rate | psn_paid_pay_rate | steam_pay_rate      | xbox_pay_rate       |
| ----------------------------- | -------------- | ----------------- | ----------------- | ------------------- | ------------------- |
| Anniversary 2024              | 0.0            | NULL              | 0.25              | 0.0                 | 0.3333333333333333  |
| Summer Tower Raid Update 2024 | 0.0            | NULL              | 0.0               | 0.0                 | 0.16666666666666666 |
| Halloween 2024                | 0.125          | 0.0               | 0.125             | 0.16666666666666666 | 0.1111111111111111  |
| Winter Tales 2024             | 0.0            | 0.0               | 0.125             | 0.14285714285714285 | 0.0                 |
| Anniversary 2025 - Phase I    | 0.0            | 0.0               | 0.0               | 0.07692307692307693 | 0.1                 |
| Anniversary 2025 - Phase II   | 0.0            | 0.2               | 0.0               | 0.07142857142857142 | 0.0                 |
| Spring 2025                   | 0.0            | 0.0               | 0.0               | 0.07142857142857142 | 0.0                 |
| UGC Fest 2025                 | 0.0            | 0.0               | 0.125             | 0.07692307692307693 | 0.1                 |
| Halloween 2025                | 0.0            | 0.0               | 0.125             | 0.2857142857142857  | 0.0                 |
| Winter Tales 2025             | 0.0            | 0.0               | 0.0               | 0.0                 | 0.0                 |

---

## Q12

**Question:** How does ARPPU compare across different platforms (PSN Free, PSN Paid, Xbox, Steam, Other (Epic, etc.)) during each seasonal event from Anniversary 2024 through Winter Tales 2025? Output one row per event, with separate columns for PSN Free, PSN Paid, Xbox, Steam, and Other (Epic, etc.), aggregated over each event period.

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
  FROM `lufeng-demo.tencent_game.dl2_ps_plus_players`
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
  JOIN `lufeng-demo.tencent_game.dwd_dl2_player_active_d` a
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
  JOIN `lufeng-demo.tencent_game.ods_dl2_igc_d` ig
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

**Result:**

| event_name                    | other_arppu | psn_free_arppu | psn_paid_arppu | steam_arppu | xbox_arppu |
| ----------------------------- | ----------- | -------------- | -------------- | ----------- | ---------- |
| Anniversary 2024              | NULL        | NULL           | 29.99          | NULL        | 19.99      |
| Summer Tower Raid Update 2024 | NULL        | NULL           | NULL           | NULL        | 1.99       |
| Halloween 2024                | 29.99       | NULL           | 29.99          | 5.99        | 9.99       |
| Winter Tales 2024             | NULL        | NULL           | 34.98          | 14.985      | NULL       |
| Anniversary 2025 - Phase I    | NULL        | NULL           | NULL           | 9.99        | 0.99       |
| Anniversary 2025 - Phase II   | NULL        | 19.99          | NULL           | 1.99        | NULL       |
| Spring 2025                   | NULL        | NULL           | NULL           | 29.99       | NULL       |
| UGC Fest 2025                 | NULL        | NULL           | 1.99           | 4.99        | 9.99       |
| Halloween 2025                | NULL        | NULL           | 4.99           | 12.74       | NULL       |
| Winter Tales 2025             | NULL        | NULL           | NULL           | NULL        | NULL       |

---

## Q13

**Question:** What is the distribution of active users by cumulative progression stages (Prolog quest 1-3, Oldtown quest 4-10, Citycenter quest 11+, Finished No NG+, NG+ <=3, NG+ >3) across different platforms (PSN Free, PSN Paid, Xbox, Steam, Other) during the PS+ promotion period from November 19, 2024 to July 15, 2025? Cumulative progression for active users is calculated only within the campaign window and includes New Game Plus activity. Output one row per progression stage per platform.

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
  FROM `lufeng-demo.tencent_game.dwd_dl2_player_active_d`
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
  FROM `lufeng-demo.tencent_game.dl2_ps_plus_players`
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
  LEFT JOIN `lufeng-demo.tencent_game.quests` t
    ON t.user = u.openid
   AND t.category = 'Main'
   AND DATE(t.timestamp) BETWEEN p.start_date AND p.end_date
  LEFT JOIN `lufeng-demo.tencent_game.dim_quest_objective_info` d
    ON t.quest_id = d.quest_id
  GROUP BY u.openid
),
ngp_info AS (
  SELECT
    u.openid,
    COUNTIF(s.new_game_plus = TRUE) AS ngp_cnt
  FROM campaign_active_user_list u
  CROSS JOIN params p
  LEFT JOIN `lufeng-demo.tencent_game.session_created` s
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

**Result:**

| player_tag | progression_segment      | user_count |
| ---------- | ------------------------ | ---------- |
| PSN Free   | 0 null                   | 5          |
| PSN Free   | 1 Prolog (quest 1-3)     | 2          |
| PSN Free   | 2 Oldtown (quest 4-10)   | 2          |
| PSN Free   | 5 NG+ <=3                | 1          |
| PSN Paid   | 0 null                   | 6          |
| PSN Paid   | 1 Prolog (quest 1-3)     | 1          |
| PSN Paid   | 5 NG+ <=3                | 1          |
| Xbox       | 0 null                   | 5          |
| Xbox       | 1 Prolog (quest 1-3)     | 2          |
| Xbox       | 2 Oldtown (quest 4-10)   | 1          |
| Xbox       | 3 Citycenter (quest 11+) | 1          |
| Xbox       | 5 NG+ <=3                | 1          |
| Steam      | 0 null                   | 8          |
| Steam      | 1 Prolog (quest 1-3)     | 2          |
| Steam      | 2 Oldtown (quest 4-10)   | 1          |
| Steam      | 5 NG+ <=3                | 2          |
| Steam      | 6 NG+ >3                 | 1          |
| Other      | 0 null                   | 5          |
| Other      | 1 Prolog (quest 1-3)     | 1          |
| Other      | 2 Oldtown (quest 4-10)   | 1          |
| Other      | 5 NG+ <=3                | 1          |

---

## Q14

**Question:** What is the pay rate of active users by cumulative progression stages (Prolog quest 1-3, Oldtown quest 4-10, Citycenter quest 11+, Finished No NG+, NG+ <=3, NG+ >3), plus a '0 null' bucket for users who have no progression data within the campaign window, across different platforms (PSN Free, PSN Paid, Xbox, Steam, Other) during the PS+ promotion period from November 19, 2024 to July 15, 2025? Cumulative progression for active users is calculated only within the campaign window and includes New Game Plus activity. The '0 null' bucket refers to users with no progression data within the campaign window. Output one row per progression stage per platform, including the '0 null' bucket.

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
  FROM `lufeng-demo.tencent_game.dwd_dl2_player_active_d`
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
  FROM `lufeng-demo.tencent_game.dl2_ps_plus_players`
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
  LEFT JOIN `lufeng-demo.tencent_game.quests` t
    ON t.user = u.openid
   AND t.category = 'Main'
   AND DATE(t.timestamp) BETWEEN p.start_date AND p.end_date
  LEFT JOIN `lufeng-demo.tencent_game.dim_quest_objective_info` d
    ON t.quest_id = d.quest_id
  GROUP BY u.openid
),
ngp_info AS (
  SELECT
    u.openid,
    COUNTIF(s.new_game_plus = TRUE) AS ngp_cnt
  FROM campaign_active_user_list u
  CROSS JOIN params p
  LEFT JOIN `lufeng-demo.tencent_game.session_created` s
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
  FROM `lufeng-demo.tencent_game.ods_dl2_igc_d`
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

**Result:**

| pay_rate           | player_tag | progression_segment      |
| ------------------ | ---------- | ------------------------ |
| 0.2                | PSN Free   | 0 null                   |
| 0.0                | PSN Free   | 1 Prolog (quest 1-3)     |
| 0.5                | PSN Free   | 2 Oldtown (quest 4-10)   |
| 1.0                | PSN Free   | 5 NG+ <=3                |
| 0.3333333333333333 | PSN Paid   | 0 null                   |
| 0.0                | PSN Paid   | 1 Prolog (quest 1-3)     |
| 1.0                | PSN Paid   | 5 NG+ <=3                |
| 0.2                | Xbox       | 0 null                   |
| 0.0                | Xbox       | 1 Prolog (quest 1-3)     |
| 0.0                | Xbox       | 2 Oldtown (quest 4-10)   |
| 1.0                | Xbox       | 3 Citycenter (quest 11+) |
| 1.0                | Xbox       | 5 NG+ <=3                |
| 0.25               | Steam      | 0 null                   |
| 0.0                | Steam      | 1 Prolog (quest 1-3)     |
| 0.0                | Steam      | 2 Oldtown (quest 4-10)   |
| 1.0                | Steam      | 5 NG+ <=3                |
| 1.0                | Steam      | 6 NG+ >3                 |
| 0.2                | Other      | 0 null                   |
| 0.0                | Other      | 1 Prolog (quest 1-3)     |
| 0.0                | Other      | 2 Oldtown (quest 4-10)   |
| 1.0                | Other      | 5 NG+ <=3                |

---

## Q15

**Question:** What is the ARPPU of active paying users by cumulative progression stages (Prolog quest 1-3, Oldtown quest 4-10, Citycenter quest 11+, Finished No NG+, NG+ <=3, NG+ >3), plus a '0 null' bucket for users who have no progression data within the campaign window, across different platforms (PSN Free, PSN Paid, Xbox, Steam, Other) during the PS+ promotion period from November 19, 2024 to July 15, 2025? Cumulative progression for active users is calculated only within the campaign window and includes New Game Plus activity. The '0 null' bucket refers to users with no progression data within the campaign window. Output one row per progression stage per platform, including the '0 null' bucket.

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
  FROM `lufeng-demo.tencent_game.dwd_dl2_player_active_d`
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
  FROM `lufeng-demo.tencent_game.dl2_ps_plus_players`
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
  LEFT JOIN `lufeng-demo.tencent_game.quests` t
    ON t.user = u.openid
   AND t.category = 'Main'
   AND DATE(t.timestamp) BETWEEN p.start_date AND p.end_date
  LEFT JOIN `lufeng-demo.tencent_game.dim_quest_objective_info` d
    ON t.quest_id = d.quest_id
  GROUP BY u.openid
),
ngp_info AS (
  SELECT
    u.openid,
    COUNTIF(s.new_game_plus = TRUE) AS ngp_cnt
  FROM campaign_active_user_list u
  CROSS JOIN params p
  LEFT JOIN `lufeng-demo.tencent_game.session_created` s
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
  FROM `lufeng-demo.tencent_game.ods_dl2_igc_d`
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

**Result:**

| arppu              | player_tag | progression_segment      |
| ------------------ | ---------- | ------------------------ |
| 29.99              | PSN Free   | 0 null                   |
| NULL               | PSN Free   | 1 Prolog (quest 1-3)     |
| 39.98              | PSN Free   | 2 Oldtown (quest 4-10)   |
| 19.99              | PSN Free   | 5 NG+ <=3                |
| 25.485             | PSN Paid   | 0 null                   |
| NULL               | PSN Paid   | 1 Prolog (quest 1-3)     |
| 56.959999999999994 | PSN Paid   | 5 NG+ <=3                |
| 0.99               | Xbox       | 0 null                   |
| NULL               | Xbox       | 1 Prolog (quest 1-3)     |
| NULL               | Xbox       | 2 Oldtown (quest 4-10)   |
| 9.99               | Xbox       | 3 Citycenter (quest 11+) |
| 61.97              | Xbox       | 5 NG+ <=3                |
| 51.96000000000001  | Steam      | 0 null                   |
| NULL               | Steam      | 1 Prolog (quest 1-3)     |
| NULL               | Steam      | 2 Oldtown (quest 4-10)   |
| 10.989999999999998 | Steam      | 5 NG+ <=3                |
| 34.98              | Steam      | 6 NG+ >3                 |
| 29.99              | Other      | 0 null                   |
| NULL               | Other      | 1 Prolog (quest 1-3)     |
| NULL               | Other      | 2 Oldtown (quest 4-10)   |
| 29.99              | Other      | 5 NG+ <=3                |

---

## Q16

**Question:** What is the distribution of active user base by cumulative playtime across different platforms (PSN Free, PSN Paid, Xbox, Steam, Other) during the PS+ promotion period from November 19, 2024 to July 15, 2025? Platform attribution is based on the observed activity-day OS during the period, so users active on multiple platforms or across a PSN Paid-to-Free transition can appear in multiple platform buckets. Output one row per playtime bucket, with separate columns for PSN Free, PSN Paid, Xbox, Steam, and Other.

```sql
WITH params AS (
  SELECT DATE '2024-11-19' AS start_date,
    DATE '2025-07-15' AS end_date
),

psn_free_users AS (
  SELECT
    userId AS openid,
    GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate))) AS psn_free_start_date
  FROM `lufeng-demo.tencent_game.dl2_ps_plus_players`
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
  FROM `lufeng-demo.tencent_game.dwd_dl2_player_active_d` a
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
  online_time_bucket AS playtime_bucket,
  COUNT(DISTINCT IF(platform = 'PSN Free', openid, NULL)) AS PSN_Free,
  COUNT(DISTINCT IF(platform = 'PSN Paid', openid, NULL)) AS PSN_Paid,
  COUNT(DISTINCT IF(platform = 'Xbox', openid, NULL)) AS Xbox,
  COUNT(DISTINCT IF(platform = 'Steam', openid, NULL)) AS Steam,
  COUNT(DISTINCT IF(platform = 'Other', openid, NULL)) AS Other
FROM bucketed
GROUP BY 1
ORDER BY 1;
```

**Result:**

| playtime_bucket      | PSN_Free | PSN_Paid | Xbox | Steam | Other |
| -------------------- | -------- | -------- | ---- | ----- | ----- |
| 01. Less than 2hrs   | 0        | 1        | 0    | 0     | 0     |
| 02. Less than 20hrs  | 0        | 3        | 0    | 0     | 0     |
| 03. Less than 50hrs  | 2        | 2        | 2    | 3     | 2     |
| 05. More than 100hrs | 8        | 6        | 8    | 11    | 6     |

---

## Q17

**Question:** What is the pay rate by cumulative playtime across different platforms (PSN Free, PSN Paid, Xbox, Steam, Other) for the period from November 19, 2024 to July 15, 2025? Platform attribution follows the activity-day OS during the period, while payer status is attached back from period-level payment records. Output one row per playtime bucket, with separate columns for PSN Free, PSN Paid, Xbox, Steam, and Other.

```sql
WITH params AS (
  SELECT DATE '2024-11-19' AS start_date,
    DATE '2025-07-15' AS end_date
),

psn_free_users AS (
  SELECT
    userId AS openid,
    GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate))) AS psn_free_start_date
  FROM `lufeng-demo.tencent_game.dl2_ps_plus_players`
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
  FROM `lufeng-demo.tencent_game.dwd_dl2_player_active_d` a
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
  FROM `lufeng-demo.tencent_game.ods_dl2_igc_d`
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
  online_time_bucket AS playtime_bucket,

  SAFE_DIVIDE(
    COUNT(DISTINCT IF(platform = 'PSN Free' AND is_payer = 1, openid, NULL)),
    COUNT(DISTINCT IF(platform = 'PSN Free', openid, NULL))
  ) AS PSN_Free,

  SAFE_DIVIDE(
    COUNT(DISTINCT IF(platform = 'PSN Paid' AND is_payer = 1, openid, NULL)),
    COUNT(DISTINCT IF(platform = 'PSN Paid', openid, NULL))
  ) AS PSN_Paid,

  SAFE_DIVIDE(
    COUNT(DISTINCT IF(platform = 'Xbox' AND is_payer = 1, openid, NULL)),
    COUNT(DISTINCT IF(platform = 'Xbox', openid, NULL))
  ) AS Xbox,

  SAFE_DIVIDE(
    COUNT(DISTINCT IF(platform = 'Steam' AND is_payer = 1, openid, NULL)),
    COUNT(DISTINCT IF(platform = 'Steam', openid, NULL))
  ) AS Steam,

  SAFE_DIVIDE(
    COUNT(DISTINCT IF(platform = 'Other' AND is_payer = 1, openid, NULL)),
    COUNT(DISTINCT IF(platform = 'Other', openid, NULL))
  ) AS Other

FROM labeled
GROUP BY 1
ORDER BY 1;
```

**Result:**

| playtime_bucket      | PSN_Free          | PSN_Paid           | Xbox  | Steam               | Other              |
| -------------------- | ----------------- | ------------------ | ----- | ------------------- | ------------------ |
| 01. Less than 2hrs   | NULL              | 0.0                | NULL  | NULL                | NULL               |
| 02. Less than 20hrs  | NULL              | 0.3333333333333333 | NULL  | NULL                | NULL               |
| 03. Less than 50hrs  | 0.0               | 0.0                | 0.0   | 0.0                 | 0.0                |
| 05. More than 100hrs | 0.375             | 0.5                | 0.375 | 0.45454545454545453 | 0.3333333333333333 |

---

## Q18

**Question:** What is the Average Revenue Per Paying User (ARPPU) by cumulative playtime segments (<= 2h, 2 < x <= 20h, 20 < x <= 50h, 50 < x <= 100h, > 100h) across different platforms (PSN Free, PSN Paid, Xbox, Steam, Other) during the PS+ campaign period from November 19, 2024 to July 15, 2025? Revenue is attached back from period-level payment facts to activity-derived platform-playtime buckets because the payment fact table itself does not carry platform. Output one row per playtime bucket, with separate columns for PSN Free, PSN Paid, Xbox, Steam, and Other.

```sql
WITH params AS (
  SELECT DATE '2024-11-19' AS start_date,
    DATE '2025-07-15' AS end_date
),

psn_free_users AS (
  SELECT
    userId AS openid,
    GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate))) AS psn_free_start_date
  FROM `lufeng-demo.tencent_game.dl2_ps_plus_players`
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
  FROM `lufeng-demo.tencent_game.dwd_dl2_player_active_d` a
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
  FROM `lufeng-demo.tencent_game.ods_dl2_igc_d`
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
  online_time_bucket AS playtime_bucket,

  SAFE_DIVIDE(
    SUM(IF(platform = 'PSN Free', total_topup_usd, 0)),
    NULLIF(COUNT(DISTINCT IF(platform = 'PSN Free' AND total_topup_usd > 0, openid, NULL)), 0)
  ) AS PSN_Free,

  SAFE_DIVIDE(
    SUM(IF(platform = 'PSN Paid', total_topup_usd, 0)),
    NULLIF(COUNT(DISTINCT IF(platform = 'PSN Paid' AND total_topup_usd > 0, openid, NULL)), 0)
  ) AS PSN_Paid,

  SAFE_DIVIDE(
    SUM(IF(platform = 'Xbox', total_topup_usd, 0)),
    NULLIF(COUNT(DISTINCT IF(platform = 'Xbox' AND total_topup_usd > 0, openid, NULL)), 0)
  ) AS Xbox,

  SAFE_DIVIDE(
    SUM(IF(platform = 'Steam', total_topup_usd, 0)),
    NULLIF(COUNT(DISTINCT IF(platform = 'Steam' AND total_topup_usd > 0, openid, NULL)), 0)
  ) AS Steam,

  SAFE_DIVIDE(
    SUM(IF(platform = 'Other', total_topup_usd, 0)),
    NULLIF(COUNT(DISTINCT IF(platform = 'Other' AND total_topup_usd > 0, openid, NULL)), 0)
  ) AS Other

FROM labeled
GROUP BY 1
ORDER BY 1;
```

**Result:**

| playtime_bucket      | PSN_Free           | PSN_Paid          | Xbox               | Steam              | Other |
| -------------------- | ------------------ | ----------------- | ------------------ | ------------------ | ----- |
| 01. Less than 2hrs   | NULL               | NULL              | NULL               | NULL               | NULL  |
| 02. Less than 20hrs  | NULL               | 19.99             | NULL               | NULL               | NULL  |
| 03. Less than 50hrs  | NULL               | NULL              | NULL               | NULL               | NULL  |
| 05. More than 100hrs | 29.986666666666665 | 35.97666666666667 | 24.316666666666666 | 32.175999999999995 | 29.99 |

---

## Q19

**Question:** What is the distribution of cumulative top-up value across different spending ranges (0.00-4.99 USD, 5-19.99 USD, 20-49.99 USD, 50+ USD) for new users acquired during the PS+ campaign period (2024/11/19 - 2025/07/15) by platform (PSN Free, PSN Paid, Xbox, Steam, Other)? Platform attribution follows the registration-day view for each campaign-acquired user. Output one row per platform per spending range.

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
  FROM `lufeng-demo.tencent_game.dwm_dl2_full_register_and_active_d_nologinchannel`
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
  FROM `lufeng-demo.tencent_game.dl2_ps_plus_players`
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
  FROM `lufeng-demo.tencent_game.ods_dl2_igc_d`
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

**Result:**

| platform | topup_usd_bucket | user_count |
| -------- | ---------------- | ---------- |
| PSN Free | 1. Less than $5  | 4          |
| PSN Free | 3. Less than $50 | 1          |
| PSN Paid | 1. Less than $5  | 1          |
| Steam    | 1. Less than $5  | 3          |
| Xbox     | 1. Less than $5  | 1          |

---

## Q20

**Question:** What is the daily new user registration count by platform (PSN Free, PSN Paid, Xbox, Steam, Other, Overall) from September 2024 to December 2024? Output one row per date per platform.

```sql
WITH params AS (
  SELECT
    DATE '2024-09-01' AS start_date,
    DATE '2024-12-31' AS end_date
),
date_spine AS (
  SELECT d AS registration_date
  FROM params, UNNEST(GENERATE_DATE_ARRAY(params.start_date, params.end_date)) AS d
),
platforms AS (
  SELECT platform FROM UNNEST(['PSN Free','PSN Paid','Xbox','Steam','Other','Overall']) AS platform
),
dwm_user_snapshot AS (
  SELECT
    PARSE_DATE('%Y%m%d', CAST(register_date AS STRING)) AS register_date,
    os,
    openid AS userid
  FROM `lufeng-demo.tencent_game.dwm_dl2_full_register_and_active_d_nologinchannel`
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
  FROM `lufeng-demo.tencent_game.dl2_ps_plus_players`
  GROUP BY 1
),
labeled_new_users AS (
  SELECT
    a.register_date AS registration_date,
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
),
agg AS (
  SELECT
    registration_date,
    platform,
    COUNT(DISTINCT userid) AS new_user_count
  FROM labeled_new_users
  WHERE platform IS NOT NULL
  GROUP BY 1, 2
  UNION ALL
  SELECT
    register_date AS registration_date,
    'Overall' AS platform,
    COUNT(DISTINCT userid) AS new_user_count
  FROM dwm_user_snapshot
  GROUP BY 1, 2
)
SELECT
  ds.registration_date,
  p.platform,
  COALESCE(a.new_user_count, 0) AS new_user_count
FROM date_spine ds
CROSS JOIN platforms p
LEFT JOIN agg a
  ON ds.registration_date = a.registration_date
  AND p.platform = a.platform
ORDER BY ds.registration_date,
  CASE p.platform
    WHEN 'PSN Free' THEN 1
    WHEN 'PSN Paid' THEN 2
    WHEN 'Xbox' THEN 3
    WHEN 'Steam' THEN 4
    WHEN 'Other' THEN 5
    WHEN 'Overall' THEN 6
  END
```

**Result:**

| registration_date | platform | new_user_count |
| --- | --- | --- |
| 2024-09-01 | PSN Free | 0 |
| 2024-09-01 | PSN Paid | 1 |
| 2024-09-01 | Xbox | 0 |
| 2024-09-01 | Steam | 0 |
| 2024-09-01 | Other | 1 |
| 2024-09-01 | Overall | 2 |
| 2024-09-02 | PSN Free | 0 |
| 2024-09-02 | PSN Paid | 0 |
| 2024-09-02 | Xbox | 0 |
| 2024-09-02 | Steam | 0 |
| 2024-09-02 | Other | 0 |
| 2024-09-02 | Overall | 0 |
| 2024-09-03 | PSN Free | 0 |
| 2024-09-03 | PSN Paid | 0 |
| 2024-09-03 | Xbox | 0 |
| 2024-09-03 | Steam | 0 |
| 2024-09-03 | Other | 0 |
| 2024-09-03 | Overall | 0 |
| 2024-09-04 | PSN Free | 0 |
| 2024-09-04 | PSN Paid | 0 |
| 2024-09-04 | Xbox | 0 |
| 2024-09-04 | Steam | 0 |
| 2024-09-04 | Other | 0 |
| 2024-09-04 | Overall | 0 |
| 2024-09-05 | PSN Free | 0 |
| 2024-09-05 | PSN Paid | 0 |
| 2024-09-05 | Xbox | 0 |
| 2024-09-05 | Steam | 1 |
| 2024-09-05 | Other | 0 |
| 2024-09-05 | Overall | 1 |
| 2024-09-06 | PSN Free | 0 |
| 2024-09-06 | PSN Paid | 0 |
| 2024-09-06 | Xbox | 0 |
| 2024-09-06 | Steam | 0 |
| 2024-09-06 | Other | 0 |
| 2024-09-06 | Overall | 0 |
| 2024-09-07 | PSN Free | 0 |
| 2024-09-07 | PSN Paid | 0 |
| 2024-09-07 | Xbox | 0 |
| 2024-09-07 | Steam | 0 |
| 2024-09-07 | Other | 0 |
| 2024-09-07 | Overall | 0 |
| 2024-09-08 | PSN Free | 0 |
| 2024-09-08 | PSN Paid | 0 |
| 2024-09-08 | Xbox | 0 |
| 2024-09-08 | Steam | 0 |
| 2024-09-08 | Other | 0 |
| 2024-09-08 | Overall | 0 |
| 2024-09-09 | PSN Free | 0 |
| 2024-09-09 | PSN Paid | 0 |
| 2024-09-09 | Xbox | 0 |
| 2024-09-09 | Steam | 0 |
| 2024-09-09 | Other | 0 |
| 2024-09-09 | Overall | 0 |
| 2024-09-10 | PSN Free | 0 |
| 2024-09-10 | PSN Paid | 0 |
| 2024-09-10 | Xbox | 0 |
| 2024-09-10 | Steam | 0 |
| 2024-09-10 | Other | 0 |
| 2024-09-10 | Overall | 0 |
| 2024-09-11 | PSN Free | 0 |
| 2024-09-11 | PSN Paid | 0 |
| 2024-09-11 | Xbox | 0 |
| 2024-09-11 | Steam | 0 |
| 2024-09-11 | Other | 0 |
| 2024-09-11 | Overall | 0 |
| 2024-09-12 | PSN Free | 0 |
| 2024-09-12 | PSN Paid | 0 |
| 2024-09-12 | Xbox | 0 |
| 2024-09-12 | Steam | 0 |
| 2024-09-12 | Other | 0 |
| 2024-09-12 | Overall | 0 |
| 2024-09-13 | PSN Free | 0 |
| 2024-09-13 | PSN Paid | 0 |
| 2024-09-13 | Xbox | 0 |
| 2024-09-13 | Steam | 0 |
| 2024-09-13 | Other | 0 |
| 2024-09-13 | Overall | 0 |
| 2024-09-14 | PSN Free | 0 |
| 2024-09-14 | PSN Paid | 0 |
| 2024-09-14 | Xbox | 0 |
| 2024-09-14 | Steam | 0 |
| 2024-09-14 | Other | 0 |
| 2024-09-14 | Overall | 0 |
| 2024-09-15 | PSN Free | 0 |
| 2024-09-15 | PSN Paid | 0 |
| 2024-09-15 | Xbox | 1 |
| 2024-09-15 | Steam | 0 |
| 2024-09-15 | Other | 0 |
| 2024-09-15 | Overall | 1 |
| 2024-09-16 | PSN Free | 0 |
| 2024-09-16 | PSN Paid | 0 |
| 2024-09-16 | Xbox | 0 |
| 2024-09-16 | Steam | 0 |
| 2024-09-16 | Other | 0 |
| 2024-09-16 | Overall | 0 |
| 2024-09-17 | PSN Free | 0 |
| 2024-09-17 | PSN Paid | 0 |
| 2024-09-17 | Xbox | 0 |
| 2024-09-17 | Steam | 0 |
| 2024-09-17 | Other | 0 |
| 2024-09-17 | Overall | 0 |
| 2024-09-18 | PSN Free | 0 |
| 2024-09-18 | PSN Paid | 0 |
| 2024-09-18 | Xbox | 0 |
| 2024-09-18 | Steam | 0 |
| 2024-09-18 | Other | 0 |
| 2024-09-18 | Overall | 0 |
| 2024-09-19 | PSN Free | 0 |
| 2024-09-19 | PSN Paid | 0 |
| 2024-09-19 | Xbox | 0 |
| 2024-09-19 | Steam | 0 |
| 2024-09-19 | Other | 0 |
| 2024-09-19 | Overall | 0 |
| 2024-09-20 | PSN Free | 0 |
| 2024-09-20 | PSN Paid | 0 |
| 2024-09-20 | Xbox | 0 |
| 2024-09-20 | Steam | 0 |
| 2024-09-20 | Other | 0 |
| 2024-09-20 | Overall | 0 |
| 2024-09-21 | PSN Free | 0 |
| 2024-09-21 | PSN Paid | 0 |
| 2024-09-21 | Xbox | 0 |
| 2024-09-21 | Steam | 0 |
| 2024-09-21 | Other | 0 |
| 2024-09-21 | Overall | 0 |
| 2024-09-22 | PSN Free | 0 |
| 2024-09-22 | PSN Paid | 0 |
| 2024-09-22 | Xbox | 0 |
| 2024-09-22 | Steam | 0 |
| 2024-09-22 | Other | 0 |
| 2024-09-22 | Overall | 0 |
| 2024-09-23 | PSN Free | 0 |
| 2024-09-23 | PSN Paid | 0 |
| 2024-09-23 | Xbox | 0 |
| 2024-09-23 | Steam | 0 |
| 2024-09-23 | Other | 0 |
| 2024-09-23 | Overall | 0 |
| 2024-09-24 | PSN Free | 0 |
| 2024-09-24 | PSN Paid | 0 |
| 2024-09-24 | Xbox | 0 |
| 2024-09-24 | Steam | 0 |
| 2024-09-24 | Other | 0 |
| 2024-09-24 | Overall | 0 |
| 2024-09-25 | PSN Free | 0 |
| 2024-09-25 | PSN Paid | 0 |
| 2024-09-25 | Xbox | 0 |
| 2024-09-25 | Steam | 0 |
| 2024-09-25 | Other | 0 |
| 2024-09-25 | Overall | 0 |
| 2024-09-26 | PSN Free | 0 |
| 2024-09-26 | PSN Paid | 0 |
| 2024-09-26 | Xbox | 0 |
| 2024-09-26 | Steam | 0 |
| 2024-09-26 | Other | 0 |
| 2024-09-26 | Overall | 0 |
| 2024-09-27 | PSN Free | 0 |
| 2024-09-27 | PSN Paid | 0 |
| 2024-09-27 | Xbox | 0 |
| 2024-09-27 | Steam | 0 |
| 2024-09-27 | Other | 0 |
| 2024-09-27 | Overall | 0 |
| 2024-09-28 | PSN Free | 0 |
| 2024-09-28 | PSN Paid | 0 |
| 2024-09-28 | Xbox | 0 |
| 2024-09-28 | Steam | 0 |
| 2024-09-28 | Other | 0 |
| 2024-09-28 | Overall | 0 |
| 2024-09-29 | PSN Free | 0 |
| 2024-09-29 | PSN Paid | 0 |
| 2024-09-29 | Xbox | 0 |
| 2024-09-29 | Steam | 0 |
| 2024-09-29 | Other | 0 |
| 2024-09-29 | Overall | 0 |
| 2024-09-30 | PSN Free | 0 |
| 2024-09-30 | PSN Paid | 0 |
| 2024-09-30 | Xbox | 0 |
| 2024-09-30 | Steam | 0 |
| 2024-09-30 | Other | 0 |
| 2024-09-30 | Overall | 0 |
| 2024-10-01 | PSN Free | 0 |
| 2024-10-01 | PSN Paid | 0 |
| 2024-10-01 | Xbox | 1 |
| 2024-10-01 | Steam | 0 |
| 2024-10-01 | Other | 0 |
| 2024-10-01 | Overall | 1 |
| 2024-10-02 | PSN Free | 0 |
| 2024-10-02 | PSN Paid | 0 |
| 2024-10-02 | Xbox | 0 |
| 2024-10-02 | Steam | 0 |
| 2024-10-02 | Other | 0 |
| 2024-10-02 | Overall | 0 |
| 2024-10-03 | PSN Free | 0 |
| 2024-10-03 | PSN Paid | 0 |
| 2024-10-03 | Xbox | 0 |
| 2024-10-03 | Steam | 0 |
| 2024-10-03 | Other | 0 |
| 2024-10-03 | Overall | 0 |
| 2024-10-04 | PSN Free | 0 |
| 2024-10-04 | PSN Paid | 0 |
| 2024-10-04 | Xbox | 0 |
| 2024-10-04 | Steam | 0 |
| 2024-10-04 | Other | 0 |
| 2024-10-04 | Overall | 0 |
| 2024-10-05 | PSN Free | 0 |
| 2024-10-05 | PSN Paid | 0 |
| 2024-10-05 | Xbox | 0 |
| 2024-10-05 | Steam | 0 |
| 2024-10-05 | Other | 1 |
| 2024-10-05 | Overall | 1 |
| 2024-10-06 | PSN Free | 0 |
| 2024-10-06 | PSN Paid | 0 |
| 2024-10-06 | Xbox | 0 |
| 2024-10-06 | Steam | 0 |
| 2024-10-06 | Other | 0 |
| 2024-10-06 | Overall | 0 |
| 2024-10-07 | PSN Free | 0 |
| 2024-10-07 | PSN Paid | 0 |
| 2024-10-07 | Xbox | 0 |
| 2024-10-07 | Steam | 0 |
| 2024-10-07 | Other | 0 |
| 2024-10-07 | Overall | 0 |
| 2024-10-08 | PSN Free | 0 |
| 2024-10-08 | PSN Paid | 0 |
| 2024-10-08 | Xbox | 0 |
| 2024-10-08 | Steam | 0 |
| 2024-10-08 | Other | 0 |
| 2024-10-08 | Overall | 0 |
| 2024-10-09 | PSN Free | 0 |
| 2024-10-09 | PSN Paid | 0 |
| 2024-10-09 | Xbox | 0 |
| 2024-10-09 | Steam | 0 |
| 2024-10-09 | Other | 0 |
| 2024-10-09 | Overall | 0 |
| 2024-10-10 | PSN Free | 0 |
| 2024-10-10 | PSN Paid | 0 |
| 2024-10-10 | Xbox | 0 |
| 2024-10-10 | Steam | 0 |
| 2024-10-10 | Other | 0 |
| 2024-10-10 | Overall | 0 |
| 2024-10-11 | PSN Free | 0 |
| 2024-10-11 | PSN Paid | 0 |
| 2024-10-11 | Xbox | 0 |
| 2024-10-11 | Steam | 0 |
| 2024-10-11 | Other | 0 |
| 2024-10-11 | Overall | 0 |
| 2024-10-12 | PSN Free | 0 |
| 2024-10-12 | PSN Paid | 0 |
| 2024-10-12 | Xbox | 0 |
| 2024-10-12 | Steam | 0 |
| 2024-10-12 | Other | 0 |
| 2024-10-12 | Overall | 0 |
| 2024-10-13 | PSN Free | 0 |
| 2024-10-13 | PSN Paid | 0 |
| 2024-10-13 | Xbox | 0 |
| 2024-10-13 | Steam | 0 |
| 2024-10-13 | Other | 0 |
| 2024-10-13 | Overall | 0 |
| 2024-10-14 | PSN Free | 0 |
| 2024-10-14 | PSN Paid | 0 |
| 2024-10-14 | Xbox | 0 |
| 2024-10-14 | Steam | 0 |
| 2024-10-14 | Other | 0 |
| 2024-10-14 | Overall | 0 |
| 2024-10-15 | PSN Free | 0 |
| 2024-10-15 | PSN Paid | 0 |
| 2024-10-15 | Xbox | 0 |
| 2024-10-15 | Steam | 1 |
| 2024-10-15 | Other | 0 |
| 2024-10-15 | Overall | 1 |
| 2024-10-16 | PSN Free | 0 |
| 2024-10-16 | PSN Paid | 0 |
| 2024-10-16 | Xbox | 0 |
| 2024-10-16 | Steam | 0 |
| 2024-10-16 | Other | 0 |
| 2024-10-16 | Overall | 0 |
| 2024-10-17 | PSN Free | 0 |
| 2024-10-17 | PSN Paid | 0 |
| 2024-10-17 | Xbox | 0 |
| 2024-10-17 | Steam | 0 |
| 2024-10-17 | Other | 0 |
| 2024-10-17 | Overall | 0 |
| 2024-10-18 | PSN Free | 0 |
| 2024-10-18 | PSN Paid | 0 |
| 2024-10-18 | Xbox | 0 |
| 2024-10-18 | Steam | 0 |
| 2024-10-18 | Other | 0 |
| 2024-10-18 | Overall | 0 |
| 2024-10-19 | PSN Free | 0 |
| 2024-10-19 | PSN Paid | 0 |
| 2024-10-19 | Xbox | 0 |
| 2024-10-19 | Steam | 0 |
| 2024-10-19 | Other | 0 |
| 2024-10-19 | Overall | 0 |
| 2024-10-20 | PSN Free | 0 |
| 2024-10-20 | PSN Paid | 0 |
| 2024-10-20 | Xbox | 0 |
| 2024-10-20 | Steam | 0 |
| 2024-10-20 | Other | 0 |
| 2024-10-20 | Overall | 0 |
| 2024-10-21 | PSN Free | 0 |
| 2024-10-21 | PSN Paid | 0 |
| 2024-10-21 | Xbox | 0 |
| 2024-10-21 | Steam | 0 |
| 2024-10-21 | Other | 0 |
| 2024-10-21 | Overall | 0 |
| 2024-10-22 | PSN Free | 0 |
| 2024-10-22 | PSN Paid | 0 |
| 2024-10-22 | Xbox | 0 |
| 2024-10-22 | Steam | 0 |
| 2024-10-22 | Other | 0 |
| 2024-10-22 | Overall | 0 |
| 2024-10-23 | PSN Free | 0 |
| 2024-10-23 | PSN Paid | 0 |
| 2024-10-23 | Xbox | 0 |
| 2024-10-23 | Steam | 0 |
| 2024-10-23 | Other | 0 |
| 2024-10-23 | Overall | 0 |
| 2024-10-24 | PSN Free | 0 |
| 2024-10-24 | PSN Paid | 0 |
| 2024-10-24 | Xbox | 0 |
| 2024-10-24 | Steam | 0 |
| 2024-10-24 | Other | 0 |
| 2024-10-24 | Overall | 0 |
| 2024-10-25 | PSN Free | 0 |
| 2024-10-25 | PSN Paid | 0 |
| 2024-10-25 | Xbox | 0 |
| 2024-10-25 | Steam | 0 |
| 2024-10-25 | Other | 0 |
| 2024-10-25 | Overall | 0 |
| 2024-10-26 | PSN Free | 0 |
| 2024-10-26 | PSN Paid | 0 |
| 2024-10-26 | Xbox | 0 |
| 2024-10-26 | Steam | 0 |
| 2024-10-26 | Other | 0 |
| 2024-10-26 | Overall | 0 |
| 2024-10-27 | PSN Free | 0 |
| 2024-10-27 | PSN Paid | 0 |
| 2024-10-27 | Xbox | 0 |
| 2024-10-27 | Steam | 0 |
| 2024-10-27 | Other | 0 |
| 2024-10-27 | Overall | 0 |
| 2024-10-28 | PSN Free | 0 |
| 2024-10-28 | PSN Paid | 0 |
| 2024-10-28 | Xbox | 0 |
| 2024-10-28 | Steam | 0 |
| 2024-10-28 | Other | 0 |
| 2024-10-28 | Overall | 0 |
| 2024-10-29 | PSN Free | 0 |
| 2024-10-29 | PSN Paid | 0 |
| 2024-10-29 | Xbox | 0 |
| 2024-10-29 | Steam | 0 |
| 2024-10-29 | Other | 0 |
| 2024-10-29 | Overall | 0 |
| 2024-10-30 | PSN Free | 0 |
| 2024-10-30 | PSN Paid | 0 |
| 2024-10-30 | Xbox | 0 |
| 2024-10-30 | Steam | 0 |
| 2024-10-30 | Other | 0 |
| 2024-10-30 | Overall | 0 |
| 2024-10-31 | PSN Free | 0 |
| 2024-10-31 | PSN Paid | 0 |
| 2024-10-31 | Xbox | 0 |
| 2024-10-31 | Steam | 0 |
| 2024-10-31 | Other | 0 |
| 2024-10-31 | Overall | 0 |
| 2024-11-01 | PSN Free | 0 |
| 2024-11-01 | PSN Paid | 0 |
| 2024-11-01 | Xbox | 1 |
| 2024-11-01 | Steam | 0 |
| 2024-11-01 | Other | 0 |
| 2024-11-01 | Overall | 1 |
| 2024-11-02 | PSN Free | 0 |
| 2024-11-02 | PSN Paid | 0 |
| 2024-11-02 | Xbox | 0 |
| 2024-11-02 | Steam | 0 |
| 2024-11-02 | Other | 0 |
| 2024-11-02 | Overall | 0 |
| 2024-11-03 | PSN Free | 0 |
| 2024-11-03 | PSN Paid | 0 |
| 2024-11-03 | Xbox | 0 |
| 2024-11-03 | Steam | 0 |
| 2024-11-03 | Other | 0 |
| 2024-11-03 | Overall | 0 |
| 2024-11-04 | PSN Free | 0 |
| 2024-11-04 | PSN Paid | 0 |
| 2024-11-04 | Xbox | 0 |
| 2024-11-04 | Steam | 0 |
| 2024-11-04 | Other | 0 |
| 2024-11-04 | Overall | 0 |
| 2024-11-05 | PSN Free | 0 |
| 2024-11-05 | PSN Paid | 0 |
| 2024-11-05 | Xbox | 0 |
| 2024-11-05 | Steam | 0 |
| 2024-11-05 | Other | 0 |
| 2024-11-05 | Overall | 0 |
| 2024-11-06 | PSN Free | 0 |
| 2024-11-06 | PSN Paid | 0 |
| 2024-11-06 | Xbox | 0 |
| 2024-11-06 | Steam | 0 |
| 2024-11-06 | Other | 0 |
| 2024-11-06 | Overall | 0 |
| 2024-11-07 | PSN Free | 0 |
| 2024-11-07 | PSN Paid | 0 |
| 2024-11-07 | Xbox | 0 |
| 2024-11-07 | Steam | 0 |
| 2024-11-07 | Other | 0 |
| 2024-11-07 | Overall | 0 |
| 2024-11-08 | PSN Free | 0 |
| 2024-11-08 | PSN Paid | 0 |
| 2024-11-08 | Xbox | 0 |
| 2024-11-08 | Steam | 0 |
| 2024-11-08 | Other | 0 |
| 2024-11-08 | Overall | 0 |
| 2024-11-09 | PSN Free | 0 |
| 2024-11-09 | PSN Paid | 0 |
| 2024-11-09 | Xbox | 0 |
| 2024-11-09 | Steam | 0 |
| 2024-11-09 | Other | 0 |
| 2024-11-09 | Overall | 0 |
| 2024-11-10 | PSN Free | 0 |
| 2024-11-10 | PSN Paid | 0 |
| 2024-11-10 | Xbox | 0 |
| 2024-11-10 | Steam | 0 |
| 2024-11-10 | Other | 1 |
| 2024-11-10 | Overall | 1 |
| 2024-11-11 | PSN Free | 0 |
| 2024-11-11 | PSN Paid | 0 |
| 2024-11-11 | Xbox | 0 |
| 2024-11-11 | Steam | 0 |
| 2024-11-11 | Other | 0 |
| 2024-11-11 | Overall | 0 |
| 2024-11-12 | PSN Free | 0 |
| 2024-11-12 | PSN Paid | 0 |
| 2024-11-12 | Xbox | 0 |
| 2024-11-12 | Steam | 0 |
| 2024-11-12 | Other | 0 |
| 2024-11-12 | Overall | 0 |
| 2024-11-13 | PSN Free | 0 |
| 2024-11-13 | PSN Paid | 0 |
| 2024-11-13 | Xbox | 0 |
| 2024-11-13 | Steam | 0 |
| 2024-11-13 | Other | 0 |
| 2024-11-13 | Overall | 0 |
| 2024-11-14 | PSN Free | 0 |
| 2024-11-14 | PSN Paid | 0 |
| 2024-11-14 | Xbox | 0 |
| 2024-11-14 | Steam | 0 |
| 2024-11-14 | Other | 0 |
| 2024-11-14 | Overall | 0 |
| 2024-11-15 | PSN Free | 0 |
| 2024-11-15 | PSN Paid | 0 |
| 2024-11-15 | Xbox | 0 |
| 2024-11-15 | Steam | 0 |
| 2024-11-15 | Other | 0 |
| 2024-11-15 | Overall | 0 |
| 2024-11-16 | PSN Free | 0 |
| 2024-11-16 | PSN Paid | 0 |
| 2024-11-16 | Xbox | 0 |
| 2024-11-16 | Steam | 0 |
| 2024-11-16 | Other | 0 |
| 2024-11-16 | Overall | 0 |
| 2024-11-17 | PSN Free | 0 |
| 2024-11-17 | PSN Paid | 0 |
| 2024-11-17 | Xbox | 0 |
| 2024-11-17 | Steam | 0 |
| 2024-11-17 | Other | 0 |
| 2024-11-17 | Overall | 0 |
| 2024-11-18 | PSN Free | 0 |
| 2024-11-18 | PSN Paid | 0 |
| 2024-11-18 | Xbox | 0 |
| 2024-11-18 | Steam | 0 |
| 2024-11-18 | Other | 0 |
| 2024-11-18 | Overall | 0 |
| 2024-11-19 | PSN Free | 0 |
| 2024-11-19 | PSN Paid | 0 |
| 2024-11-19 | Xbox | 0 |
| 2024-11-19 | Steam | 0 |
| 2024-11-19 | Other | 0 |
| 2024-11-19 | Overall | 0 |
| 2024-11-20 | PSN Free | 1 |
| 2024-11-20 | PSN Paid | 0 |
| 2024-11-20 | Xbox | 0 |
| 2024-11-20 | Steam | 1 |
| 2024-11-20 | Other | 0 |
| 2024-11-20 | Overall | 2 |
| 2024-11-21 | PSN Free | 0 |
| 2024-11-21 | PSN Paid | 0 |
| 2024-11-21 | Xbox | 0 |
| 2024-11-21 | Steam | 0 |
| 2024-11-21 | Other | 0 |
| 2024-11-21 | Overall | 0 |
| 2024-11-22 | PSN Free | 0 |
| 2024-11-22 | PSN Paid | 0 |
| 2024-11-22 | Xbox | 0 |
| 2024-11-22 | Steam | 0 |
| 2024-11-22 | Other | 0 |
| 2024-11-22 | Overall | 0 |
| 2024-11-23 | PSN Free | 0 |
| 2024-11-23 | PSN Paid | 0 |
| 2024-11-23 | Xbox | 0 |
| 2024-11-23 | Steam | 0 |
| 2024-11-23 | Other | 0 |
| 2024-11-23 | Overall | 0 |
| 2024-11-24 | PSN Free | 0 |
| 2024-11-24 | PSN Paid | 0 |
| 2024-11-24 | Xbox | 0 |
| 2024-11-24 | Steam | 0 |
| 2024-11-24 | Other | 0 |
| 2024-11-24 | Overall | 0 |
| 2024-11-25 | PSN Free | 1 |
| 2024-11-25 | PSN Paid | 0 |
| 2024-11-25 | Xbox | 0 |
| 2024-11-25 | Steam | 0 |
| 2024-11-25 | Other | 0 |
| 2024-11-25 | Overall | 1 |
| 2024-11-26 | PSN Free | 0 |
| 2024-11-26 | PSN Paid | 0 |
| 2024-11-26 | Xbox | 0 |
| 2024-11-26 | Steam | 0 |
| 2024-11-26 | Other | 0 |
| 2024-11-26 | Overall | 0 |
| 2024-11-27 | PSN Free | 0 |
| 2024-11-27 | PSN Paid | 0 |
| 2024-11-27 | Xbox | 0 |
| 2024-11-27 | Steam | 0 |
| 2024-11-27 | Other | 0 |
| 2024-11-27 | Overall | 0 |
| 2024-11-28 | PSN Free | 0 |
| 2024-11-28 | PSN Paid | 0 |
| 2024-11-28 | Xbox | 0 |
| 2024-11-28 | Steam | 0 |
| 2024-11-28 | Other | 0 |
| 2024-11-28 | Overall | 0 |
| 2024-11-29 | PSN Free | 0 |
| 2024-11-29 | PSN Paid | 0 |
| 2024-11-29 | Xbox | 0 |
| 2024-11-29 | Steam | 0 |
| 2024-11-29 | Other | 0 |
| 2024-11-29 | Overall | 0 |
| 2024-11-30 | PSN Free | 0 |
| 2024-11-30 | PSN Paid | 0 |
| 2024-11-30 | Xbox | 0 |
| 2024-11-30 | Steam | 0 |
| 2024-11-30 | Other | 0 |
| 2024-11-30 | Overall | 0 |
| 2024-12-01 | PSN Free | 1 |
| 2024-12-01 | PSN Paid | 0 |
| 2024-12-01 | Xbox | 0 |
| 2024-12-01 | Steam | 0 |
| 2024-12-01 | Other | 0 |
| 2024-12-01 | Overall | 1 |
| 2024-12-02 | PSN Free | 0 |
| 2024-12-02 | PSN Paid | 0 |
| 2024-12-02 | Xbox | 0 |
| 2024-12-02 | Steam | 0 |
| 2024-12-02 | Other | 0 |
| 2024-12-02 | Overall | 0 |
| 2024-12-03 | PSN Free | 0 |
| 2024-12-03 | PSN Paid | 1 |
| 2024-12-03 | Xbox | 0 |
| 2024-12-03 | Steam | 0 |
| 2024-12-03 | Other | 0 |
| 2024-12-03 | Overall | 1 |
| 2024-12-04 | PSN Free | 0 |
| 2024-12-04 | PSN Paid | 0 |
| 2024-12-04 | Xbox | 0 |
| 2024-12-04 | Steam | 0 |
| 2024-12-04 | Other | 0 |
| 2024-12-04 | Overall | 0 |
| 2024-12-05 | PSN Free | 1 |
| 2024-12-05 | PSN Paid | 0 |
| 2024-12-05 | Xbox | 0 |
| 2024-12-05 | Steam | 0 |
| 2024-12-05 | Other | 0 |
| 2024-12-05 | Overall | 1 |
| 2024-12-06 | PSN Free | 0 |
| 2024-12-06 | PSN Paid | 0 |
| 2024-12-06 | Xbox | 0 |
| 2024-12-06 | Steam | 0 |
| 2024-12-06 | Other | 0 |
| 2024-12-06 | Overall | 0 |
| 2024-12-07 | PSN Free | 0 |
| 2024-12-07 | PSN Paid | 0 |
| 2024-12-07 | Xbox | 0 |
| 2024-12-07 | Steam | 0 |
| 2024-12-07 | Other | 0 |
| 2024-12-07 | Overall | 0 |
| 2024-12-08 | PSN Free | 0 |
| 2024-12-08 | PSN Paid | 0 |
| 2024-12-08 | Xbox | 1 |
| 2024-12-08 | Steam | 0 |
| 2024-12-08 | Other | 0 |
| 2024-12-08 | Overall | 1 |
| 2024-12-09 | PSN Free | 0 |
| 2024-12-09 | PSN Paid | 0 |
| 2024-12-09 | Xbox | 0 |
| 2024-12-09 | Steam | 0 |
| 2024-12-09 | Other | 0 |
| 2024-12-09 | Overall | 0 |
| 2024-12-10 | PSN Free | 0 |
| 2024-12-10 | PSN Paid | 0 |
| 2024-12-10 | Xbox | 0 |
| 2024-12-10 | Steam | 1 |
| 2024-12-10 | Other | 0 |
| 2024-12-10 | Overall | 1 |
| 2024-12-11 | PSN Free | 0 |
| 2024-12-11 | PSN Paid | 0 |
| 2024-12-11 | Xbox | 0 |
| 2024-12-11 | Steam | 0 |
| 2024-12-11 | Other | 0 |
| 2024-12-11 | Overall | 0 |
| 2024-12-12 | PSN Free | 0 |
| 2024-12-12 | PSN Paid | 0 |
| 2024-12-12 | Xbox | 0 |
| 2024-12-12 | Steam | 0 |
| 2024-12-12 | Other | 0 |
| 2024-12-12 | Overall | 0 |
| 2024-12-13 | PSN Free | 0 |
| 2024-12-13 | PSN Paid | 0 |
| 2024-12-13 | Xbox | 0 |
| 2024-12-13 | Steam | 0 |
| 2024-12-13 | Other | 0 |
| 2024-12-13 | Overall | 0 |
| 2024-12-14 | PSN Free | 0 |
| 2024-12-14 | PSN Paid | 0 |
| 2024-12-14 | Xbox | 0 |
| 2024-12-14 | Steam | 0 |
| 2024-12-14 | Other | 0 |
| 2024-12-14 | Overall | 0 |
| 2024-12-15 | PSN Free | 1 |
| 2024-12-15 | PSN Paid | 0 |
| 2024-12-15 | Xbox | 0 |
| 2024-12-15 | Steam | 0 |
| 2024-12-15 | Other | 0 |
| 2024-12-15 | Overall | 1 |
| 2024-12-16 | PSN Free | 0 |
| 2024-12-16 | PSN Paid | 0 |
| 2024-12-16 | Xbox | 0 |
| 2024-12-16 | Steam | 0 |
| 2024-12-16 | Other | 0 |
| 2024-12-16 | Overall | 0 |
| 2024-12-17 | PSN Free | 0 |
| 2024-12-17 | PSN Paid | 0 |
| 2024-12-17 | Xbox | 0 |
| 2024-12-17 | Steam | 0 |
| 2024-12-17 | Other | 0 |
| 2024-12-17 | Overall | 0 |
| 2024-12-18 | PSN Free | 0 |
| 2024-12-18 | PSN Paid | 0 |
| 2024-12-18 | Xbox | 0 |
| 2024-12-18 | Steam | 0 |
| 2024-12-18 | Other | 0 |
| 2024-12-18 | Overall | 0 |
| 2024-12-19 | PSN Free | 0 |
| 2024-12-19 | PSN Paid | 0 |
| 2024-12-19 | Xbox | 0 |
| 2024-12-19 | Steam | 0 |
| 2024-12-19 | Other | 0 |
| 2024-12-19 | Overall | 0 |
| 2024-12-20 | PSN Free | 0 |
| 2024-12-20 | PSN Paid | 0 |
| 2024-12-20 | Xbox | 0 |
| 2024-12-20 | Steam | 1 |
| 2024-12-20 | Other | 0 |
| 2024-12-20 | Overall | 1 |
| 2024-12-21 | PSN Free | 0 |
| 2024-12-21 | PSN Paid | 0 |
| 2024-12-21 | Xbox | 0 |
| 2024-12-21 | Steam | 0 |
| 2024-12-21 | Other | 0 |
| 2024-12-21 | Overall | 0 |
| 2024-12-22 | PSN Free | 0 |
| 2024-12-22 | PSN Paid | 0 |
| 2024-12-22 | Xbox | 0 |
| 2024-12-22 | Steam | 0 |
| 2024-12-22 | Other | 0 |
| 2024-12-22 | Overall | 0 |
| 2024-12-23 | PSN Free | 0 |
| 2024-12-23 | PSN Paid | 0 |
| 2024-12-23 | Xbox | 0 |
| 2024-12-23 | Steam | 0 |
| 2024-12-23 | Other | 0 |
| 2024-12-23 | Overall | 0 |
| 2024-12-24 | PSN Free | 0 |
| 2024-12-24 | PSN Paid | 0 |
| 2024-12-24 | Xbox | 0 |
| 2024-12-24 | Steam | 0 |
| 2024-12-24 | Other | 0 |
| 2024-12-24 | Overall | 0 |
| 2024-12-25 | PSN Free | 0 |
| 2024-12-25 | PSN Paid | 0 |
| 2024-12-25 | Xbox | 0 |
| 2024-12-25 | Steam | 0 |
| 2024-12-25 | Other | 0 |
| 2024-12-25 | Overall | 0 |
| 2024-12-26 | PSN Free | 0 |
| 2024-12-26 | PSN Paid | 0 |
| 2024-12-26 | Xbox | 0 |
| 2024-12-26 | Steam | 0 |
| 2024-12-26 | Other | 0 |
| 2024-12-26 | Overall | 0 |
| 2024-12-27 | PSN Free | 0 |
| 2024-12-27 | PSN Paid | 0 |
| 2024-12-27 | Xbox | 0 |
| 2024-12-27 | Steam | 0 |
| 2024-12-27 | Other | 0 |
| 2024-12-27 | Overall | 0 |
| 2024-12-28 | PSN Free | 0 |
| 2024-12-28 | PSN Paid | 0 |
| 2024-12-28 | Xbox | 0 |
| 2024-12-28 | Steam | 0 |
| 2024-12-28 | Other | 0 |
| 2024-12-28 | Overall | 0 |
| 2024-12-29 | PSN Free | 0 |
| 2024-12-29 | PSN Paid | 0 |
| 2024-12-29 | Xbox | 0 |
| 2024-12-29 | Steam | 0 |
| 2024-12-29 | Other | 0 |
| 2024-12-29 | Overall | 0 |
| 2024-12-30 | PSN Free | 0 |
| 2024-12-30 | PSN Paid | 0 |
| 2024-12-30 | Xbox | 0 |
| 2024-12-30 | Steam | 0 |
| 2024-12-30 | Other | 0 |
| 2024-12-30 | Overall | 0 |
| 2024-12-31 | PSN Free | 0 |
| 2024-12-31 | PSN Paid | 0 |
| 2024-12-31 | Xbox | 0 |
| 2024-12-31 | Steam | 0 |
| 2024-12-31 | Other | 0 |
| 2024-12-31 | Overall | 0 |

---
## Q21

**Question:** What is the daily active user count by platform (Xbox, Steam, PSN Paid, PSN Free, Other, and Overall) from September to December 2024? Output one row per date per platform.

```sql
WITH params AS (
  SELECT
    DATE '2024-09-01' AS start_date,
    DATE '2024-12-31' AS end_date
),
date_spine AS (
  SELECT d AS activity_date
  FROM params, UNNEST(GENERATE_DATE_ARRAY(params.start_date, params.end_date)) AS d
),
platforms AS (
  SELECT platform FROM UNNEST(['PSN Free','PSN Paid','Xbox','Steam','Other','Overall']) AS platform
),
dwd_user_day AS (
  SELECT
    dtstatdate,
    os,
    openid AS userid
  FROM `lufeng-demo.tencent_game.dwd_dl2_player_active_d`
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
  FROM `lufeng-demo.tencent_game.dl2_ps_plus_players`
  GROUP BY 1
),
labeled AS (
  SELECT
    a.dtstatdate AS activity_date,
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
agg AS (
  SELECT
    activity_date,
    platform,
    COUNT(DISTINCT userid) AS active_users
  FROM labeled
  WHERE platform IS NOT NULL
  GROUP BY 1, 2
  UNION ALL
  SELECT
    dtstatdate AS activity_date,
    'Overall' AS platform,
    COUNT(DISTINCT userid) AS active_users
  FROM dwd_user_day
  GROUP BY 1, 2
)
SELECT
  ds.activity_date,
  p.platform,
  COALESCE(a.active_users, 0) AS active_users
FROM date_spine ds
CROSS JOIN platforms p
LEFT JOIN agg a
  ON ds.activity_date = a.activity_date
  AND p.platform = a.platform
ORDER BY ds.activity_date,
  CASE p.platform
    WHEN 'PSN Free' THEN 1
    WHEN 'PSN Paid' THEN 2
    WHEN 'Xbox' THEN 3
    WHEN 'Steam' THEN 4
    WHEN 'Other' THEN 5
    WHEN 'Overall' THEN 6
  END
```

**Result:**

| activity_date | platform | active_users |
| --- | --- | --- |
| 2024-09-01 | PSN Free | 0 |
| 2024-09-01 | PSN Paid | 5 |
| 2024-09-01 | Xbox | 2 |
| 2024-09-01 | Steam | 3 |
| 2024-09-01 | Other | 3 |
| 2024-09-01 | Overall | 13 |
| 2024-09-02 | PSN Free | 0 |
| 2024-09-02 | PSN Paid | 4 |
| 2024-09-02 | Xbox | 3 |
| 2024-09-02 | Steam | 3 |
| 2024-09-02 | Other | 3 |
| 2024-09-02 | Overall | 13 |
| 2024-09-03 | PSN Free | 0 |
| 2024-09-03 | PSN Paid | 0 |
| 2024-09-03 | Xbox | 1 |
| 2024-09-03 | Steam | 3 |
| 2024-09-03 | Other | 2 |
| 2024-09-03 | Overall | 6 |
| 2024-09-04 | PSN Free | 0 |
| 2024-09-04 | PSN Paid | 3 |
| 2024-09-04 | Xbox | 2 |
| 2024-09-04 | Steam | 5 |
| 2024-09-04 | Other | 1 |
| 2024-09-04 | Overall | 11 |
| 2024-09-05 | PSN Free | 0 |
| 2024-09-05 | PSN Paid | 6 |
| 2024-09-05 | Xbox | 0 |
| 2024-09-05 | Steam | 5 |
| 2024-09-05 | Other | 3 |
| 2024-09-05 | Overall | 14 |
| 2024-09-06 | PSN Free | 0 |
| 2024-09-06 | PSN Paid | 4 |
| 2024-09-06 | Xbox | 4 |
| 2024-09-06 | Steam | 3 |
| 2024-09-06 | Other | 2 |
| 2024-09-06 | Overall | 13 |
| 2024-09-07 | PSN Free | 0 |
| 2024-09-07 | PSN Paid | 4 |
| 2024-09-07 | Xbox | 4 |
| 2024-09-07 | Steam | 5 |
| 2024-09-07 | Other | 0 |
| 2024-09-07 | Overall | 13 |
| 2024-09-08 | PSN Free | 0 |
| 2024-09-08 | PSN Paid | 4 |
| 2024-09-08 | Xbox | 2 |
| 2024-09-08 | Steam | 3 |
| 2024-09-08 | Other | 2 |
| 2024-09-08 | Overall | 11 |
| 2024-09-09 | PSN Free | 0 |
| 2024-09-09 | PSN Paid | 6 |
| 2024-09-09 | Xbox | 3 |
| 2024-09-09 | Steam | 4 |
| 2024-09-09 | Other | 1 |
| 2024-09-09 | Overall | 14 |
| 2024-09-10 | PSN Free | 0 |
| 2024-09-10 | PSN Paid | 3 |
| 2024-09-10 | Xbox | 2 |
| 2024-09-10 | Steam | 2 |
| 2024-09-10 | Other | 2 |
| 2024-09-10 | Overall | 9 |
| 2024-09-11 | PSN Free | 0 |
| 2024-09-11 | PSN Paid | 3 |
| 2024-09-11 | Xbox | 1 |
| 2024-09-11 | Steam | 3 |
| 2024-09-11 | Other | 4 |
| 2024-09-11 | Overall | 11 |
| 2024-09-12 | PSN Free | 0 |
| 2024-09-12 | PSN Paid | 2 |
| 2024-09-12 | Xbox | 3 |
| 2024-09-12 | Steam | 4 |
| 2024-09-12 | Other | 2 |
| 2024-09-12 | Overall | 11 |
| 2024-09-13 | PSN Free | 0 |
| 2024-09-13 | PSN Paid | 8 |
| 2024-09-13 | Xbox | 4 |
| 2024-09-13 | Steam | 5 |
| 2024-09-13 | Other | 1 |
| 2024-09-13 | Overall | 18 |
| 2024-09-14 | PSN Free | 0 |
| 2024-09-14 | PSN Paid | 2 |
| 2024-09-14 | Xbox | 4 |
| 2024-09-14 | Steam | 4 |
| 2024-09-14 | Other | 4 |
| 2024-09-14 | Overall | 14 |
| 2024-09-15 | PSN Free | 0 |
| 2024-09-15 | PSN Paid | 4 |
| 2024-09-15 | Xbox | 3 |
| 2024-09-15 | Steam | 3 |
| 2024-09-15 | Other | 0 |
| 2024-09-15 | Overall | 10 |
| 2024-09-16 | PSN Free | 0 |
| 2024-09-16 | PSN Paid | 5 |
| 2024-09-16 | Xbox | 3 |
| 2024-09-16 | Steam | 4 |
| 2024-09-16 | Other | 3 |
| 2024-09-16 | Overall | 15 |
| 2024-09-17 | PSN Free | 0 |
| 2024-09-17 | PSN Paid | 5 |
| 2024-09-17 | Xbox | 4 |
| 2024-09-17 | Steam | 1 |
| 2024-09-17 | Other | 1 |
| 2024-09-17 | Overall | 11 |
| 2024-09-18 | PSN Free | 0 |
| 2024-09-18 | PSN Paid | 6 |
| 2024-09-18 | Xbox | 4 |
| 2024-09-18 | Steam | 5 |
| 2024-09-18 | Other | 1 |
| 2024-09-18 | Overall | 16 |
| 2024-09-19 | PSN Free | 0 |
| 2024-09-19 | PSN Paid | 1 |
| 2024-09-19 | Xbox | 1 |
| 2024-09-19 | Steam | 4 |
| 2024-09-19 | Other | 3 |
| 2024-09-19 | Overall | 9 |
| 2024-09-20 | PSN Free | 0 |
| 2024-09-20 | PSN Paid | 2 |
| 2024-09-20 | Xbox | 4 |
| 2024-09-20 | Steam | 4 |
| 2024-09-20 | Other | 1 |
| 2024-09-20 | Overall | 11 |
| 2024-09-21 | PSN Free | 0 |
| 2024-09-21 | PSN Paid | 4 |
| 2024-09-21 | Xbox | 3 |
| 2024-09-21 | Steam | 2 |
| 2024-09-21 | Other | 3 |
| 2024-09-21 | Overall | 12 |
| 2024-09-22 | PSN Free | 0 |
| 2024-09-22 | PSN Paid | 5 |
| 2024-09-22 | Xbox | 2 |
| 2024-09-22 | Steam | 3 |
| 2024-09-22 | Other | 1 |
| 2024-09-22 | Overall | 11 |
| 2024-09-23 | PSN Free | 0 |
| 2024-09-23 | PSN Paid | 4 |
| 2024-09-23 | Xbox | 4 |
| 2024-09-23 | Steam | 6 |
| 2024-09-23 | Other | 3 |
| 2024-09-23 | Overall | 17 |
| 2024-09-24 | PSN Free | 0 |
| 2024-09-24 | PSN Paid | 2 |
| 2024-09-24 | Xbox | 2 |
| 2024-09-24 | Steam | 3 |
| 2024-09-24 | Other | 4 |
| 2024-09-24 | Overall | 11 |
| 2024-09-25 | PSN Free | 0 |
| 2024-09-25 | PSN Paid | 3 |
| 2024-09-25 | Xbox | 4 |
| 2024-09-25 | Steam | 3 |
| 2024-09-25 | Other | 0 |
| 2024-09-25 | Overall | 10 |
| 2024-09-26 | PSN Free | 0 |
| 2024-09-26 | PSN Paid | 6 |
| 2024-09-26 | Xbox | 2 |
| 2024-09-26 | Steam | 3 |
| 2024-09-26 | Other | 2 |
| 2024-09-26 | Overall | 13 |
| 2024-09-27 | PSN Free | 0 |
| 2024-09-27 | PSN Paid | 5 |
| 2024-09-27 | Xbox | 5 |
| 2024-09-27 | Steam | 4 |
| 2024-09-27 | Other | 2 |
| 2024-09-27 | Overall | 16 |
| 2024-09-28 | PSN Free | 0 |
| 2024-09-28 | PSN Paid | 5 |
| 2024-09-28 | Xbox | 3 |
| 2024-09-28 | Steam | 3 |
| 2024-09-28 | Other | 1 |
| 2024-09-28 | Overall | 12 |
| 2024-09-29 | PSN Free | 0 |
| 2024-09-29 | PSN Paid | 5 |
| 2024-09-29 | Xbox | 3 |
| 2024-09-29 | Steam | 5 |
| 2024-09-29 | Other | 2 |
| 2024-09-29 | Overall | 15 |
| 2024-09-30 | PSN Free | 0 |
| 2024-09-30 | PSN Paid | 2 |
| 2024-09-30 | Xbox | 2 |
| 2024-09-30 | Steam | 5 |
| 2024-09-30 | Other | 2 |
| 2024-09-30 | Overall | 11 |
| 2024-10-01 | PSN Free | 0 |
| 2024-10-01 | PSN Paid | 7 |
| 2024-10-01 | Xbox | 4 |
| 2024-10-01 | Steam | 1 |
| 2024-10-01 | Other | 2 |
| 2024-10-01 | Overall | 14 |
| 2024-10-02 | PSN Free | 0 |
| 2024-10-02 | PSN Paid | 6 |
| 2024-10-02 | Xbox | 3 |
| 2024-10-02 | Steam | 5 |
| 2024-10-02 | Other | 2 |
| 2024-10-02 | Overall | 16 |
| 2024-10-03 | PSN Free | 0 |
| 2024-10-03 | PSN Paid | 4 |
| 2024-10-03 | Xbox | 2 |
| 2024-10-03 | Steam | 2 |
| 2024-10-03 | Other | 3 |
| 2024-10-03 | Overall | 11 |
| 2024-10-04 | PSN Free | 0 |
| 2024-10-04 | PSN Paid | 5 |
| 2024-10-04 | Xbox | 2 |
| 2024-10-04 | Steam | 2 |
| 2024-10-04 | Other | 3 |
| 2024-10-04 | Overall | 12 |
| 2024-10-05 | PSN Free | 0 |
| 2024-10-05 | PSN Paid | 4 |
| 2024-10-05 | Xbox | 3 |
| 2024-10-05 | Steam | 5 |
| 2024-10-05 | Other | 3 |
| 2024-10-05 | Overall | 15 |
| 2024-10-06 | PSN Free | 0 |
| 2024-10-06 | PSN Paid | 5 |
| 2024-10-06 | Xbox | 4 |
| 2024-10-06 | Steam | 4 |
| 2024-10-06 | Other | 3 |
| 2024-10-06 | Overall | 16 |
| 2024-10-07 | PSN Free | 0 |
| 2024-10-07 | PSN Paid | 2 |
| 2024-10-07 | Xbox | 2 |
| 2024-10-07 | Steam | 1 |
| 2024-10-07 | Other | 2 |
| 2024-10-07 | Overall | 7 |
| 2024-10-08 | PSN Free | 0 |
| 2024-10-08 | PSN Paid | 5 |
| 2024-10-08 | Xbox | 6 |
| 2024-10-08 | Steam | 3 |
| 2024-10-08 | Other | 2 |
| 2024-10-08 | Overall | 16 |
| 2024-10-09 | PSN Free | 0 |
| 2024-10-09 | PSN Paid | 6 |
| 2024-10-09 | Xbox | 4 |
| 2024-10-09 | Steam | 2 |
| 2024-10-09 | Other | 2 |
| 2024-10-09 | Overall | 14 |
| 2024-10-10 | PSN Free | 0 |
| 2024-10-10 | PSN Paid | 6 |
| 2024-10-10 | Xbox | 2 |
| 2024-10-10 | Steam | 6 |
| 2024-10-10 | Other | 2 |
| 2024-10-10 | Overall | 16 |
| 2024-10-11 | PSN Free | 0 |
| 2024-10-11 | PSN Paid | 5 |
| 2024-10-11 | Xbox | 4 |
| 2024-10-11 | Steam | 5 |
| 2024-10-11 | Other | 1 |
| 2024-10-11 | Overall | 15 |
| 2024-10-12 | PSN Free | 0 |
| 2024-10-12 | PSN Paid | 7 |
| 2024-10-12 | Xbox | 1 |
| 2024-10-12 | Steam | 6 |
| 2024-10-12 | Other | 3 |
| 2024-10-12 | Overall | 17 |
| 2024-10-13 | PSN Free | 0 |
| 2024-10-13 | PSN Paid | 6 |
| 2024-10-13 | Xbox | 2 |
| 2024-10-13 | Steam | 4 |
| 2024-10-13 | Other | 3 |
| 2024-10-13 | Overall | 15 |
| 2024-10-14 | PSN Free | 0 |
| 2024-10-14 | PSN Paid | 6 |
| 2024-10-14 | Xbox | 4 |
| 2024-10-14 | Steam | 3 |
| 2024-10-14 | Other | 3 |
| 2024-10-14 | Overall | 16 |
| 2024-10-15 | PSN Free | 0 |
| 2024-10-15 | PSN Paid | 4 |
| 2024-10-15 | Xbox | 3 |
| 2024-10-15 | Steam | 5 |
| 2024-10-15 | Other | 3 |
| 2024-10-15 | Overall | 15 |
| 2024-10-16 | PSN Free | 0 |
| 2024-10-16 | PSN Paid | 2 |
| 2024-10-16 | Xbox | 4 |
| 2024-10-16 | Steam | 2 |
| 2024-10-16 | Other | 4 |
| 2024-10-16 | Overall | 12 |
| 2024-10-17 | PSN Free | 0 |
| 2024-10-17 | PSN Paid | 5 |
| 2024-10-17 | Xbox | 5 |
| 2024-10-17 | Steam | 3 |
| 2024-10-17 | Other | 2 |
| 2024-10-17 | Overall | 15 |
| 2024-10-18 | PSN Free | 0 |
| 2024-10-18 | PSN Paid | 5 |
| 2024-10-18 | Xbox | 1 |
| 2024-10-18 | Steam | 4 |
| 2024-10-18 | Other | 3 |
| 2024-10-18 | Overall | 13 |
| 2024-10-19 | PSN Free | 0 |
| 2024-10-19 | PSN Paid | 3 |
| 2024-10-19 | Xbox | 2 |
| 2024-10-19 | Steam | 1 |
| 2024-10-19 | Other | 3 |
| 2024-10-19 | Overall | 9 |
| 2024-10-20 | PSN Free | 0 |
| 2024-10-20 | PSN Paid | 1 |
| 2024-10-20 | Xbox | 5 |
| 2024-10-20 | Steam | 1 |
| 2024-10-20 | Other | 2 |
| 2024-10-20 | Overall | 9 |
| 2024-10-21 | PSN Free | 0 |
| 2024-10-21 | PSN Paid | 5 |
| 2024-10-21 | Xbox | 3 |
| 2024-10-21 | Steam | 4 |
| 2024-10-21 | Other | 1 |
| 2024-10-21 | Overall | 13 |
| 2024-10-22 | PSN Free | 0 |
| 2024-10-22 | PSN Paid | 3 |
| 2024-10-22 | Xbox | 3 |
| 2024-10-22 | Steam | 4 |
| 2024-10-22 | Other | 3 |
| 2024-10-22 | Overall | 13 |
| 2024-10-23 | PSN Free | 0 |
| 2024-10-23 | PSN Paid | 3 |
| 2024-10-23 | Xbox | 3 |
| 2024-10-23 | Steam | 1 |
| 2024-10-23 | Other | 3 |
| 2024-10-23 | Overall | 10 |
| 2024-10-24 | PSN Free | 0 |
| 2024-10-24 | PSN Paid | 4 |
| 2024-10-24 | Xbox | 5 |
| 2024-10-24 | Steam | 6 |
| 2024-10-24 | Other | 1 |
| 2024-10-24 | Overall | 16 |
| 2024-10-25 | PSN Free | 0 |
| 2024-10-25 | PSN Paid | 4 |
| 2024-10-25 | Xbox | 1 |
| 2024-10-25 | Steam | 4 |
| 2024-10-25 | Other | 2 |
| 2024-10-25 | Overall | 11 |
| 2024-10-26 | PSN Free | 0 |
| 2024-10-26 | PSN Paid | 5 |
| 2024-10-26 | Xbox | 3 |
| 2024-10-26 | Steam | 3 |
| 2024-10-26 | Other | 3 |
| 2024-10-26 | Overall | 14 |
| 2024-10-27 | PSN Free | 0 |
| 2024-10-27 | PSN Paid | 2 |
| 2024-10-27 | Xbox | 2 |
| 2024-10-27 | Steam | 5 |
| 2024-10-27 | Other | 2 |
| 2024-10-27 | Overall | 11 |
| 2024-10-28 | PSN Free | 0 |
| 2024-10-28 | PSN Paid | 3 |
| 2024-10-28 | Xbox | 1 |
| 2024-10-28 | Steam | 10 |
| 2024-10-28 | Other | 1 |
| 2024-10-28 | Overall | 15 |
| 2024-10-29 | PSN Free | 0 |
| 2024-10-29 | PSN Paid | 2 |
| 2024-10-29 | Xbox | 1 |
| 2024-10-29 | Steam | 5 |
| 2024-10-29 | Other | 1 |
| 2024-10-29 | Overall | 9 |
| 2024-10-30 | PSN Free | 0 |
| 2024-10-30 | PSN Paid | 3 |
| 2024-10-30 | Xbox | 0 |
| 2024-10-30 | Steam | 5 |
| 2024-10-30 | Other | 3 |
| 2024-10-30 | Overall | 11 |
| 2024-10-31 | PSN Free | 0 |
| 2024-10-31 | PSN Paid | 5 |
| 2024-10-31 | Xbox | 2 |
| 2024-10-31 | Steam | 6 |
| 2024-10-31 | Other | 5 |
| 2024-10-31 | Overall | 18 |
| 2024-11-01 | PSN Free | 0 |
| 2024-11-01 | PSN Paid | 6 |
| 2024-11-01 | Xbox | 4 |
| 2024-11-01 | Steam | 6 |
| 2024-11-01 | Other | 2 |
| 2024-11-01 | Overall | 18 |
| 2024-11-02 | PSN Free | 0 |
| 2024-11-02 | PSN Paid | 8 |
| 2024-11-02 | Xbox | 4 |
| 2024-11-02 | Steam | 3 |
| 2024-11-02 | Other | 2 |
| 2024-11-02 | Overall | 17 |
| 2024-11-03 | PSN Free | 0 |
| 2024-11-03 | PSN Paid | 6 |
| 2024-11-03 | Xbox | 6 |
| 2024-11-03 | Steam | 7 |
| 2024-11-03 | Other | 4 |
| 2024-11-03 | Overall | 23 |
| 2024-11-04 | PSN Free | 0 |
| 2024-11-04 | PSN Paid | 7 |
| 2024-11-04 | Xbox | 5 |
| 2024-11-04 | Steam | 6 |
| 2024-11-04 | Other | 4 |
| 2024-11-04 | Overall | 22 |
| 2024-11-05 | PSN Free | 0 |
| 2024-11-05 | PSN Paid | 5 |
| 2024-11-05 | Xbox | 3 |
| 2024-11-05 | Steam | 5 |
| 2024-11-05 | Other | 4 |
| 2024-11-05 | Overall | 17 |
| 2024-11-06 | PSN Free | 0 |
| 2024-11-06 | PSN Paid | 8 |
| 2024-11-06 | Xbox | 5 |
| 2024-11-06 | Steam | 9 |
| 2024-11-06 | Other | 3 |
| 2024-11-06 | Overall | 25 |
| 2024-11-07 | PSN Free | 0 |
| 2024-11-07 | PSN Paid | 9 |
| 2024-11-07 | Xbox | 6 |
| 2024-11-07 | Steam | 7 |
| 2024-11-07 | Other | 5 |
| 2024-11-07 | Overall | 27 |
| 2024-11-08 | PSN Free | 0 |
| 2024-11-08 | PSN Paid | 9 |
| 2024-11-08 | Xbox | 4 |
| 2024-11-08 | Steam | 6 |
| 2024-11-08 | Other | 3 |
| 2024-11-08 | Overall | 22 |
| 2024-11-09 | PSN Free | 0 |
| 2024-11-09 | PSN Paid | 5 |
| 2024-11-09 | Xbox | 6 |
| 2024-11-09 | Steam | 7 |
| 2024-11-09 | Other | 4 |
| 2024-11-09 | Overall | 22 |
| 2024-11-10 | PSN Free | 0 |
| 2024-11-10 | PSN Paid | 8 |
| 2024-11-10 | Xbox | 5 |
| 2024-11-10 | Steam | 5 |
| 2024-11-10 | Other | 5 |
| 2024-11-10 | Overall | 23 |
| 2024-11-11 | PSN Free | 0 |
| 2024-11-11 | PSN Paid | 7 |
| 2024-11-11 | Xbox | 7 |
| 2024-11-11 | Steam | 6 |
| 2024-11-11 | Other | 5 |
| 2024-11-11 | Overall | 25 |
| 2024-11-12 | PSN Free | 0 |
| 2024-11-12 | PSN Paid | 8 |
| 2024-11-12 | Xbox | 5 |
| 2024-11-12 | Steam | 8 |
| 2024-11-12 | Other | 5 |
| 2024-11-12 | Overall | 26 |
| 2024-11-13 | PSN Free | 0 |
| 2024-11-13 | PSN Paid | 7 |
| 2024-11-13 | Xbox | 5 |
| 2024-11-13 | Steam | 8 |
| 2024-11-13 | Other | 6 |
| 2024-11-13 | Overall | 26 |
| 2024-11-14 | PSN Free | 0 |
| 2024-11-14 | PSN Paid | 9 |
| 2024-11-14 | Xbox | 6 |
| 2024-11-14 | Steam | 8 |
| 2024-11-14 | Other | 4 |
| 2024-11-14 | Overall | 27 |
| 2024-11-15 | PSN Free | 0 |
| 2024-11-15 | PSN Paid | 8 |
| 2024-11-15 | Xbox | 5 |
| 2024-11-15 | Steam | 6 |
| 2024-11-15 | Other | 2 |
| 2024-11-15 | Overall | 21 |
| 2024-11-16 | PSN Free | 0 |
| 2024-11-16 | PSN Paid | 5 |
| 2024-11-16 | Xbox | 3 |
| 2024-11-16 | Steam | 7 |
| 2024-11-16 | Other | 6 |
| 2024-11-16 | Overall | 21 |
| 2024-11-17 | PSN Free | 0 |
| 2024-11-17 | PSN Paid | 6 |
| 2024-11-17 | Xbox | 6 |
| 2024-11-17 | Steam | 7 |
| 2024-11-17 | Other | 6 |
| 2024-11-17 | Overall | 25 |
| 2024-11-18 | PSN Free | 0 |
| 2024-11-18 | PSN Paid | 8 |
| 2024-11-18 | Xbox | 6 |
| 2024-11-18 | Steam | 9 |
| 2024-11-18 | Other | 8 |
| 2024-11-18 | Overall | 31 |
| 2024-11-19 | PSN Free | 1 |
| 2024-11-19 | PSN Paid | 4 |
| 2024-11-19 | Xbox | 3 |
| 2024-11-19 | Steam | 8 |
| 2024-11-19 | Other | 5 |
| 2024-11-19 | Overall | 21 |
| 2024-11-20 | PSN Free | 2 |
| 2024-11-20 | PSN Paid | 6 |
| 2024-11-20 | Xbox | 7 |
| 2024-11-20 | Steam | 6 |
| 2024-11-20 | Other | 5 |
| 2024-11-20 | Overall | 26 |
| 2024-11-21 | PSN Free | 2 |
| 2024-11-21 | PSN Paid | 8 |
| 2024-11-21 | Xbox | 6 |
| 2024-11-21 | Steam | 7 |
| 2024-11-21 | Other | 4 |
| 2024-11-21 | Overall | 27 |
| 2024-11-22 | PSN Free | 4 |
| 2024-11-22 | PSN Paid | 5 |
| 2024-11-22 | Xbox | 5 |
| 2024-11-22 | Steam | 10 |
| 2024-11-22 | Other | 4 |
| 2024-11-22 | Overall | 28 |
| 2024-11-23 | PSN Free | 3 |
| 2024-11-23 | PSN Paid | 4 |
| 2024-11-23 | Xbox | 7 |
| 2024-11-23 | Steam | 9 |
| 2024-11-23 | Other | 3 |
| 2024-11-23 | Overall | 26 |
| 2024-11-24 | PSN Free | 2 |
| 2024-11-24 | PSN Paid | 4 |
| 2024-11-24 | Xbox | 4 |
| 2024-11-24 | Steam | 6 |
| 2024-11-24 | Other | 5 |
| 2024-11-24 | Overall | 21 |
| 2024-11-25 | PSN Free | 3 |
| 2024-11-25 | PSN Paid | 6 |
| 2024-11-25 | Xbox | 6 |
| 2024-11-25 | Steam | 9 |
| 2024-11-25 | Other | 5 |
| 2024-11-25 | Overall | 29 |
| 2024-11-26 | PSN Free | 4 |
| 2024-11-26 | PSN Paid | 1 |
| 2024-11-26 | Xbox | 6 |
| 2024-11-26 | Steam | 6 |
| 2024-11-26 | Other | 7 |
| 2024-11-26 | Overall | 24 |
| 2024-11-27 | PSN Free | 2 |
| 2024-11-27 | PSN Paid | 1 |
| 2024-11-27 | Xbox | 5 |
| 2024-11-27 | Steam | 6 |
| 2024-11-27 | Other | 6 |
| 2024-11-27 | Overall | 20 |
| 2024-11-28 | PSN Free | 4 |
| 2024-11-28 | PSN Paid | 2 |
| 2024-11-28 | Xbox | 7 |
| 2024-11-28 | Steam | 5 |
| 2024-11-28 | Other | 5 |
| 2024-11-28 | Overall | 23 |
| 2024-11-29 | PSN Free | 4 |
| 2024-11-29 | PSN Paid | 2 |
| 2024-11-29 | Xbox | 4 |
| 2024-11-29 | Steam | 6 |
| 2024-11-29 | Other | 4 |
| 2024-11-29 | Overall | 20 |
| 2024-11-30 | PSN Free | 4 |
| 2024-11-30 | PSN Paid | 3 |
| 2024-11-30 | Xbox | 6 |
| 2024-11-30 | Steam | 8 |
| 2024-11-30 | Other | 3 |
| 2024-11-30 | Overall | 24 |
| 2024-12-01 | PSN Free | 5 |
| 2024-12-01 | PSN Paid | 4 |
| 2024-12-01 | Xbox | 4 |
| 2024-12-01 | Steam | 6 |
| 2024-12-01 | Other | 4 |
| 2024-12-01 | Overall | 23 |
| 2024-12-02 | PSN Free | 6 |
| 2024-12-02 | PSN Paid | 4 |
| 2024-12-02 | Xbox | 3 |
| 2024-12-02 | Steam | 6 |
| 2024-12-02 | Other | 4 |
| 2024-12-02 | Overall | 23 |
| 2024-12-03 | PSN Free | 5 |
| 2024-12-03 | PSN Paid | 5 |
| 2024-12-03 | Xbox | 5 |
| 2024-12-03 | Steam | 4 |
| 2024-12-03 | Other | 5 |
| 2024-12-03 | Overall | 24 |
| 2024-12-04 | PSN Free | 5 |
| 2024-12-04 | PSN Paid | 4 |
| 2024-12-04 | Xbox | 2 |
| 2024-12-04 | Steam | 5 |
| 2024-12-04 | Other | 3 |
| 2024-12-04 | Overall | 19 |
| 2024-12-05 | PSN Free | 3 |
| 2024-12-05 | PSN Paid | 3 |
| 2024-12-05 | Xbox | 2 |
| 2024-12-05 | Steam | 5 |
| 2024-12-05 | Other | 3 |
| 2024-12-05 | Overall | 16 |
| 2024-12-06 | PSN Free | 7 |
| 2024-12-06 | PSN Paid | 6 |
| 2024-12-06 | Xbox | 4 |
| 2024-12-06 | Steam | 3 |
| 2024-12-06 | Other | 3 |
| 2024-12-06 | Overall | 23 |
| 2024-12-07 | PSN Free | 4 |
| 2024-12-07 | PSN Paid | 1 |
| 2024-12-07 | Xbox | 7 |
| 2024-12-07 | Steam | 6 |
| 2024-12-07 | Other | 3 |
| 2024-12-07 | Overall | 21 |
| 2024-12-08 | PSN Free | 8 |
| 2024-12-08 | PSN Paid | 6 |
| 2024-12-08 | Xbox | 6 |
| 2024-12-08 | Steam | 5 |
| 2024-12-08 | Other | 4 |
| 2024-12-08 | Overall | 29 |
| 2024-12-09 | PSN Free | 5 |
| 2024-12-09 | PSN Paid | 4 |
| 2024-12-09 | Xbox | 2 |
| 2024-12-09 | Steam | 5 |
| 2024-12-09 | Other | 4 |
| 2024-12-09 | Overall | 20 |
| 2024-12-10 | PSN Free | 6 |
| 2024-12-10 | PSN Paid | 5 |
| 2024-12-10 | Xbox | 4 |
| 2024-12-10 | Steam | 10 |
| 2024-12-10 | Other | 4 |
| 2024-12-10 | Overall | 29 |
| 2024-12-11 | PSN Free | 7 |
| 2024-12-11 | PSN Paid | 6 |
| 2024-12-11 | Xbox | 6 |
| 2024-12-11 | Steam | 8 |
| 2024-12-11 | Other | 5 |
| 2024-12-11 | Overall | 32 |
| 2024-12-12 | PSN Free | 5 |
| 2024-12-12 | PSN Paid | 7 |
| 2024-12-12 | Xbox | 8 |
| 2024-12-12 | Steam | 4 |
| 2024-12-12 | Other | 4 |
| 2024-12-12 | Overall | 28 |
| 2024-12-13 | PSN Free | 6 |
| 2024-12-13 | PSN Paid | 5 |
| 2024-12-13 | Xbox | 7 |
| 2024-12-13 | Steam | 8 |
| 2024-12-13 | Other | 3 |
| 2024-12-13 | Overall | 29 |
| 2024-12-14 | PSN Free | 9 |
| 2024-12-14 | PSN Paid | 7 |
| 2024-12-14 | Xbox | 5 |
| 2024-12-14 | Steam | 10 |
| 2024-12-14 | Other | 6 |
| 2024-12-14 | Overall | 37 |
| 2024-12-15 | PSN Free | 5 |
| 2024-12-15 | PSN Paid | 3 |
| 2024-12-15 | Xbox | 8 |
| 2024-12-15 | Steam | 12 |
| 2024-12-15 | Other | 6 |
| 2024-12-15 | Overall | 34 |
| 2024-12-16 | PSN Free | 6 |
| 2024-12-16 | PSN Paid | 5 |
| 2024-12-16 | Xbox | 4 |
| 2024-12-16 | Steam | 11 |
| 2024-12-16 | Other | 4 |
| 2024-12-16 | Overall | 30 |
| 2024-12-17 | PSN Free | 6 |
| 2024-12-17 | PSN Paid | 6 |
| 2024-12-17 | Xbox | 6 |
| 2024-12-17 | Steam | 10 |
| 2024-12-17 | Other | 4 |
| 2024-12-17 | Overall | 32 |
| 2024-12-18 | PSN Free | 8 |
| 2024-12-18 | PSN Paid | 5 |
| 2024-12-18 | Xbox | 8 |
| 2024-12-18 | Steam | 7 |
| 2024-12-18 | Other | 4 |
| 2024-12-18 | Overall | 32 |
| 2024-12-19 | PSN Free | 9 |
| 2024-12-19 | PSN Paid | 4 |
| 2024-12-19 | Xbox | 5 |
| 2024-12-19 | Steam | 10 |
| 2024-12-19 | Other | 4 |
| 2024-12-19 | Overall | 32 |
| 2024-12-20 | PSN Free | 5 |
| 2024-12-20 | PSN Paid | 5 |
| 2024-12-20 | Xbox | 7 |
| 2024-12-20 | Steam | 11 |
| 2024-12-20 | Other | 4 |
| 2024-12-20 | Overall | 32 |
| 2024-12-21 | PSN Free | 6 |
| 2024-12-21 | PSN Paid | 3 |
| 2024-12-21 | Xbox | 6 |
| 2024-12-21 | Steam | 8 |
| 2024-12-21 | Other | 5 |
| 2024-12-21 | Overall | 28 |
| 2024-12-22 | PSN Free | 8 |
| 2024-12-22 | PSN Paid | 4 |
| 2024-12-22 | Xbox | 5 |
| 2024-12-22 | Steam | 7 |
| 2024-12-22 | Other | 7 |
| 2024-12-22 | Overall | 31 |
| 2024-12-23 | PSN Free | 8 |
| 2024-12-23 | PSN Paid | 3 |
| 2024-12-23 | Xbox | 9 |
| 2024-12-23 | Steam | 9 |
| 2024-12-23 | Other | 6 |
| 2024-12-23 | Overall | 35 |
| 2024-12-24 | PSN Free | 7 |
| 2024-12-24 | PSN Paid | 4 |
| 2024-12-24 | Xbox | 6 |
| 2024-12-24 | Steam | 11 |
| 2024-12-24 | Other | 4 |
| 2024-12-24 | Overall | 32 |
| 2024-12-25 | PSN Free | 5 |
| 2024-12-25 | PSN Paid | 5 |
| 2024-12-25 | Xbox | 4 |
| 2024-12-25 | Steam | 8 |
| 2024-12-25 | Other | 5 |
| 2024-12-25 | Overall | 27 |
| 2024-12-26 | PSN Free | 5 |
| 2024-12-26 | PSN Paid | 4 |
| 2024-12-26 | Xbox | 5 |
| 2024-12-26 | Steam | 10 |
| 2024-12-26 | Other | 5 |
| 2024-12-26 | Overall | 29 |
| 2024-12-27 | PSN Free | 7 |
| 2024-12-27 | PSN Paid | 6 |
| 2024-12-27 | Xbox | 7 |
| 2024-12-27 | Steam | 7 |
| 2024-12-27 | Other | 6 |
| 2024-12-27 | Overall | 33 |
| 2024-12-28 | PSN Free | 7 |
| 2024-12-28 | PSN Paid | 5 |
| 2024-12-28 | Xbox | 6 |
| 2024-12-28 | Steam | 11 |
| 2024-12-28 | Other | 4 |
| 2024-12-28 | Overall | 33 |
| 2024-12-29 | PSN Free | 7 |
| 2024-12-29 | PSN Paid | 6 |
| 2024-12-29 | Xbox | 5 |
| 2024-12-29 | Steam | 5 |
| 2024-12-29 | Other | 5 |
| 2024-12-29 | Overall | 28 |
| 2024-12-30 | PSN Free | 8 |
| 2024-12-30 | PSN Paid | 6 |
| 2024-12-30 | Xbox | 6 |
| 2024-12-30 | Steam | 7 |
| 2024-12-30 | Other | 6 |
| 2024-12-30 | Overall | 33 |
| 2024-12-31 | PSN Free | 5 |
| 2024-12-31 | PSN Paid | 5 |
| 2024-12-31 | Xbox | 7 |
| 2024-12-31 | Steam | 6 |
| 2024-12-31 | Other | 5 |
| 2024-12-31 | Overall | 28 |

---
## Q22

**Question:** What is the distribution of active user counts by lifetime cumulative progression stages (null, Prolog quest 1-3, Oldtown quest 4-10, Citycenter quest 11+, Finished No NG+, NG+ <=3, NG+ >3) across platforms (PSN Free, PSN Paid, Xbox, Steam, Other) for users active during the period from November 19, 2024 to December 18, 2024? Lifetime progression is measured from each player's registration date to the end of the period and includes New Game Plus activity. Output one row per platform per progression stage.

```sql
WITH params AS (
  SELECT
    DATE '2024-11-19' AS start_date,
    DATE '2024-12-18' AS end_date,
    DATE '2024-12-31' AS snapshot_date
),
campaign_active_users AS (
  SELECT DISTINCT
    openid,
    os
  FROM `lufeng-demo.tencent_game.dwd_dl2_player_active_d`
  CROSS JOIN params p
  WHERE dtstatdate BETWEEN p.start_date AND p.end_date
    AND os != 255
),
user_reg AS (
  SELECT
    openid,
    MIN(PARSE_DATE('%Y%m%d', CAST(register_date AS STRING))) AS register_date
  FROM `lufeng-demo.tencent_game.dwm_dl2_full_register_and_active_d_nologinchannel`
  CROSS JOIN params p
  WHERE dtstatdate = p.snapshot_date
    AND lang_type = '255'
    AND user_type = '255'
  GROUP BY openid
),
psn_free_users AS (
  SELECT
    userId AS openid,
    GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate))) AS psn_free_start_date
  FROM `lufeng-demo.tencent_game.dl2_ps_plus_players`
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
  LEFT JOIN `lufeng-demo.tencent_game.quests` t
    ON t.user = u.userid
   AND t.category = 'Main'
   AND DATE(t.timestamp) BETWEEN u.register_date AND p.end_date
  LEFT JOIN `lufeng-demo.tencent_game.dim_quest_objective_info` d
    ON t.quest_id = d.quest_id
  GROUP BY u.userid
),
ngp_info AS (
  SELECT
    u.userid,
    COUNTIF(s.new_game_plus = TRUE) AS ngp_cnt
  FROM active_user_reg u
  CROSS JOIN params p
  LEFT JOIN `lufeng-demo.tencent_game.session_created` s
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
      WHEN COALESCE(q.max_quest_order, 0) >= 11 THEN '3 Citycenter quest 11+'
      WHEN COALESCE(q.max_quest_order, 0) >= 4 THEN '2 Oldtown quest 4-10'
      WHEN COALESCE(q.max_quest_order, 0) >= 1 THEN '1 Prolog quest 1-3'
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
  progression_segment,
  COUNT(DISTINCT userid) AS active_users
FROM progression_bucket
GROUP BY platform, progression_segment
ORDER BY
  CASE progression_segment
    WHEN '0 null' THEN 0
    WHEN '1 Prolog quest 1-3' THEN 1
    WHEN '2 Oldtown quest 4-10' THEN 2
    WHEN '3 Citycenter quest 11+' THEN 3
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

**Result:**

| platform | progression_segment      | active_users |
| -------- | ------------------------ | ------------ |
| PSN Free | 0 null                   | 4            |
| PSN Paid | 0 null                   | 2            |
| Xbox     | 0 null                   | 2            |
| Steam    | 0 null                   | 3            |
| Other    | 0 null                   | 1            |
| PSN Free | 1 Prolog quest 1-3       | 1            |
| Xbox     | 1 Prolog quest 1-3       | 1            |
| Steam    | 1 Prolog quest 1-3       | 1            |
| Other    | 1 Prolog quest 1-3       | 2            |
| PSN Free | 2 Oldtown quest 4-10     | 1            |
| PSN Paid | 2 Oldtown quest 4-10     | 2            |
| Xbox     | 2 Oldtown quest 4-10     | 3            |
| Steam    | 2 Oldtown quest 4-10     | 3            |
| Other    | 2 Oldtown quest 4-10     | 1            |
| PSN Free | 3 Citycenter quest 11+   | 2            |
| PSN Paid | 3 Citycenter quest 11+   | 2            |
| Xbox     | 3 Citycenter quest 11+   | 2            |
| Steam    | 3 Citycenter quest 11+   | 3            |
| Other    | 3 Citycenter quest 11+   | 3            |
| PSN Free | 4 Finished No NG+        | 1            |
| Xbox     | 4 Finished No NG+        | 1            |
| Steam    | 4 Finished No NG+        | 2            |
| PSN Free | 5 NG+ <=3                | 1            |
| PSN Paid | 5 NG+ <=3                | 2            |
| Xbox     | 5 NG+ <=3                | 1            |
| Steam    | 5 NG+ <=3                | 1            |
| Other    | 5 NG+ <=3                | 1            |

---

## Q23

**Question:** What are the daily retention rates (D1, D2, D3, D5, D7, D14) for new users by platform from November 19, 2024 to December 31, 2024? Output one row per registration date per platform, with separate columns for D1, D2, D3, D5, D7, and D14 retention rates.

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
  FROM `lufeng-demo.tencent_game.dl2_ps_plus_players`
  GROUP BY 1
),
dwm_user_snapshot AS (
  SELECT
    PARSE_DATE('%Y%m%d', CAST(register_date AS STRING)) AS register_date,
    os,
    openid AS userid
  FROM `lufeng-demo.tencent_game.dwm_dl2_full_register_and_active_d_nologinchannel`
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
  FROM `lufeng-demo.tencent_game.dwd_dl2_player_active_d`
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

**Result:**

| d14_retention_rate | d1_retention_rate | d2_retention_rate | d3_retention_rate | d5_retention_rate | d7_retention_rate | platform | register_date |
| ------------------ | ----------------- | ----------------- | ----------------- | ----------------- | ----------------- | -------- | ------------- |
| 1.0                | 1.0               | 1.0               | 1.0               | 0.0               | 0.0               | PSN Free | 2024-11-20    |
| 0.0                | 1.0               | 1.0               | 1.0               | 1.0               | 1.0               | Steam    | 2024-11-20    |
| 1.0                | 1.0               | 1.0               | 1.0               | 1.0               | 0.0               | PSN Free | 2024-11-25    |
| 1.0                | 1.0               | 1.0               | 1.0               | 1.0               | 1.0               | PSN Free | 2024-12-01    |
| 1.0                | 1.0               | 0.0               | 1.0               | 1.0               | 1.0               | PSN Paid | 2024-12-03    |
| 1.0                | 1.0               | 1.0               | 1.0               | 0.0               | 1.0               | PSN Free | 2024-12-05    |
| 1.0                | 0.0               | 0.0               | 1.0               | 1.0               | 1.0               | Xbox     | 2024-12-08    |
| 1.0                | 1.0               | 0.0               | 0.0               | 1.0               | 1.0               | Steam    | 2024-12-10    |
| 1.0                | 0.0               | 0.0               | 0.0               | 0.0               | 1.0               | PSN Free | 2024-12-15    |
| 0.0                | 1.0               | 0.0               | 1.0               | 0.0               | 0.0               | Steam    | 2024-12-20    |

---

## Q24

**Question:** What is the daily Active players, Pay Rate and ARPPU by platform from November 19, 2024 to December 31, 2024? Output one row per date per platform.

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
  FROM `lufeng-demo.tencent_game.dwd_dl2_player_active_d`
  CROSS JOIN params p
  WHERE dtstatdate BETWEEN p.start_date AND p.end_date
    AND os != 255
  GROUP BY 1, 2, 3
),
psn_free_users AS (
  SELECT
    userId AS userid,
    GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate))) AS psn_free_start_date
  FROM `lufeng-demo.tencent_game.dl2_ps_plus_players`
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
  FROM `lufeng-demo.tencent_game.ods_dl2_igc_d`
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

**Result:**

| active_players | arppu | dtstatdate | pay_rate            | platform |
| -------------- | ----- | ---------- | ------------------- | -------- |
| 5              | NULL  | 2024-11-19 | 0.0                 | Other    |
| 1              | NULL  | 2024-11-19 | 0.0                 | PSN Free |
| 4              | NULL  | 2024-11-19 | 0.0                 | PSN Paid |
| 8              | NULL  | 2024-11-19 | 0.0                 | Steam    |
| 3              | NULL  | 2024-11-19 | 0.0                 | Xbox     |
| 5              | NULL  | 2024-11-20 | 0.0                 | Other    |
| 2              | NULL  | 2024-11-20 | 0.0                 | PSN Free |
| 6              | NULL  | 2024-11-20 | 0.0                 | PSN Paid |
| 6              | NULL  | 2024-11-20 | 0.0                 | Steam    |
| 7              | NULL  | 2024-11-20 | 0.0                 | Xbox     |
| 4              | NULL  | 2024-11-21 | 0.0                 | Other    |
| 2              | NULL  | 2024-11-21 | 0.0                 | PSN Free |
| 8              | NULL  | 2024-11-21 | 0.0                 | PSN Paid |
| 7              | NULL  | 2024-11-21 | 0.0                 | Steam    |
| 6              | NULL  | 2024-11-21 | 0.0                 | Xbox     |
| 4              | 29.99 | 2024-11-22 | 0.25                | Other    |
| 4              | NULL  | 2024-11-22 | 0.0                 | PSN Free |
| 5              | NULL  | 2024-11-22 | 0.0                 | PSN Paid |
| 10             | NULL  | 2024-11-22 | 0.0                 | Steam    |
| 5              | NULL  | 2024-11-22 | 0.0                 | Xbox     |
| 3              | NULL  | 2024-11-23 | 0.0                 | Other    |
| 3              | NULL  | 2024-11-23 | 0.0                 | PSN Free |
| 4              | NULL  | 2024-11-23 | 0.0                 | PSN Paid |
| 9              | NULL  | 2024-11-23 | 0.0                 | Steam    |
| 7              | 9.99  | 2024-11-23 | 0.14285714285714285 | Xbox     |
| 5              | NULL  | 2024-11-24 | 0.0                 | Other    |
| 2              | NULL  | 2024-11-24 | 0.0                 | PSN Free |
| 4              | NULL  | 2024-11-24 | 0.0                 | PSN Paid |
| 6              | NULL  | 2024-11-24 | 0.0                 | Steam    |
| 4              | NULL  | 2024-11-24 | 0.0                 | Xbox     |
| 5              | NULL  | 2024-11-25 | 0.0                 | Other    |
| 3              | NULL  | 2024-11-25 | 0.0                 | PSN Free |
| 6              | NULL  | 2024-11-25 | 0.0                 | PSN Paid |
| 9              | NULL  | 2024-11-25 | 0.0                 | Steam    |
| 6              | NULL  | 2024-11-25 | 0.0                 | Xbox     |
| 7              | NULL  | 2024-11-26 | 0.0                 | Other    |
| 4              | NULL  | 2024-11-26 | 0.0                 | PSN Free |
| 1              | NULL  | 2024-11-26 | 0.0                 | PSN Paid |
| 6              | NULL  | 2024-11-26 | 0.0                 | Steam    |
| 6              | 49.99 | 2024-11-26 | 0.16666666666666666 | Xbox     |
| 6              | NULL  | 2024-11-27 | 0.0                 | Other    |
| 2              | NULL  | 2024-11-27 | 0.0                 | PSN Free |
| 1              | NULL  | 2024-11-27 | 0.0                 | PSN Paid |
| 6              | 1.99  | 2024-11-27 | 0.16666666666666666 | Steam    |
| 5              | NULL  | 2024-11-27 | 0.0                 | Xbox     |
| 5              | NULL  | 2024-11-28 | 0.0                 | Other    |
| 4              | NULL  | 2024-11-28 | 0.0                 | PSN Free |
| 2              | NULL  | 2024-11-28 | 0.0                 | PSN Paid |
| 5              | NULL  | 2024-11-28 | 0.0                 | Steam    |
| 7              | NULL  | 2024-11-28 | 0.0                 | Xbox     |
| 4              | NULL  | 2024-11-29 | 0.0                 | Other    |
| 4              | NULL  | 2024-11-29 | 0.0                 | PSN Free |
| 2              | NULL  | 2024-11-29 | 0.0                 | PSN Paid |
| 6              | NULL  | 2024-11-29 | 0.0                 | Steam    |
| 4              | NULL  | 2024-11-29 | 0.0                 | Xbox     |
| 3              | NULL  | 2024-11-30 | 0.0                 | Other    |
| 4              | NULL  | 2024-11-30 | 0.0                 | PSN Free |
| 3              | NULL  | 2024-11-30 | 0.0                 | PSN Paid |
| 8              | NULL  | 2024-11-30 | 0.0                 | Steam    |
| 6              | NULL  | 2024-11-30 | 0.0                 | Xbox     |
| 4              | NULL  | 2024-12-01 | 0.0                 | Other    |
| 5              | NULL  | 2024-12-01 | 0.0                 | PSN Free |
| 4              | NULL  | 2024-12-01 | 0.0                 | PSN Paid |
| 6              | NULL  | 2024-12-01 | 0.0                 | Steam    |
| 4              | NULL  | 2024-12-01 | 0.0                 | Xbox     |
| 4              | NULL  | 2024-12-02 | 0.0                 | Other    |
| 6              | NULL  | 2024-12-02 | 0.0                 | PSN Free |
| 4              | 29.99 | 2024-12-02 | 0.25                | PSN Paid |
| 6              | NULL  | 2024-12-02 | 0.0                 | Steam    |
| 3              | NULL  | 2024-12-02 | 0.0                 | Xbox     |
| 5              | NULL  | 2024-12-03 | 0.0                 | Other    |
| 5              | NULL  | 2024-12-03 | 0.0                 | PSN Free |
| 5              | NULL  | 2024-12-03 | 0.0                 | PSN Paid |
| 4              | NULL  | 2024-12-03 | 0.0                 | Steam    |
| 5              | NULL  | 2024-12-03 | 0.0                 | Xbox     |
| 3              | 29.99 | 2024-12-04 | 0.3333333333333333  | Other    |
| 5              | NULL  | 2024-12-04 | 0.0                 | PSN Free |
| 4              | NULL  | 2024-12-04 | 0.0                 | PSN Paid |
| 5              | NULL  | 2024-12-04 | 0.0                 | Steam    |
| 2              | NULL  | 2024-12-04 | 0.0                 | Xbox     |
| 3              | NULL  | 2024-12-05 | 0.0                 | Other    |
| 3              | NULL  | 2024-12-05 | 0.0                 | PSN Free |
| 3              | NULL  | 2024-12-05 | 0.0                 | PSN Paid |
| 5              | NULL  | 2024-12-05 | 0.0                 | Steam    |
| 2              | NULL  | 2024-12-05 | 0.0                 | Xbox     |
| 3              | NULL  | 2024-12-06 | 0.0                 | Other    |
| 7              | NULL  | 2024-12-06 | 0.0                 | PSN Free |
| 6              | NULL  | 2024-12-06 | 0.0                 | PSN Paid |
| 3              | NULL  | 2024-12-06 | 0.0                 | Steam    |
| 4              | NULL  | 2024-12-06 | 0.0                 | Xbox     |
| 3              | NULL  | 2024-12-07 | 0.0                 | Other    |
| 4              | NULL  | 2024-12-07 | 0.0                 | PSN Free |
| 1              | NULL  | 2024-12-07 | 0.0                 | PSN Paid |
| 6              | NULL  | 2024-12-07 | 0.0                 | Steam    |
| 7              | NULL  | 2024-12-07 | 0.0                 | Xbox     |
| 4              | NULL  | 2024-12-08 | 0.0                 | Other    |
| 8              | NULL  | 2024-12-08 | 0.0                 | PSN Free |
| 6              | NULL  | 2024-12-08 | 0.0                 | PSN Paid |
| 5              | NULL  | 2024-12-08 | 0.0                 | Steam    |
| 6              | NULL  | 2024-12-08 | 0.0                 | Xbox     |
| 4              | NULL  | 2024-12-09 | 0.0                 | Other    |
| 5              | NULL  | 2024-12-09 | 0.0                 | PSN Free |
| 4              | NULL  | 2024-12-09 | 0.0                 | PSN Paid |
| 5              | NULL  | 2024-12-09 | 0.0                 | Steam    |
| 2              | NULL  | 2024-12-09 | 0.0                 | Xbox     |
| 4              | NULL  | 2024-12-10 | 0.0                 | Other    |
| 6              | NULL  | 2024-12-10 | 0.0                 | PSN Free |
| 5              | NULL  | 2024-12-10 | 0.0                 | PSN Paid |
| 10             | NULL  | 2024-12-10 | 0.0                 | Steam    |
| 4              | NULL  | 2024-12-10 | 0.0                 | Xbox     |
| 5              | NULL  | 2024-12-11 | 0.0                 | Other    |
| 7              | NULL  | 2024-12-11 | 0.0                 | PSN Free |
| 6              | NULL  | 2024-12-11 | 0.0                 | PSN Paid |
| 8              | 19.99 | 2024-12-11 | 0.125               | Steam    |
| 6              | NULL  | 2024-12-11 | 0.0                 | Xbox     |
| 4              | NULL  | 2024-12-12 | 0.0                 | Other    |
| 5              | NULL  | 2024-12-12 | 0.0                 | PSN Free |
| 7              | NULL  | 2024-12-12 | 0.0                 | PSN Paid |
| 4              | NULL  | 2024-12-12 | 0.0                 | Steam    |
| 8              | NULL  | 2024-12-12 | 0.0                 | Xbox     |
| 3              | NULL  | 2024-12-13 | 0.0                 | Other    |
| 6              | NULL  | 2024-12-13 | 0.0                 | PSN Free |
| 5              | 4.99  | 2024-12-13 | 0.2                 | PSN Paid |
| 8              | NULL  | 2024-12-13 | 0.0                 | Steam    |
| 7              | NULL  | 2024-12-13 | 0.0                 | Xbox     |
| 6              | NULL  | 2024-12-14 | 0.0                 | Other    |
| 9              | NULL  | 2024-12-14 | 0.0                 | PSN Free |
| 7              | NULL  | 2024-12-14 | 0.0                 | PSN Paid |
| 10             | NULL  | 2024-12-14 | 0.0                 | Steam    |
| 5              | NULL  | 2024-12-14 | 0.0                 | Xbox     |
| 6              | NULL  | 2024-12-15 | 0.0                 | Other    |
| 5              | NULL  | 2024-12-15 | 0.0                 | PSN Free |
| 3              | NULL  | 2024-12-15 | 0.0                 | PSN Paid |
| 12             | NULL  | 2024-12-15 | 0.0                 | Steam    |
| 8              | NULL  | 2024-12-15 | 0.0                 | Xbox     |
| 4              | NULL  | 2024-12-16 | 0.0                 | Other    |
| 6              | NULL  | 2024-12-16 | 0.0                 | PSN Free |
| 5              | NULL  | 2024-12-16 | 0.0                 | PSN Paid |
| 11             | 4.99  | 2024-12-16 | 0.09090909090909091 | Steam    |
| 4              | NULL  | 2024-12-16 | 0.0                 | Xbox     |
| 4              | NULL  | 2024-12-17 | 0.0                 | Other    |
| 6              | NULL  | 2024-12-17 | 0.0                 | PSN Free |
| 6              | NULL  | 2024-12-17 | 0.0                 | PSN Paid |
| 10             | NULL  | 2024-12-17 | 0.0                 | Steam    |
| 6              | NULL  | 2024-12-17 | 0.0                 | Xbox     |
| 4              | NULL  | 2024-12-18 | 0.0                 | Other    |
| 8              | NULL  | 2024-12-18 | 0.0                 | PSN Free |
| 5              | NULL  | 2024-12-18 | 0.0                 | PSN Paid |
| 7              | NULL  | 2024-12-18 | 0.0                 | Steam    |
| 8              | NULL  | 2024-12-18 | 0.0                 | Xbox     |
| 4              | NULL  | 2024-12-19 | 0.0                 | Other    |
| 9              | NULL  | 2024-12-19 | 0.0                 | PSN Free |
| 4              | NULL  | 2024-12-19 | 0.0                 | PSN Paid |
| 10             | 4.99  | 2024-12-19 | 0.1                 | Steam    |
| 5              | NULL  | 2024-12-19 | 0.0                 | Xbox     |
| 4              | NULL  | 2024-12-20 | 0.0                 | Other    |
| 5              | NULL  | 2024-12-20 | 0.0                 | PSN Free |
| 5              | NULL  | 2024-12-20 | 0.0                 | PSN Paid |
| 11             | NULL  | 2024-12-20 | 0.0                 | Steam    |
| 7              | NULL  | 2024-12-20 | 0.0                 | Xbox     |
| 5              | NULL  | 2024-12-21 | 0.0                 | Other    |
| 6              | NULL  | 2024-12-21 | 0.0                 | PSN Free |
| 3              | NULL  | 2024-12-21 | 0.0                 | PSN Paid |
| 8              | NULL  | 2024-12-21 | 0.0                 | Steam    |
| 6              | NULL  | 2024-12-21 | 0.0                 | Xbox     |
| 7              | NULL  | 2024-12-22 | 0.0                 | Other    |
| 8              | NULL  | 2024-12-22 | 0.0                 | PSN Free |
| 4              | NULL  | 2024-12-22 | 0.0                 | PSN Paid |
| 7              | NULL  | 2024-12-22 | 0.0                 | Steam    |
| 5              | NULL  | 2024-12-22 | 0.0                 | Xbox     |
| 6              | NULL  | 2024-12-23 | 0.0                 | Other    |
| 8              | NULL  | 2024-12-23 | 0.0                 | PSN Free |
| 3              | NULL  | 2024-12-23 | 0.0                 | PSN Paid |
| 9              | NULL  | 2024-12-23 | 0.0                 | Steam    |
| 9              | NULL  | 2024-12-23 | 0.0                 | Xbox     |
| 4              | NULL  | 2024-12-24 | 0.0                 | Other    |
| 7              | NULL  | 2024-12-24 | 0.0                 | PSN Free |
| 4              | NULL  | 2024-12-24 | 0.0                 | PSN Paid |
| 11             | NULL  | 2024-12-24 | 0.0                 | Steam    |
| 6              | NULL  | 2024-12-24 | 0.0                 | Xbox     |
| 5              | NULL  | 2024-12-25 | 0.0                 | Other    |
| 5              | NULL  | 2024-12-25 | 0.0                 | PSN Free |
| 5              | NULL  | 2024-12-25 | 0.0                 | PSN Paid |
| 8              | NULL  | 2024-12-25 | 0.0                 | Steam    |
| 4              | NULL  | 2024-12-25 | 0.0                 | Xbox     |
| 5              | NULL  | 2024-12-26 | 0.0                 | Other    |
| 5              | NULL  | 2024-12-26 | 0.0                 | PSN Free |
| 4              | NULL  | 2024-12-26 | 0.0                 | PSN Paid |
| 10             | NULL  | 2024-12-26 | 0.0                 | Steam    |
| 5              | NULL  | 2024-12-26 | 0.0                 | Xbox     |
| 6              | NULL  | 2024-12-27 | 0.0                 | Other    |
| 7              | NULL  | 2024-12-27 | 0.0                 | PSN Free |
| 6              | NULL  | 2024-12-27 | 0.0                 | PSN Paid |
| 7              | NULL  | 2024-12-27 | 0.0                 | Steam    |
| 7              | NULL  | 2024-12-27 | 0.0                 | Xbox     |
| 4              | NULL  | 2024-12-28 | 0.0                 | Other    |
| 7              | NULL  | 2024-12-28 | 0.0                 | PSN Free |
| 5              | NULL  | 2024-12-28 | 0.0                 | PSN Paid |
| 11             | NULL  | 2024-12-28 | 0.0                 | Steam    |
| 6              | NULL  | 2024-12-28 | 0.0                 | Xbox     |
| 5              | NULL  | 2024-12-29 | 0.0                 | Other    |
| 7              | NULL  | 2024-12-29 | 0.0                 | PSN Free |
| 6              | 29.99 | 2024-12-29 | 0.16666666666666666 | PSN Paid |
| 5              | NULL  | 2024-12-29 | 0.0                 | Steam    |
| 5              | NULL  | 2024-12-29 | 0.0                 | Xbox     |
| 6              | NULL  | 2024-12-30 | 0.0                 | Other    |
| 8              | NULL  | 2024-12-30 | 0.0                 | PSN Free |
| 6              | NULL  | 2024-12-30 | 0.0                 | PSN Paid |
| 7              | NULL  | 2024-12-30 | 0.0                 | Steam    |
| 6              | NULL  | 2024-12-30 | 0.0                 | Xbox     |
| 5              | NULL  | 2024-12-31 | 0.0                 | Other    |
| 5              | NULL  | 2024-12-31 | 0.0                 | PSN Free |
| 5              | NULL  | 2024-12-31 | 0.0                 | PSN Paid |
| 6              | NULL  | 2024-12-31 | 0.0                 | Steam    |
| 7              | NULL  | 2024-12-31 | 0.0                 | Xbox     |

---

## Q25

**Question:** How do player engagement and monetization metrics (including active players, payer rates, and ARPPU by tier) compare across different game events from PayDay Crossover (2024-10-30 to 2024-11-05) and Winter Tales 2024 (2024/12/10-2025/01/02) across platforms (PSN Free, PSN Paid, Xbox, Steam, Other)? Output one row per event per platform, aggregated over each event period. PSN Free / PSN Paid is evaluated at each event's own end date, while payer tiers and revenue are computed within the same event window and attached back to event-active platforms.

```sql
WITH events AS (
  SELECT 'PayDay Crossover 2024' AS event_name, DATE '2024-10-30' AS ev_start, DATE '2024-11-05' AS ev_end UNION ALL
  SELECT 'Winter Tales 2024', DATE '2024-12-10', DATE '2025-01-02'
),
psn_free_users AS (
  SELECT
    userId AS openid,
    GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate))) AS psn_free_start_date
  FROM `lufeng-demo.tencent_game.dl2_ps_plus_players`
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
  JOIN `lufeng-demo.tencent_game.dwd_dl2_player_active_d` a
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
  JOIN `lufeng-demo.tencent_game.ods_dl2_igc_d` ig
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

**Result:**

| active_users | arppu  | event_name            | pay_rate            | platform | tier1_payers | tier2_payers | tier3_payers | tier4_payers | total_revenue |
| ------------ | ------ | --------------------- | ------------------- | -------- | ------------ | ------------ | ------------ | ------------ | ------------- |
| 5            | 19.99  | PayDay Crossover 2024 | 0.2                 | Other    | 0            | 1            | 0            | 0            | 19.99         |
| 11           | NULL   | PayDay Crossover 2024 | 0.0                 | PSN Paid | 0            | 0            | 0            | 0            | 0.0           |
| 11           | NULL   | PayDay Crossover 2024 | 0.0                 | Steam    | 0            | 0            | 0            | 0            | 0.0           |
| 8            | NULL   | PayDay Crossover 2024 | 0.0                 | Xbox     | 0            | 0            | 0            | 0            | 0.0           |
| 8            | NULL   | Winter Tales 2024     | 0.0                 | Other    | 0            | 0            | 0            | 0            | 0.0           |
| 10           | NULL   | Winter Tales 2024     | 0.0                 | PSN Free | 0            | 0            | 0            | 0            | 0.0           |
| 8            | 34.98  | Winter Tales 2024     | 0.125               | PSN Paid | 0            | 0            | 1            | 0            | 34.98         |
| 14           | 14.985 | Winter Tales 2024     | 0.14285714285714285 | Steam    | 1            | 0            | 1            | 0            | 29.97         |
| 10           | NULL   | Winter Tales 2024     | 0.0                 | Xbox     | 0            | 0            | 0            | 0            | 0.0           |

---

## Q26

**Question:** What are the player engagement and monetization metrics for DL2 players active during the non-event period from November 21 to December 9, 2024 (19 days)? Output two columns: `period_stats` in the first column and `Non-event period (2024/11/21-2024/12/09, 19 days)` in the second column. The first column should list the metric item names. Include activity-layer metrics, 30-day DLP-tier metrics, and their related ratios, payer counts, pay rates, and ARPPU.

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
  FROM `lufeng-demo.tencent_game.dwm_dl2_full_register_and_active_d_nologinchannel`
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
  FROM `lufeng-demo.tencent_game.dl2_ps_plus_players`
  GROUP BY 1
),
dlp_30d AS (
  SELECT
    user AS s_user,
    SUM(topup_usd) AS f_topup_usd_30d
  FROM `lufeng-demo.tencent_game.ods_dl2_igc_d`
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
  FROM `lufeng-demo.tencent_game.ods_dl2_igc_d`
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

**Result:**

| non_event_period     | period_stats               |
| -------------------- | -------------------------- |
| 47.0                 | active_players             |
| 5.0                  | new_register_players       |
| 9.0                  | free_players               |
| 2.0                  | new_players                |
| 12.0                 | regular_players            |
| 24.0                 | core_players               |
| 40.0                 | no_topup_players           |
| 2.0                  | tier1_players              |
| 1.0                  | tier2_players              |
| 3.0                  | tier3_players              |
| 1.0                  | tier4_players              |
| 0.10638297872340426  | new_register_players_ratio |
| 0.19148936170212766  | free_players_ratio         |
| 0.0425531914893617   | new_players_ratio          |
| 0.2553191489361702   | regular_players_ratio      |
| 0.5106382978723404   | core_players_ratio         |
| 0.851063829787234    | no_topup_players_ratio     |
| 0.0425531914893617   | tier1_players_ratio        |
| 0.02127659574468085  | tier2_players_ratio        |
| 0.06382978723404255  | tier3_players_ratio        |
| 0.02127659574468085  | tier4_players_ratio        |
| 6.0                  | active_payers              |
| 0.0                  | new_register_payers        |
| 0.0                  | free_payers                |
| 0.0                  | new_payers                 |
| 0.0                  | regular_payers             |
| 6.0                  | core_payers                |
| 1.0                  | tier1_payers               |
| 1.0                  | tier2_payers               |
| 3.0                  | tier3_payers               |
| 1.0                  | tier4_payers               |
| 0.0                  | new_register_payers_ratio  |
| 0.0                  | free_payers_ratio          |
| 0.0                  | new_payers_ratio           |
| 0.0                  | regular_payers_ratio       |
| 1.0                  | core_payers_ratio          |
| 151.94               | active_usd                 |
| 0.0                  | new_register_usd           |
| 0.0                  | free_usd                   |
| 0.0                  | new_usd                    |
| 0.0                  | regular_usd                |
| 151.94               | core_usd                   |
| 1.99                 | tier1_usd                  |
| 9.99                 | tier2_usd                  |
| 109.97               | tier3_usd                  |
| 29.99                | tier4_usd                  |
| 0.0                  | new_register_usd_ratio     |
| 0.0                  | free_usd_ratio             |
| 0.0                  | new_usd_ratio              |
| 0.0                  | regular_usd_ratio          |
| 1.0                  | core_usd_ratio             |
| 0.013097275240226405 | tier1_usd_ratio            |
| 0.06574963801500593  | tier2_usd_ratio            |
| 0.7237725417928129   | tier3_usd_ratio            |
| 0.1973805449519547   | tier4_usd_ratio            |
| 0.1276595744680851   | pay_rate                   |
| 0.0                  | new_register_pay_rate      |
| 0.0                  | free_pay_rate              |
| 0.0                  | new_pay_rate               |
| 0.0                  | regular_pay_rate           |
| 0.25                 | core_pay_rate              |
| 0.5                  | tier1_pay_rate             |
| 1.0                  | tier2_pay_rate             |
| 1.0                  | tier3_pay_rate             |
| 1.0                  | tier4_pay_rate             |
| 25.323333333333334   | active_arppu               |
| NULL                 | new_register_arppu         |
| NULL                 | free_arppu                 |
| NULL                 | new_arppu                  |
| NULL                 | regular_arppu              |
| 25.323333333333334   | core_arppu                 |
| 1.99                 | tier1_arppu                |
| 9.99                 | tier2_arppu                |
| 36.656666666666666   | tier3_arppu                |
| 29.99                | tier4_arppu                |

---

## Q27

**Question:** How many unique users and total online time (in minutes) did each player segment (recent registrants, regular existing players, winbackA, winbackB, winbackC) spend by platform (Xbox, Steam, PSN Free, PSN Paid) during the Winter Tales 2024 event from December 10, 2024 to January 2, 2025? Segment assignment is based on each player's activity history before the event start. Output one row per date per segment per platform.

```sql
WITH params AS (
  SELECT
    DATE '2024-12-10' AS start_date,
    DATE '2025-01-02' AS end_date
),
date_spine AS (
  SELECT d AS activity_date
  FROM params, UNNEST(GENERATE_DATE_ARRAY(params.start_date, params.end_date)) AS d
),
segments AS (
  SELECT s FROM UNNEST(['recent registrants','regular existing players','winbackA','winbackB','winbackC']) AS s
),
platforms AS (
  SELECT p FROM UNNEST(['PSN Free','PSN Paid','Xbox','Steam']) AS p
),
active_user AS (
  SELECT
    openid,
    dtstatdate,
    os,
    online_time
  FROM `lufeng-demo.tencent_game.dwd_dl2_player_active_d`
  CROSS JOIN params p
  WHERE dtstatdate BETWEEN p.start_date AND p.end_date
    AND os != 255
  GROUP BY 1, 2, 3, 4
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
    FROM `lufeng-demo.tencent_game.dwm_dl2_full_register_and_active_d_nologinchannel`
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
  FROM `lufeng-demo.tencent_game.dl2_ps_plus_players`
  GROUP BY 1
),
labeled_activity AS (
  SELECT
    a.dtstatdate AS activity_date,
    COALESCE(d.segment, 'others') AS segment,
    CASE
      WHEN a.os IN (11, 12) AND pfu.psn_free_start_date <= a.dtstatdate THEN 'PSN Free'
      WHEN a.os IN (11, 12) THEN 'PSN Paid'
      WHEN a.os IN (2, 21) THEN 'Xbox'
      WHEN a.os = 5 THEN 'Steam'
      ELSE NULL
    END AS platform,
    a.openid,
    a.online_time / 60.0 AS online_time_min
  FROM active_user a
  LEFT JOIN dwm_profile d
    ON a.openid = d.openid
  LEFT JOIN psn_free_users pfu
    ON a.openid = pfu.openid
),
agg AS (
  SELECT
    activity_date,
    segment,
    platform,
    COUNT(DISTINCT openid) AS unique_users,
    ROUND(SUM(online_time_min), 2) AS total_online_time_min
  FROM labeled_activity
  WHERE segment IN ('recent registrants', 'regular existing players', 'winbackA', 'winbackB', 'winbackC')
    AND platform IS NOT NULL
  GROUP BY 1, 2, 3
)
SELECT
  ds.activity_date,
  seg.s AS segment,
  plat.p AS platform,
  COALESCE(a.unique_users, 0) AS unique_users,
  COALESCE(a.total_online_time_min, 0) AS total_online_time_min
FROM date_spine ds
CROSS JOIN segments seg
CROSS JOIN platforms plat
LEFT JOIN agg a
  ON ds.activity_date = a.activity_date
  AND seg.s = a.segment
  AND plat.p = a.platform
ORDER BY ds.activity_date,
  CASE seg.s
    WHEN 'recent registrants' THEN 1
    WHEN 'regular existing players' THEN 2
    WHEN 'winbackA' THEN 3
    WHEN 'winbackB' THEN 4
    WHEN 'winbackC' THEN 5
  END,
  CASE plat.p
    WHEN 'PSN Free' THEN 1
    WHEN 'PSN Paid' THEN 2
    WHEN 'Xbox' THEN 3
    WHEN 'Steam' THEN 4
  END
```

**Result:**

| activity_date | segment | platform | unique_users | total_online_time_min |
| --- | --- | --- | --- | --- |
| 2024-12-10 | recent registrants | PSN Free | 0 | 0.0 |
| 2024-12-10 | recent registrants | PSN Paid | 1 | 143.0 |
| 2024-12-10 | recent registrants | Xbox | 0 | 0.0 |
| 2024-12-10 | recent registrants | Steam | 1 | 148.75 |
| 2024-12-10 | regular existing players | PSN Free | 6 | 1652.52 |
| 2024-12-10 | regular existing players | PSN Paid | 4 | 824.78 |
| 2024-12-10 | regular existing players | Xbox | 4 | 758.02 |
| 2024-12-10 | regular existing players | Steam | 9 | 1589.8 |
| 2024-12-10 | winbackA | PSN Free | 0 | 0.0 |
| 2024-12-10 | winbackA | PSN Paid | 0 | 0.0 |
| 2024-12-10 | winbackA | Xbox | 0 | 0.0 |
| 2024-12-10 | winbackA | Steam | 0 | 0.0 |
| 2024-12-10 | winbackB | PSN Free | 0 | 0.0 |
| 2024-12-10 | winbackB | PSN Paid | 0 | 0.0 |
| 2024-12-10 | winbackB | Xbox | 0 | 0.0 |
| 2024-12-10 | winbackB | Steam | 0 | 0.0 |
| 2024-12-10 | winbackC | PSN Free | 0 | 0.0 |
| 2024-12-10 | winbackC | PSN Paid | 0 | 0.0 |
| 2024-12-10 | winbackC | Xbox | 0 | 0.0 |
| 2024-12-10 | winbackC | Steam | 0 | 0.0 |
| 2024-12-11 | recent registrants | PSN Free | 1 | 157.82 |
| 2024-12-11 | recent registrants | PSN Paid | 0 | 0.0 |
| 2024-12-11 | recent registrants | Xbox | 1 | 30.32 |
| 2024-12-11 | recent registrants | Steam | 1 | 221.55 |
| 2024-12-11 | regular existing players | PSN Free | 6 | 1297.18 |
| 2024-12-11 | regular existing players | PSN Paid | 6 | 426.52 |
| 2024-12-11 | regular existing players | Xbox | 5 | 906.88 |
| 2024-12-11 | regular existing players | Steam | 7 | 1765.37 |
| 2024-12-11 | winbackA | PSN Free | 0 | 0.0 |
| 2024-12-11 | winbackA | PSN Paid | 0 | 0.0 |
| 2024-12-11 | winbackA | Xbox | 0 | 0.0 |
| 2024-12-11 | winbackA | Steam | 0 | 0.0 |
| 2024-12-11 | winbackB | PSN Free | 0 | 0.0 |
| 2024-12-11 | winbackB | PSN Paid | 0 | 0.0 |
| 2024-12-11 | winbackB | Xbox | 0 | 0.0 |
| 2024-12-11 | winbackB | Steam | 0 | 0.0 |
| 2024-12-11 | winbackC | PSN Free | 0 | 0.0 |
| 2024-12-11 | winbackC | PSN Paid | 0 | 0.0 |
| 2024-12-11 | winbackC | Xbox | 0 | 0.0 |
| 2024-12-11 | winbackC | Steam | 0 | 0.0 |
| 2024-12-12 | recent registrants | PSN Free | 1 | 209.55 |
| 2024-12-12 | recent registrants | PSN Paid | 1 | 118.57 |
| 2024-12-12 | recent registrants | Xbox | 1 | 159.85 |
| 2024-12-12 | recent registrants | Steam | 0 | 0.0 |
| 2024-12-12 | regular existing players | PSN Free | 4 | 829.48 |
| 2024-12-12 | regular existing players | PSN Paid | 6 | 817.55 |
| 2024-12-12 | regular existing players | Xbox | 7 | 1311.2 |
| 2024-12-12 | regular existing players | Steam | 4 | 910.62 |
| 2024-12-12 | winbackA | PSN Free | 0 | 0.0 |
| 2024-12-12 | winbackA | PSN Paid | 0 | 0.0 |
| 2024-12-12 | winbackA | Xbox | 0 | 0.0 |
| 2024-12-12 | winbackA | Steam | 0 | 0.0 |
| 2024-12-12 | winbackB | PSN Free | 0 | 0.0 |
| 2024-12-12 | winbackB | PSN Paid | 0 | 0.0 |
| 2024-12-12 | winbackB | Xbox | 0 | 0.0 |
| 2024-12-12 | winbackB | Steam | 0 | 0.0 |
| 2024-12-12 | winbackC | PSN Free | 0 | 0.0 |
| 2024-12-12 | winbackC | PSN Paid | 0 | 0.0 |
| 2024-12-12 | winbackC | Xbox | 0 | 0.0 |
| 2024-12-12 | winbackC | Steam | 0 | 0.0 |
| 2024-12-13 | recent registrants | PSN Free | 1 | 81.57 |
| 2024-12-13 | recent registrants | PSN Paid | 1 | 19.45 |
| 2024-12-13 | recent registrants | Xbox | 1 | 120.5 |
| 2024-12-13 | recent registrants | Steam | 0 | 0.0 |
| 2024-12-13 | regular existing players | PSN Free | 5 | 1035.65 |
| 2024-12-13 | regular existing players | PSN Paid | 4 | 1107.1 |
| 2024-12-13 | regular existing players | Xbox | 6 | 913.95 |
| 2024-12-13 | regular existing players | Steam | 8 | 1098.13 |
| 2024-12-13 | winbackA | PSN Free | 0 | 0.0 |
| 2024-12-13 | winbackA | PSN Paid | 0 | 0.0 |
| 2024-12-13 | winbackA | Xbox | 0 | 0.0 |
| 2024-12-13 | winbackA | Steam | 0 | 0.0 |
| 2024-12-13 | winbackB | PSN Free | 0 | 0.0 |
| 2024-12-13 | winbackB | PSN Paid | 0 | 0.0 |
| 2024-12-13 | winbackB | Xbox | 0 | 0.0 |
| 2024-12-13 | winbackB | Steam | 0 | 0.0 |
| 2024-12-13 | winbackC | PSN Free | 0 | 0.0 |
| 2024-12-13 | winbackC | PSN Paid | 0 | 0.0 |
| 2024-12-13 | winbackC | Xbox | 0 | 0.0 |
| 2024-12-13 | winbackC | Steam | 0 | 0.0 |
| 2024-12-14 | recent registrants | PSN Free | 1 | 146.28 |
| 2024-12-14 | recent registrants | PSN Paid | 1 | 77.32 |
| 2024-12-14 | recent registrants | Xbox | 0 | 0.0 |
| 2024-12-14 | recent registrants | Steam | 1 | 168.08 |
| 2024-12-14 | regular existing players | PSN Free | 8 | 1102.33 |
| 2024-12-14 | regular existing players | PSN Paid | 6 | 916.93 |
| 2024-12-14 | regular existing players | Xbox | 5 | 925.77 |
| 2024-12-14 | regular existing players | Steam | 9 | 1045.85 |
| 2024-12-14 | winbackA | PSN Free | 0 | 0.0 |
| 2024-12-14 | winbackA | PSN Paid | 0 | 0.0 |
| 2024-12-14 | winbackA | Xbox | 0 | 0.0 |
| 2024-12-14 | winbackA | Steam | 0 | 0.0 |
| 2024-12-14 | winbackB | PSN Free | 0 | 0.0 |
| 2024-12-14 | winbackB | PSN Paid | 0 | 0.0 |
| 2024-12-14 | winbackB | Xbox | 0 | 0.0 |
| 2024-12-14 | winbackB | Steam | 0 | 0.0 |
| 2024-12-14 | winbackC | PSN Free | 0 | 0.0 |
| 2024-12-14 | winbackC | PSN Paid | 0 | 0.0 |
| 2024-12-14 | winbackC | Xbox | 0 | 0.0 |
| 2024-12-14 | winbackC | Steam | 0 | 0.0 |
| 2024-12-15 | recent registrants | PSN Free | 1 | 64.3 |
| 2024-12-15 | recent registrants | PSN Paid | 1 | 166.88 |
| 2024-12-15 | recent registrants | Xbox | 1 | 139.87 |
| 2024-12-15 | recent registrants | Steam | 1 | 128.42 |
| 2024-12-15 | regular existing players | PSN Free | 4 | 588.2 |
| 2024-12-15 | regular existing players | PSN Paid | 2 | 459.4 |
| 2024-12-15 | regular existing players | Xbox | 7 | 794.72 |
| 2024-12-15 | regular existing players | Steam | 11 | 2119.88 |
| 2024-12-15 | winbackA | PSN Free | 0 | 0.0 |
| 2024-12-15 | winbackA | PSN Paid | 0 | 0.0 |
| 2024-12-15 | winbackA | Xbox | 0 | 0.0 |
| 2024-12-15 | winbackA | Steam | 0 | 0.0 |
| 2024-12-15 | winbackB | PSN Free | 0 | 0.0 |
| 2024-12-15 | winbackB | PSN Paid | 0 | 0.0 |
| 2024-12-15 | winbackB | Xbox | 0 | 0.0 |
| 2024-12-15 | winbackB | Steam | 0 | 0.0 |
| 2024-12-15 | winbackC | PSN Free | 0 | 0.0 |
| 2024-12-15 | winbackC | PSN Paid | 0 | 0.0 |
| 2024-12-15 | winbackC | Xbox | 0 | 0.0 |
| 2024-12-15 | winbackC | Steam | 0 | 0.0 |
| 2024-12-16 | recent registrants | PSN Free | 0 | 0.0 |
| 2024-12-16 | recent registrants | PSN Paid | 1 | 94.37 |
| 2024-12-16 | recent registrants | Xbox | 0 | 0.0 |
| 2024-12-16 | recent registrants | Steam | 1 | 186.08 |
| 2024-12-16 | regular existing players | PSN Free | 6 | 1205.18 |
| 2024-12-16 | regular existing players | PSN Paid | 4 | 1000.22 |
| 2024-12-16 | regular existing players | Xbox | 4 | 1007.85 |
| 2024-12-16 | regular existing players | Steam | 10 | 1751.33 |
| 2024-12-16 | winbackA | PSN Free | 0 | 0.0 |
| 2024-12-16 | winbackA | PSN Paid | 0 | 0.0 |
| 2024-12-16 | winbackA | Xbox | 0 | 0.0 |
| 2024-12-16 | winbackA | Steam | 0 | 0.0 |
| 2024-12-16 | winbackB | PSN Free | 0 | 0.0 |
| 2024-12-16 | winbackB | PSN Paid | 0 | 0.0 |
| 2024-12-16 | winbackB | Xbox | 0 | 0.0 |
| 2024-12-16 | winbackB | Steam | 0 | 0.0 |
| 2024-12-16 | winbackC | PSN Free | 0 | 0.0 |
| 2024-12-16 | winbackC | PSN Paid | 0 | 0.0 |
| 2024-12-16 | winbackC | Xbox | 0 | 0.0 |
| 2024-12-16 | winbackC | Steam | 0 | 0.0 |
| 2024-12-17 | recent registrants | PSN Free | 0 | 0.0 |
| 2024-12-17 | recent registrants | PSN Paid | 1 | 44.43 |
| 2024-12-17 | recent registrants | Xbox | 1 | 223.27 |
| 2024-12-17 | recent registrants | Steam | 1 | 99.22 |
| 2024-12-17 | regular existing players | PSN Free | 6 | 1391.72 |
| 2024-12-17 | regular existing players | PSN Paid | 5 | 496.12 |
| 2024-12-17 | regular existing players | Xbox | 5 | 663.82 |
| 2024-12-17 | regular existing players | Steam | 9 | 1781.8 |
| 2024-12-17 | winbackA | PSN Free | 0 | 0.0 |
| 2024-12-17 | winbackA | PSN Paid | 0 | 0.0 |
| 2024-12-17 | winbackA | Xbox | 0 | 0.0 |
| 2024-12-17 | winbackA | Steam | 0 | 0.0 |
| 2024-12-17 | winbackB | PSN Free | 0 | 0.0 |
| 2024-12-17 | winbackB | PSN Paid | 0 | 0.0 |
| 2024-12-17 | winbackB | Xbox | 0 | 0.0 |
| 2024-12-17 | winbackB | Steam | 0 | 0.0 |
| 2024-12-17 | winbackC | PSN Free | 0 | 0.0 |
| 2024-12-17 | winbackC | PSN Paid | 0 | 0.0 |
| 2024-12-17 | winbackC | Xbox | 0 | 0.0 |
| 2024-12-17 | winbackC | Steam | 0 | 0.0 |
| 2024-12-18 | recent registrants | PSN Free | 1 | 177.72 |
| 2024-12-18 | recent registrants | PSN Paid | 1 | 235.58 |
| 2024-12-18 | recent registrants | Xbox | 1 | 106.53 |
| 2024-12-18 | recent registrants | Steam | 0 | 0.0 |
| 2024-12-18 | regular existing players | PSN Free | 7 | 1334.47 |
| 2024-12-18 | regular existing players | PSN Paid | 4 | 834.42 |
| 2024-12-18 | regular existing players | Xbox | 7 | 1242.23 |
| 2024-12-18 | regular existing players | Steam | 7 | 1131.92 |
| 2024-12-18 | winbackA | PSN Free | 0 | 0.0 |
| 2024-12-18 | winbackA | PSN Paid | 0 | 0.0 |
| 2024-12-18 | winbackA | Xbox | 0 | 0.0 |
| 2024-12-18 | winbackA | Steam | 0 | 0.0 |
| 2024-12-18 | winbackB | PSN Free | 0 | 0.0 |
| 2024-12-18 | winbackB | PSN Paid | 0 | 0.0 |
| 2024-12-18 | winbackB | Xbox | 0 | 0.0 |
| 2024-12-18 | winbackB | Steam | 0 | 0.0 |
| 2024-12-18 | winbackC | PSN Free | 0 | 0.0 |
| 2024-12-18 | winbackC | PSN Paid | 0 | 0.0 |
| 2024-12-18 | winbackC | Xbox | 0 | 0.0 |
| 2024-12-18 | winbackC | Steam | 0 | 0.0 |
| 2024-12-19 | recent registrants | PSN Free | 2 | 174.02 |
| 2024-12-19 | recent registrants | PSN Paid | 1 | 149.9 |
| 2024-12-19 | recent registrants | Xbox | 1 | 133.67 |
| 2024-12-19 | recent registrants | Steam | 1 | 17.83 |
| 2024-12-19 | regular existing players | PSN Free | 7 | 1418.38 |
| 2024-12-19 | regular existing players | PSN Paid | 3 | 715.95 |
| 2024-12-19 | regular existing players | Xbox | 4 | 1082.22 |
| 2024-12-19 | regular existing players | Steam | 9 | 1401.12 |
| 2024-12-19 | winbackA | PSN Free | 0 | 0.0 |
| 2024-12-19 | winbackA | PSN Paid | 0 | 0.0 |
| 2024-12-19 | winbackA | Xbox | 0 | 0.0 |
| 2024-12-19 | winbackA | Steam | 0 | 0.0 |
| 2024-12-19 | winbackB | PSN Free | 0 | 0.0 |
| 2024-12-19 | winbackB | PSN Paid | 0 | 0.0 |
| 2024-12-19 | winbackB | Xbox | 0 | 0.0 |
| 2024-12-19 | winbackB | Steam | 0 | 0.0 |
| 2024-12-19 | winbackC | PSN Free | 0 | 0.0 |
| 2024-12-19 | winbackC | PSN Paid | 0 | 0.0 |
| 2024-12-19 | winbackC | Xbox | 0 | 0.0 |
| 2024-12-19 | winbackC | Steam | 0 | 0.0 |
| 2024-12-20 | recent registrants | PSN Free | 1 | 111.8 |
| 2024-12-20 | recent registrants | PSN Paid | 1 | 129.0 |
| 2024-12-20 | recent registrants | Xbox | 1 | 108.9 |
| 2024-12-20 | recent registrants | Steam | 1 | 79.52 |
| 2024-12-20 | regular existing players | PSN Free | 4 | 449.17 |
| 2024-12-20 | regular existing players | PSN Paid | 4 | 743.23 |
| 2024-12-20 | regular existing players | Xbox | 6 | 1550.23 |
| 2024-12-20 | regular existing players | Steam | 10 | 1908.42 |
| 2024-12-20 | winbackA | PSN Free | 0 | 0.0 |
| 2024-12-20 | winbackA | PSN Paid | 0 | 0.0 |
| 2024-12-20 | winbackA | Xbox | 0 | 0.0 |
| 2024-12-20 | winbackA | Steam | 0 | 0.0 |
| 2024-12-20 | winbackB | PSN Free | 0 | 0.0 |
| 2024-12-20 | winbackB | PSN Paid | 0 | 0.0 |
| 2024-12-20 | winbackB | Xbox | 0 | 0.0 |
| 2024-12-20 | winbackB | Steam | 0 | 0.0 |
| 2024-12-20 | winbackC | PSN Free | 0 | 0.0 |
| 2024-12-20 | winbackC | PSN Paid | 0 | 0.0 |
| 2024-12-20 | winbackC | Xbox | 0 | 0.0 |
| 2024-12-20 | winbackC | Steam | 0 | 0.0 |
| 2024-12-21 | recent registrants | PSN Free | 1 | 58.45 |
| 2024-12-21 | recent registrants | PSN Paid | 0 | 0.0 |
| 2024-12-21 | recent registrants | Xbox | 1 | 85.52 |
| 2024-12-21 | recent registrants | Steam | 1 | 83.2 |
| 2024-12-21 | regular existing players | PSN Free | 5 | 1149.62 |
| 2024-12-21 | regular existing players | PSN Paid | 3 | 392.85 |
| 2024-12-21 | regular existing players | Xbox | 5 | 740.07 |
| 2024-12-21 | regular existing players | Steam | 7 | 1280.17 |
| 2024-12-21 | winbackA | PSN Free | 0 | 0.0 |
| 2024-12-21 | winbackA | PSN Paid | 0 | 0.0 |
| 2024-12-21 | winbackA | Xbox | 0 | 0.0 |
| 2024-12-21 | winbackA | Steam | 0 | 0.0 |
| 2024-12-21 | winbackB | PSN Free | 0 | 0.0 |
| 2024-12-21 | winbackB | PSN Paid | 0 | 0.0 |
| 2024-12-21 | winbackB | Xbox | 0 | 0.0 |
| 2024-12-21 | winbackB | Steam | 0 | 0.0 |
| 2024-12-21 | winbackC | PSN Free | 0 | 0.0 |
| 2024-12-21 | winbackC | PSN Paid | 0 | 0.0 |
| 2024-12-21 | winbackC | Xbox | 0 | 0.0 |
| 2024-12-21 | winbackC | Steam | 0 | 0.0 |
| 2024-12-22 | recent registrants | PSN Free | 2 | 112.75 |
| 2024-12-22 | recent registrants | PSN Paid | 1 | 199.42 |
| 2024-12-22 | recent registrants | Xbox | 1 | 123.03 |
| 2024-12-22 | recent registrants | Steam | 0 | 0.0 |
| 2024-12-22 | regular existing players | PSN Free | 6 | 909.63 |
| 2024-12-22 | regular existing players | PSN Paid | 3 | 356.57 |
| 2024-12-22 | regular existing players | Xbox | 4 | 690.22 |
| 2024-12-22 | regular existing players | Steam | 7 | 1063.7 |
| 2024-12-22 | winbackA | PSN Free | 0 | 0.0 |
| 2024-12-22 | winbackA | PSN Paid | 0 | 0.0 |
| 2024-12-22 | winbackA | Xbox | 0 | 0.0 |
| 2024-12-22 | winbackA | Steam | 0 | 0.0 |
| 2024-12-22 | winbackB | PSN Free | 0 | 0.0 |
| 2024-12-22 | winbackB | PSN Paid | 0 | 0.0 |
| 2024-12-22 | winbackB | Xbox | 0 | 0.0 |
| 2024-12-22 | winbackB | Steam | 0 | 0.0 |
| 2024-12-22 | winbackC | PSN Free | 0 | 0.0 |
| 2024-12-22 | winbackC | PSN Paid | 0 | 0.0 |
| 2024-12-22 | winbackC | Xbox | 0 | 0.0 |
| 2024-12-22 | winbackC | Steam | 0 | 0.0 |
| 2024-12-23 | recent registrants | PSN Free | 2 | 228.43 |
| 2024-12-23 | recent registrants | PSN Paid | 0 | 0.0 |
| 2024-12-23 | recent registrants | Xbox | 1 | 200.55 |
| 2024-12-23 | recent registrants | Steam | 2 | 264.52 |
| 2024-12-23 | regular existing players | PSN Free | 6 | 1182.37 |
| 2024-12-23 | regular existing players | PSN Paid | 3 | 820.0 |
| 2024-12-23 | regular existing players | Xbox | 8 | 1628.28 |
| 2024-12-23 | regular existing players | Steam | 7 | 1235.58 |
| 2024-12-23 | winbackA | PSN Free | 0 | 0.0 |
| 2024-12-23 | winbackA | PSN Paid | 0 | 0.0 |
| 2024-12-23 | winbackA | Xbox | 0 | 0.0 |
| 2024-12-23 | winbackA | Steam | 0 | 0.0 |
| 2024-12-23 | winbackB | PSN Free | 0 | 0.0 |
| 2024-12-23 | winbackB | PSN Paid | 0 | 0.0 |
| 2024-12-23 | winbackB | Xbox | 0 | 0.0 |
| 2024-12-23 | winbackB | Steam | 0 | 0.0 |
| 2024-12-23 | winbackC | PSN Free | 0 | 0.0 |
| 2024-12-23 | winbackC | PSN Paid | 0 | 0.0 |
| 2024-12-23 | winbackC | Xbox | 0 | 0.0 |
| 2024-12-23 | winbackC | Steam | 0 | 0.0 |
| 2024-12-24 | recent registrants | PSN Free | 1 | 184.87 |
| 2024-12-24 | recent registrants | PSN Paid | 0 | 0.0 |
| 2024-12-24 | recent registrants | Xbox | 1 | 95.2 |
| 2024-12-24 | recent registrants | Steam | 2 | 233.85 |
| 2024-12-24 | regular existing players | PSN Free | 6 | 729.93 |
| 2024-12-24 | regular existing players | PSN Paid | 4 | 561.77 |
| 2024-12-24 | regular existing players | Xbox | 5 | 1273.18 |
| 2024-12-24 | regular existing players | Steam | 9 | 1691.92 |
| 2024-12-24 | winbackA | PSN Free | 0 | 0.0 |
| 2024-12-24 | winbackA | PSN Paid | 0 | 0.0 |
| 2024-12-24 | winbackA | Xbox | 0 | 0.0 |
| 2024-12-24 | winbackA | Steam | 0 | 0.0 |
| 2024-12-24 | winbackB | PSN Free | 0 | 0.0 |
| 2024-12-24 | winbackB | PSN Paid | 0 | 0.0 |
| 2024-12-24 | winbackB | Xbox | 0 | 0.0 |
| 2024-12-24 | winbackB | Steam | 0 | 0.0 |
| 2024-12-24 | winbackC | PSN Free | 0 | 0.0 |
| 2024-12-24 | winbackC | PSN Paid | 0 | 0.0 |
| 2024-12-24 | winbackC | Xbox | 0 | 0.0 |
| 2024-12-24 | winbackC | Steam | 0 | 0.0 |
| 2024-12-25 | recent registrants | PSN Free | 1 | 114.17 |
| 2024-12-25 | recent registrants | PSN Paid | 1 | 18.95 |
| 2024-12-25 | recent registrants | Xbox | 0 | 0.0 |
| 2024-12-25 | recent registrants | Steam | 1 | 238.37 |
| 2024-12-25 | regular existing players | PSN Free | 4 | 1018.97 |
| 2024-12-25 | regular existing players | PSN Paid | 4 | 908.02 |
| 2024-12-25 | regular existing players | Xbox | 4 | 649.67 |
| 2024-12-25 | regular existing players | Steam | 7 | 910.42 |
| 2024-12-25 | winbackA | PSN Free | 0 | 0.0 |
| 2024-12-25 | winbackA | PSN Paid | 0 | 0.0 |
| 2024-12-25 | winbackA | Xbox | 0 | 0.0 |
| 2024-12-25 | winbackA | Steam | 0 | 0.0 |
| 2024-12-25 | winbackB | PSN Free | 0 | 0.0 |
| 2024-12-25 | winbackB | PSN Paid | 0 | 0.0 |
| 2024-12-25 | winbackB | Xbox | 0 | 0.0 |
| 2024-12-25 | winbackB | Steam | 0 | 0.0 |
| 2024-12-25 | winbackC | PSN Free | 0 | 0.0 |
| 2024-12-25 | winbackC | PSN Paid | 0 | 0.0 |
| 2024-12-25 | winbackC | Xbox | 0 | 0.0 |
| 2024-12-25 | winbackC | Steam | 0 | 0.0 |
| 2024-12-26 | recent registrants | PSN Free | 1 | 31.03 |
| 2024-12-26 | recent registrants | PSN Paid | 0 | 0.0 |
| 2024-12-26 | recent registrants | Xbox | 1 | 217.13 |
| 2024-12-26 | recent registrants | Steam | 1 | 114.22 |
| 2024-12-26 | regular existing players | PSN Free | 4 | 1186.0 |
| 2024-12-26 | regular existing players | PSN Paid | 4 | 651.87 |
| 2024-12-26 | regular existing players | Xbox | 4 | 992.87 |
| 2024-12-26 | regular existing players | Steam | 9 | 1587.9 |
| 2024-12-26 | winbackA | PSN Free | 0 | 0.0 |
| 2024-12-26 | winbackA | PSN Paid | 0 | 0.0 |
| 2024-12-26 | winbackA | Xbox | 0 | 0.0 |
| 2024-12-26 | winbackA | Steam | 0 | 0.0 |
| 2024-12-26 | winbackB | PSN Free | 0 | 0.0 |
| 2024-12-26 | winbackB | PSN Paid | 0 | 0.0 |
| 2024-12-26 | winbackB | Xbox | 0 | 0.0 |
| 2024-12-26 | winbackB | Steam | 0 | 0.0 |
| 2024-12-26 | winbackC | PSN Free | 0 | 0.0 |
| 2024-12-26 | winbackC | PSN Paid | 0 | 0.0 |
| 2024-12-26 | winbackC | Xbox | 0 | 0.0 |
| 2024-12-26 | winbackC | Steam | 0 | 0.0 |
| 2024-12-27 | recent registrants | PSN Free | 1 | 167.63 |
| 2024-12-27 | recent registrants | PSN Paid | 1 | 27.65 |
| 2024-12-27 | recent registrants | Xbox | 1 | 87.02 |
| 2024-12-27 | recent registrants | Steam | 1 | 164.37 |
| 2024-12-27 | regular existing players | PSN Free | 6 | 1001.05 |
| 2024-12-27 | regular existing players | PSN Paid | 5 | 1140.38 |
| 2024-12-27 | regular existing players | Xbox | 6 | 1099.7 |
| 2024-12-27 | regular existing players | Steam | 6 | 1021.98 |
| 2024-12-27 | winbackA | PSN Free | 0 | 0.0 |
| 2024-12-27 | winbackA | PSN Paid | 0 | 0.0 |
| 2024-12-27 | winbackA | Xbox | 0 | 0.0 |
| 2024-12-27 | winbackA | Steam | 0 | 0.0 |
| 2024-12-27 | winbackB | PSN Free | 0 | 0.0 |
| 2024-12-27 | winbackB | PSN Paid | 0 | 0.0 |
| 2024-12-27 | winbackB | Xbox | 0 | 0.0 |
| 2024-12-27 | winbackB | Steam | 0 | 0.0 |
| 2024-12-27 | winbackC | PSN Free | 0 | 0.0 |
| 2024-12-27 | winbackC | PSN Paid | 0 | 0.0 |
| 2024-12-27 | winbackC | Xbox | 0 | 0.0 |
| 2024-12-27 | winbackC | Steam | 0 | 0.0 |
| 2024-12-28 | recent registrants | PSN Free | 1 | 167.07 |
| 2024-12-28 | recent registrants | PSN Paid | 0 | 0.0 |
| 2024-12-28 | recent registrants | Xbox | 1 | 98.57 |
| 2024-12-28 | recent registrants | Steam | 1 | 143.07 |
| 2024-12-28 | regular existing players | PSN Free | 6 | 1171.75 |
| 2024-12-28 | regular existing players | PSN Paid | 5 | 1041.33 |
| 2024-12-28 | regular existing players | Xbox | 5 | 1022.35 |
| 2024-12-28 | regular existing players | Steam | 10 | 1990.4 |
| 2024-12-28 | winbackA | PSN Free | 0 | 0.0 |
| 2024-12-28 | winbackA | PSN Paid | 0 | 0.0 |
| 2024-12-28 | winbackA | Xbox | 0 | 0.0 |
| 2024-12-28 | winbackA | Steam | 0 | 0.0 |
| 2024-12-28 | winbackB | PSN Free | 0 | 0.0 |
| 2024-12-28 | winbackB | PSN Paid | 0 | 0.0 |
| 2024-12-28 | winbackB | Xbox | 0 | 0.0 |
| 2024-12-28 | winbackB | Steam | 0 | 0.0 |
| 2024-12-28 | winbackC | PSN Free | 0 | 0.0 |
| 2024-12-28 | winbackC | PSN Paid | 0 | 0.0 |
| 2024-12-28 | winbackC | Xbox | 0 | 0.0 |
| 2024-12-28 | winbackC | Steam | 0 | 0.0 |
| 2024-12-29 | recent registrants | PSN Free | 2 | 186.33 |
| 2024-12-29 | recent registrants | PSN Paid | 1 | 201.57 |
| 2024-12-29 | recent registrants | Xbox | 0 | 0.0 |
| 2024-12-29 | recent registrants | Steam | 1 | 48.88 |
| 2024-12-29 | regular existing players | PSN Free | 5 | 1230.97 |
| 2024-12-29 | regular existing players | PSN Paid | 5 | 462.0 |
| 2024-12-29 | regular existing players | Xbox | 5 | 970.15 |
| 2024-12-29 | regular existing players | Steam | 4 | 892.6 |
| 2024-12-29 | winbackA | PSN Free | 0 | 0.0 |
| 2024-12-29 | winbackA | PSN Paid | 0 | 0.0 |
| 2024-12-29 | winbackA | Xbox | 0 | 0.0 |
| 2024-12-29 | winbackA | Steam | 0 | 0.0 |
| 2024-12-29 | winbackB | PSN Free | 0 | 0.0 |
| 2024-12-29 | winbackB | PSN Paid | 0 | 0.0 |
| 2024-12-29 | winbackB | Xbox | 0 | 0.0 |
| 2024-12-29 | winbackB | Steam | 0 | 0.0 |
| 2024-12-29 | winbackC | PSN Free | 0 | 0.0 |
| 2024-12-29 | winbackC | PSN Paid | 0 | 0.0 |
| 2024-12-29 | winbackC | Xbox | 0 | 0.0 |
| 2024-12-29 | winbackC | Steam | 0 | 0.0 |
| 2024-12-30 | recent registrants | PSN Free | 2 | 275.1 |
| 2024-12-30 | recent registrants | PSN Paid | 0 | 0.0 |
| 2024-12-30 | recent registrants | Xbox | 1 | 237.35 |
| 2024-12-30 | recent registrants | Steam | 0 | 0.0 |
| 2024-12-30 | regular existing players | PSN Free | 6 | 1257.13 |
| 2024-12-30 | regular existing players | PSN Paid | 6 | 850.43 |
| 2024-12-30 | regular existing players | Xbox | 5 | 795.6 |
| 2024-12-30 | regular existing players | Steam | 7 | 1563.62 |
| 2024-12-30 | winbackA | PSN Free | 0 | 0.0 |
| 2024-12-30 | winbackA | PSN Paid | 0 | 0.0 |
| 2024-12-30 | winbackA | Xbox | 0 | 0.0 |
| 2024-12-30 | winbackA | Steam | 0 | 0.0 |
| 2024-12-30 | winbackB | PSN Free | 0 | 0.0 |
| 2024-12-30 | winbackB | PSN Paid | 0 | 0.0 |
| 2024-12-30 | winbackB | Xbox | 0 | 0.0 |
| 2024-12-30 | winbackB | Steam | 0 | 0.0 |
| 2024-12-30 | winbackC | PSN Free | 0 | 0.0 |
| 2024-12-30 | winbackC | PSN Paid | 0 | 0.0 |
| 2024-12-30 | winbackC | Xbox | 0 | 0.0 |
| 2024-12-30 | winbackC | Steam | 0 | 0.0 |
| 2024-12-31 | recent registrants | PSN Free | 0 | 0.0 |
| 2024-12-31 | recent registrants | PSN Paid | 0 | 0.0 |
| 2024-12-31 | recent registrants | Xbox | 0 | 0.0 |
| 2024-12-31 | recent registrants | Steam | 0 | 0.0 |
| 2024-12-31 | regular existing players | PSN Free | 5 | 1403.13 |
| 2024-12-31 | regular existing players | PSN Paid | 5 | 1026.37 |
| 2024-12-31 | regular existing players | Xbox | 7 | 1266.03 |
| 2024-12-31 | regular existing players | Steam | 6 | 1251.0 |
| 2024-12-31 | winbackA | PSN Free | 0 | 0.0 |
| 2024-12-31 | winbackA | PSN Paid | 0 | 0.0 |
| 2024-12-31 | winbackA | Xbox | 0 | 0.0 |
| 2024-12-31 | winbackA | Steam | 0 | 0.0 |
| 2024-12-31 | winbackB | PSN Free | 0 | 0.0 |
| 2024-12-31 | winbackB | PSN Paid | 0 | 0.0 |
| 2024-12-31 | winbackB | Xbox | 0 | 0.0 |
| 2024-12-31 | winbackB | Steam | 0 | 0.0 |
| 2024-12-31 | winbackC | PSN Free | 0 | 0.0 |
| 2024-12-31 | winbackC | PSN Paid | 0 | 0.0 |
| 2024-12-31 | winbackC | Xbox | 0 | 0.0 |
| 2024-12-31 | winbackC | Steam | 0 | 0.0 |
| 2025-01-01 | recent registrants | PSN Free | 0 | 0.0 |
| 2025-01-01 | recent registrants | PSN Paid | 0 | 0.0 |
| 2025-01-01 | recent registrants | Xbox | 1 | 184.87 |
| 2025-01-01 | recent registrants | Steam | 1 | 58.1 |
| 2025-01-01 | regular existing players | PSN Free | 6 | 1653.6 |
| 2025-01-01 | regular existing players | PSN Paid | 4 | 430.47 |
| 2025-01-01 | regular existing players | Xbox | 5 | 1248.17 |
| 2025-01-01 | regular existing players | Steam | 9 | 1535.45 |
| 2025-01-01 | winbackA | PSN Free | 0 | 0.0 |
| 2025-01-01 | winbackA | PSN Paid | 0 | 0.0 |
| 2025-01-01 | winbackA | Xbox | 0 | 0.0 |
| 2025-01-01 | winbackA | Steam | 0 | 0.0 |
| 2025-01-01 | winbackB | PSN Free | 0 | 0.0 |
| 2025-01-01 | winbackB | PSN Paid | 0 | 0.0 |
| 2025-01-01 | winbackB | Xbox | 0 | 0.0 |
| 2025-01-01 | winbackB | Steam | 0 | 0.0 |
| 2025-01-01 | winbackC | PSN Free | 0 | 0.0 |
| 2025-01-01 | winbackC | PSN Paid | 0 | 0.0 |
| 2025-01-01 | winbackC | Xbox | 0 | 0.0 |
| 2025-01-01 | winbackC | Steam | 0 | 0.0 |
| 2025-01-02 | recent registrants | PSN Free | 1 | 70.27 |
| 2025-01-02 | recent registrants | PSN Paid | 1 | 35.55 |
| 2025-01-02 | recent registrants | Xbox | 1 | 140.9 |
| 2025-01-02 | recent registrants | Steam | 1 | 200.5 |
| 2025-01-02 | regular existing players | PSN Free | 8 | 1579.4 |
| 2025-01-02 | regular existing players | PSN Paid | 4 | 845.45 |
| 2025-01-02 | regular existing players | Xbox | 4 | 701.43 |
| 2025-01-02 | regular existing players | Steam | 9 | 1634.03 |
| 2025-01-02 | winbackA | PSN Free | 0 | 0.0 |
| 2025-01-02 | winbackA | PSN Paid | 0 | 0.0 |
| 2025-01-02 | winbackA | Xbox | 0 | 0.0 |
| 2025-01-02 | winbackA | Steam | 0 | 0.0 |
| 2025-01-02 | winbackB | PSN Free | 0 | 0.0 |
| 2025-01-02 | winbackB | PSN Paid | 0 | 0.0 |
| 2025-01-02 | winbackB | Xbox | 0 | 0.0 |
| 2025-01-02 | winbackB | Steam | 0 | 0.0 |
| 2025-01-02 | winbackC | PSN Free | 0 | 0.0 |
| 2025-01-02 | winbackC | PSN Paid | 0 | 0.0 |
| 2025-01-02 | winbackC | Xbox | 0 | 0.0 |
| 2025-01-02 | winbackC | Steam | 0 | 0.0 |

---
## Q28

**Question:** What are daily data for the D1, D3, and D7 retention rates by segment (recent registrants, win-back players A/B/C, regular existing players) and platform from December 10, 2024 to January 2, 2025? Output one row per cohort date per segment per platform.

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
  FROM `lufeng-demo.tencent_game.dwd_dl2_player_active_d`
  CROSS JOIN params p
  WHERE dtstatdate BETWEEN p.start_date AND DATE_ADD(p.end_date, INTERVAL 7 DAY)
    AND os != 255
),
psn_free_users AS (
  SELECT
    userId AS openid,
    GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate))) AS psn_free_start_date
  FROM `lufeng-demo.tencent_game.dl2_ps_plus_players`
  GROUP BY 1
),
dwm_profile_snapshot AS (
  SELECT
    a.openid,
    a.dtstatdate,
    PARSE_DATE('%Y%m%d', CAST(a.register_date AS STRING)) AS register_date,
    DATE_SUB(a.dtstatdate, INTERVAL INSTR(a.cbitmap, '1') - 1 DAY) AS last_active_date
  FROM `lufeng-demo.tencent_game.dwm_dl2_full_register_and_active_d_nologinchannel` a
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

**Result:**

| cohort_users | d1_retention_rate   | d3_retention_rate  | d7_retention_rate   | dtstatdate | platform | segment                  |
| ------------ | ------------------- | ------------------ | ------------------- | ---------- | -------- | ------------------------ |
| 6            | 0.6666666666666666  | 0.6666666666666666 | 0.8333333333333334  | 2024-12-10 | PSN Free | regular existing players |
| 1            | 0.0                 | 1.0                | 1.0                 | 2024-12-10 | PSN Paid | recent registrants       |
| 4            | 0.75                | 0.5                | 1.0                 | 2024-12-10 | PSN Paid | regular existing players |
| 4            | 0.75                | 1.0                | 0.75                | 2024-12-10 | Xbox     | regular existing players |
| 1            | 1.0                 | 0.0                | 1.0                 | 2024-12-10 | Steam    | recent registrants       |
| 9            | 0.5555555555555556  | 0.6666666666666666 | 0.7777777777777778  | 2024-12-10 | Steam    | regular existing players |
| 4            | 1.0                 | 0.5                | 0.25                | 2024-12-10 | Other    | regular existing players |
| 1            | 1.0                 | 1.0                | 1.0                 | 2024-12-11 | PSN Free | recent registrants       |
| 6            | 0.6666666666666666  | 1.0                | 1.0                 | 2024-12-11 | PSN Free | regular existing players |
| 6            | 0.8333333333333334  | 1.0                | 0.5                 | 2024-12-11 | PSN Paid | regular existing players |
| 1            | 1.0                 | 0.0                | 1.0                 | 2024-12-11 | Xbox     | recent registrants       |
| 5            | 1.0                 | 0.6                | 0.8                 | 2024-12-11 | Xbox     | regular existing players |
| 1            | 0.0                 | 1.0                | 0.0                 | 2024-12-11 | Steam    | recent registrants       |
| 7            | 0.42857142857142855 | 0.8571428571428571 | 0.7142857142857143  | 2024-12-11 | Steam    | regular existing players |
| 5            | 0.8                 | 0.6                | 0.6                 | 2024-12-11 | Other    | regular existing players |
| 1            | 1.0                 | 0.0                | 1.0                 | 2024-12-12 | PSN Free | recent registrants       |
| 4            | 0.75                | 0.5                | 1.0                 | 2024-12-12 | PSN Free | regular existing players |
| 1            | 1.0                 | 1.0                | 1.0                 | 2024-12-12 | PSN Paid | recent registrants       |
| 6            | 0.6666666666666666  | 0.3333333333333333 | 0.5                 | 2024-12-12 | PSN Paid | regular existing players |
| 1            | 1.0                 | 1.0                | 1.0                 | 2024-12-12 | Xbox     | recent registrants       |
| 7            | 0.7142857142857143  | 0.8571428571428571 | 0.5714285714285714  | 2024-12-12 | Xbox     | regular existing players |
| 4            | 0.75                | 1.0                | 0.75                | 2024-12-12 | Steam    | regular existing players |
| 4            | 0.5                 | 0.75               | 0.75                | 2024-12-12 | Other    | regular existing players |
| 1            | 1.0                 | 0.0                | 1.0                 | 2024-12-13 | PSN Free | recent registrants       |
| 5            | 1.0                 | 0.8                | 0.2                 | 2024-12-13 | PSN Free | regular existing players |
| 1            | 1.0                 | 1.0                | 1.0                 | 2024-12-13 | PSN Paid | recent registrants       |
| 4            | 1.0                 | 0.75               | 0.75                | 2024-12-13 | PSN Paid | regular existing players |
| 1            | 0.0                 | 0.0                | 1.0                 | 2024-12-13 | Xbox     | recent registrants       |
| 6            | 0.6666666666666666  | 0.5                | 0.8333333333333334  | 2024-12-13 | Xbox     | regular existing players |
| 8            | 0.875               | 1.0                | 0.875               | 2024-12-13 | Steam    | regular existing players |
| 3            | 1.0                 | 0.6666666666666666 | 0.6666666666666666  | 2024-12-13 | Other    | regular existing players |
| 1            | 0.0                 | 0.0                | 1.0                 | 2024-12-14 | PSN Free | recent registrants       |
| 8            | 0.5                 | 0.75               | 0.625               | 2024-12-14 | PSN Free | regular existing players |
| 1            | 1.0                 | 1.0                | 0.0                 | 2024-12-14 | PSN Paid | recent registrants       |
| 6            | 0.16666666666666666 | 0.6666666666666666 | 0.5                 | 2024-12-14 | PSN Paid | regular existing players |
| 5            | 0.8                 | 0.8                | 0.2                 | 2024-12-14 | Xbox     | regular existing players |
| 1            | 1.0                 | 1.0                | 0.0                 | 2024-12-14 | Steam    | recent registrants       |
| 9            | 1.0                 | 1.0                | 0.5555555555555556  | 2024-12-14 | Steam    | regular existing players |
| 6            | 0.8333333333333334  | 0.5                | 0.6666666666666666  | 2024-12-14 | Other    | regular existing players |
| 1            | 0.0                 | 0.0                | 1.0                 | 2024-12-15 | PSN Free | recent registrants       |
| 4            | 1.0                 | 1.0                | 0.75                | 2024-12-15 | PSN Free | regular existing players |
| 1            | 1.0                 | 1.0                | 1.0                 | 2024-12-15 | PSN Paid | recent registrants       |
| 2            | 0.5                 | 1.0                | 0.5                 | 2024-12-15 | PSN Paid | regular existing players |
| 1            | 0.0                 | 1.0                | 1.0                 | 2024-12-15 | Xbox     | recent registrants       |
| 7            | 0.42857142857142855 | 0.7142857142857143 | 0.5714285714285714  | 2024-12-15 | Xbox     | regular existing players |
| 1            | 1.0                 | 0.0                | 0.0                 | 2024-12-15 | Steam    | recent registrants       |
| 11           | 0.9090909090909091  | 0.6363636363636364 | 0.6363636363636364  | 2024-12-15 | Steam    | regular existing players |
| 6            | 0.5                 | 0.5                | 1.0                 | 2024-12-15 | Other    | regular existing players |
| 6            | 0.8333333333333334  | 0.8333333333333334 | 0.8333333333333334  | 2024-12-16 | PSN Free | regular existing players |
| 1            | 1.0                 | 1.0                | 0.0                 | 2024-12-16 | PSN Paid | recent registrants       |
| 4            | 0.75                | 0.5                | 0.5                 | 2024-12-16 | PSN Paid | regular existing players |
| 4            | 0.75                | 0.75               | 1.0                 | 2024-12-16 | Xbox     | regular existing players |
| 1            | 1.0                 | 1.0                | 1.0                 | 2024-12-16 | Steam    | recent registrants       |
| 10           | 0.8                 | 0.8                | 0.5                 | 2024-12-16 | Steam    | regular existing players |
| 4            | 0.25                | 0.5                | 0.75                | 2024-12-16 | Other    | regular existing players |
| 6            | 1.0                 | 0.5                | 0.8333333333333334  | 2024-12-17 | PSN Free | regular existing players |
| 1            | 1.0                 | 1.0                | 0.0                 | 2024-12-17 | PSN Paid | recent registrants       |
| 5            | 0.6                 | 0.8                | 0.8                 | 2024-12-17 | PSN Paid | regular existing players |
| 1            | 1.0                 | 1.0                | 1.0                 | 2024-12-17 | Xbox     | recent registrants       |
| 5            | 0.6                 | 0.6                | 0.8                 | 2024-12-17 | Xbox     | regular existing players |
| 1            | 0.0                 | 0.0                | 1.0                 | 2024-12-17 | Steam    | recent registrants       |
| 9            | 0.6666666666666666  | 0.8888888888888888 | 0.6666666666666666  | 2024-12-17 | Steam    | regular existing players |
| 4            | 0.5                 | 0.75               | 0.25                | 2024-12-17 | Other    | regular existing players |
| 1            | 1.0                 | 1.0                | 1.0                 | 2024-12-18 | PSN Free | recent registrants       |
| 7            | 0.8571428571428571  | 0.7142857142857143 | 0.5714285714285714  | 2024-12-18 | PSN Free | regular existing players |
| 1            | 1.0                 | 0.0                | 1.0                 | 2024-12-18 | PSN Paid | recent registrants       |
| 4            | 0.75                | 0.5                | 0.5                 | 2024-12-18 | PSN Paid | regular existing players |
| 1            | 1.0                 | 1.0                | 0.0                 | 2024-12-18 | Xbox     | recent registrants       |
| 7            | 0.5714285714285714  | 0.7142857142857143 | 0.5714285714285714  | 2024-12-18 | Xbox     | regular existing players |
| 7            | 0.8571428571428571  | 0.2857142857142857 | 0.42857142857142855 | 2024-12-18 | Steam    | regular existing players |
| 4            | 0.75                | 1.0                | 0.75                | 2024-12-18 | Other    | regular existing players |
| 2            | 0.5                 | 1.0                | 0.5                 | 2024-12-19 | PSN Free | recent registrants       |
| 7            | 0.5714285714285714  | 0.7142857142857143 | 0.42857142857142855 | 2024-12-19 | PSN Free | regular existing players |
| 1            | 1.0                 | 1.0                | 0.0                 | 2024-12-19 | PSN Paid | recent registrants       |
| 3            | 1.0                 | 0.6666666666666666 | 1.0                 | 2024-12-19 | PSN Paid | regular existing players |
| 1            | 1.0                 | 1.0                | 1.0                 | 2024-12-19 | Xbox     | recent registrants       |
| 4            | 1.0                 | 0.75               | 0.75                | 2024-12-19 | Xbox     | regular existing players |
| 1            | 0.0                 | 0.0                | 1.0                 | 2024-12-19 | Steam    | recent registrants       |
| 9            | 0.8888888888888888  | 0.7777777777777778 | 1.0                 | 2024-12-19 | Steam    | regular existing players |
| 4            | 0.5                 | 0.75               | 0.75                | 2024-12-19 | Other    | regular existing players |
| 1            | 1.0                 | 1.0                | 1.0                 | 2024-12-20 | PSN Free | recent registrants       |
| 4            | 0.75                | 0.75               | 0.75                | 2024-12-20 | PSN Free | regular existing players |
| 1            | 0.0                 | 0.0                | 1.0                 | 2024-12-20 | PSN Paid | recent registrants       |
| 4            | 0.75                | 0.5                | 0.75                | 2024-12-20 | PSN Paid | regular existing players |
| 1            | 1.0                 | 1.0                | 1.0                 | 2024-12-20 | Xbox     | recent registrants       |
| 6            | 0.5                 | 0.8333333333333334 | 0.8333333333333334  | 2024-12-20 | Xbox     | regular existing players |
| 1            | 1.0                 | 1.0                | 0.0                 | 2024-12-20 | Steam    | recent registrants       |
| 10           | 0.5                 | 0.5                | 0.5                 | 2024-12-20 | Steam    | regular existing players |
| 4            | 0.5                 | 1.0                | 0.75                | 2024-12-20 | Other    | regular existing players |
| 1            | 1.0                 | 1.0                | 1.0                 | 2024-12-21 | PSN Free | recent registrants       |
| 5            | 0.8                 | 0.8                | 0.8                 | 2024-12-21 | PSN Free | regular existing players |
| 3            | 1.0                 | 0.6666666666666666 | 1.0                 | 2024-12-21 | PSN Paid | regular existing players |
| 1            | 1.0                 | 1.0                | 1.0                 | 2024-12-21 | Xbox     | recent registrants       |
| 5            | 0.2                 | 0.4                | 0.4                 | 2024-12-21 | Xbox     | regular existing players |
| 1            | 0.0                 | 1.0                | 0.0                 | 2024-12-21 | Steam    | recent registrants       |
| 7            | 0.42857142857142855 | 0.8571428571428571 | 0.7142857142857143  | 2024-12-21 | Steam    | regular existing players |
| 5            | 0.8                 | 0.6                | 0.8                 | 2024-12-21 | Other    | regular existing players |
| 2            | 1.0                 | 0.5                | 1.0                 | 2024-12-22 | PSN Free | recent registrants       |
| 6            | 1.0                 | 0.5                | 0.8333333333333334  | 2024-12-22 | PSN Free | regular existing players |
| 1            | 0.0                 | 1.0                | 1.0                 | 2024-12-22 | PSN Paid | recent registrants       |
| 3            | 0.6666666666666666  | 1.0                | 1.0                 | 2024-12-22 | PSN Paid | regular existing players |
| 1            | 1.0                 | 0.0                | 0.0                 | 2024-12-22 | Xbox     | recent registrants       |
| 4            | 1.0                 | 0.5                | 1.0                 | 2024-12-22 | Xbox     | regular existing players |
| 7            | 0.5714285714285714  | 0.5714285714285714 | 0.42857142857142855 | 2024-12-22 | Steam    | regular existing players |
| 7            | 0.7142857142857143  | 0.7142857142857143 | 0.5714285714285714  | 2024-12-22 | Other    | regular existing players |
| 2            | 0.5                 | 0.5                | 1.0                 | 2024-12-23 | PSN Free | recent registrants       |
| 6            | 1.0                 | 0.6666666666666666 | 0.8333333333333334  | 2024-12-23 | PSN Free | regular existing players |
| 3            | 0.6666666666666666  | 0.6666666666666666 | 1.0                 | 2024-12-23 | PSN Paid | regular existing players |
| 1            | 1.0                 | 1.0                | 1.0                 | 2024-12-23 | Xbox     | recent registrants       |
| 8            | 0.625               | 0.5                | 0.625               | 2024-12-23 | Xbox     | regular existing players |
| 2            | 1.0                 | 0.5                | 0.0                 | 2024-12-23 | Steam    | recent registrants       |
| 7            | 0.7142857142857143  | 0.8571428571428571 | 0.7142857142857143  | 2024-12-23 | Steam    | regular existing players |
| 6            | 0.5                 | 0.5                | 0.6666666666666666  | 2024-12-23 | Other    | regular existing players |
| 1            | 1.0                 | 1.0                | 0.0                 | 2024-12-24 | PSN Free | recent registrants       |
| 6            | 0.5                 | 0.8333333333333334 | 0.6666666666666666  | 2024-12-24 | PSN Free | regular existing players |
| 4            | 0.75                | 0.75               | 1.0                 | 2024-12-24 | PSN Paid | regular existing players |
| 1            | 0.0                 | 1.0                | 0.0                 | 2024-12-24 | Xbox     | recent registrants       |
| 5            | 0.6                 | 0.8                | 1.0                 | 2024-12-24 | Xbox     | regular existing players |
| 2            | 0.5                 | 0.5                | 0.0                 | 2024-12-24 | Steam    | recent registrants       |
| 9            | 0.5555555555555556  | 0.5555555555555556 | 0.4444444444444444  | 2024-12-24 | Steam    | regular existing players |
| 4            | 0.5                 | 0.75               | 0.5                 | 2024-12-24 | Other    | regular existing players |
| 1            | 0.0                 | 1.0                | 0.0                 | 2024-12-25 | PSN Free | recent registrants       |
| 4            | 0.75                | 1.0                | 1.0                 | 2024-12-25 | PSN Free | regular existing players |
| 1            | 0.0                 | 0.0                | 0.0                 | 2024-12-25 | PSN Paid | recent registrants       |
| 4            | 0.75                | 1.0                | 0.75                | 2024-12-25 | PSN Paid | regular existing players |
| 4            | 0.75                | 0.75               | 1.0                 | 2024-12-25 | Xbox     | regular existing players |
| 1            | 1.0                 | 1.0                | 0.0                 | 2024-12-25 | Steam    | recent registrants       |
| 7            | 0.7142857142857143  | 0.8571428571428571 | 0.8571428571428571  | 2024-12-25 | Steam    | regular existing players |
| 5            | 0.6                 | 0.6                | 0.8                 | 2024-12-25 | Other    | regular existing players |
| 1            | 0.0                 | 1.0                | 1.0                 | 2024-12-26 | PSN Free | recent registrants       |
| 4            | 1.0                 | 0.75               | 1.0                 | 2024-12-26 | PSN Free | regular existing players |
| 4            | 0.75                | 1.0                | 1.0                 | 2024-12-26 | PSN Paid | regular existing players |
| 1            | 1.0                 | 0.0                | 1.0                 | 2024-12-26 | Xbox     | recent registrants       |
| 4            | 1.0                 | 0.5                | 0.75                | 2024-12-26 | Xbox     | regular existing players |
| 1            | 1.0                 | 1.0                | 1.0                 | 2024-12-26 | Steam    | recent registrants       |
| 9            | 0.5555555555555556  | 0.3333333333333333 | 0.8888888888888888  | 2024-12-26 | Steam    | regular existing players |
| 5            | 0.8                 | 0.6                | 0.6                 | 2024-12-26 | Other    | regular existing players |
| 1            | 1.0                 | 1.0                | 0.0                 | 2024-12-27 | PSN Free | recent registrants       |
| 6            | 0.6666666666666666  | 0.8333333333333334 | 0.8333333333333334  | 2024-12-27 | PSN Free | regular existing players |
| 1            | 0.0                 | 0.0                | 1.0                 | 2024-12-27 | PSN Paid | recent registrants       |
| 5            | 0.8                 | 1.0                | 0.4                 | 2024-12-27 | PSN Paid | regular existing players |
| 1            | 1.0                 | 1.0                | 0.0                 | 2024-12-27 | Xbox     | recent registrants       |
| 6            | 0.6666666666666666  | 0.6666666666666666 | 0.5                 | 2024-12-27 | Xbox     | regular existing players |
| 1            | 1.0                 | 0.0                | 0.0                 | 2024-12-27 | Steam    | recent registrants       |
| 6            | 0.8333333333333334  | 0.8333333333333334 | 0.5                 | 2024-12-27 | Steam    | regular existing players |
| 6            | 0.6666666666666666  | 0.8333333333333334 | 0.6666666666666666  | 2024-12-27 | Other    | regular existing players |
| 1            | 1.0                 | 0.0                | 0.0                 | 2024-12-28 | PSN Free | recent registrants       |
| 6            | 0.6666666666666666  | 0.6666666666666666 | 0.6666666666666666  | 2024-12-28 | PSN Free | regular existing players |
| 5            | 0.6                 | 0.8                | 0.2                 | 2024-12-28 | PSN Paid | regular existing players |
| 1            | 0.0                 | 0.0                | 1.0                 | 2024-12-28 | Xbox     | recent registrants       |
| 5            | 1.0                 | 1.0                | 0.4                 | 2024-12-28 | Xbox     | regular existing players |
| 1            | 1.0                 | 0.0                | 0.0                 | 2024-12-28 | Steam    | recent registrants       |
| 10           | 0.4                 | 0.5                | 0.6                 | 2024-12-28 | Steam    | regular existing players |
| 4            | 0.75                | 0.75               | 0.25                | 2024-12-28 | Other    | regular existing players |
| 2            | 1.0                 | 0.0                | 0.0                 | 2024-12-29 | PSN Free | recent registrants       |
| 5            | 0.8                 | 0.8                | 0.6                 | 2024-12-29 | PSN Free | regular existing players |
| 1            | 0.0                 | 0.0                | 1.0                 | 2024-12-29 | PSN Paid | recent registrants       |
| 5            | 0.8                 | 0.6                | 0.4                 | 2024-12-29 | PSN Paid | regular existing players |
| 5            | 0.8                 | 0.8                | 0.8                 | 2024-12-29 | Xbox     | regular existing players |
| 1            | 0.0                 | 0.0                | 0.0                 | 2024-12-29 | Steam    | recent registrants       |
| 4            | 0.75                | 1.0                | 0.75                | 2024-12-29 | Steam    | regular existing players |
| 5            | 0.8                 | 0.6                | 0.4                 | 2024-12-29 | Other    | regular existing players |
| 2            | 0.0                 | 0.5                | 0.5                 | 2024-12-30 | PSN Free | recent registrants       |
| 6            | 0.8333333333333334  | 1.0                | 0.6666666666666666  | 2024-12-30 | PSN Free | regular existing players |
| 6            | 0.6666666666666666  | 0.5                | 0.5                 | 2024-12-30 | PSN Paid | regular existing players |
| 1            | 0.0                 | 1.0                | 1.0                 | 2024-12-30 | Xbox     | recent registrants       |
| 5            | 1.0                 | 0.6                | 0.8                 | 2024-12-30 | Xbox     | regular existing players |
| 7            | 0.8571428571428571  | 0.8571428571428571 | 0.7142857142857143  | 2024-12-30 | Steam    | regular existing players |
| 6            | 0.6666666666666666  | 0.6666666666666666 | 0.5                 | 2024-12-30 | Other    | regular existing players |
| 5            | 1.0                 | 1.0                | 0.4                 | 2024-12-31 | PSN Free | regular existing players |
| 5            | 0.8                 | 0.6                | 0.6                 | 2024-12-31 | PSN Paid | regular existing players |
| 7            | 0.7142857142857143  | 0.5714285714285714 | 0.2857142857142857  | 2024-12-31 | Xbox     | regular existing players |
| 6            | 0.6666666666666666  | 0.5                | 0.8333333333333334  | 2024-12-31 | Steam    | regular existing players |
| 5            | 0.8                 | 0.8                | 0.8                 | 2024-12-31 | Other    | regular existing players |
| 6            | 1.0                 | 0.6666666666666666 | 0.8333333333333334  | 2025-01-01 | PSN Free | regular existing players |
| 4            | 0.75                | 0.25               | 0.25                | 2025-01-01 | PSN Paid | regular existing players |
| 1            | 1.0                 | 1.0                | 1.0                 | 2025-01-01 | Xbox     | recent registrants       |
| 5            | 0.4                 | 0.4                | 0.8                 | 2025-01-01 | Xbox     | regular existing players |
| 1            | 0.0                 | 0.0                | 0.0                 | 2025-01-01 | Steam    | recent registrants       |
| 9            | 0.7777777777777778  | 0.5555555555555556 | 0.6666666666666666  | 2025-01-01 | Steam    | regular existing players |
| 5            | 0.8                 | 0.4                | 0.4                 | 2025-01-01 | Other    | regular existing players |
| 1            | 0.0                 | 0.0                | 0.0                 | 2025-01-02 | PSN Free | recent registrants       |
| 8            | 0.75                | 0.75               | 0.625               | 2025-01-02 | PSN Free | regular existing players |
| 1            | 1.0                 | 1.0                | 0.0                 | 2025-01-02 | PSN Paid | recent registrants       |
| 4            | 0.75                | 0.5                | 0.25                | 2025-01-02 | PSN Paid | regular existing players |
| 1            | 0.0                 | 1.0                | 0.0                 | 2025-01-02 | Xbox     | recent registrants       |
| 4            | 0.5                 | 0.75               | 0.5                 | 2025-01-02 | Xbox     | regular existing players |
| 1            | 0.0                 | 0.0                | 1.0                 | 2025-01-02 | Steam    | recent registrants       |
| 9            | 0.6666666666666666  | 0.4444444444444444 | 0.5555555555555556  | 2025-01-02 | Steam    | regular existing players |
| 6            | 0.5                 | 0.3333333333333333 | 0.6666666666666666  | 2025-01-02 | Other    | regular existing players |

---

## Q29

**Question:** What are the D1, D3, and D7 retention rates by player segment (Win-back A, Win-back B, Win-back C, Recent registrants, Regular existing players) and platform from October 30, 2024 to November 20, 2024? Output one row per cohort date per segment per platform.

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
  FROM `lufeng-demo.tencent_game.dwd_dl2_player_active_d`
  CROSS JOIN params p
  WHERE dtstatdate BETWEEN p.start_date AND DATE_ADD(p.end_date, INTERVAL 7 DAY)
    AND os != 255
),
psn_free_users AS (
  SELECT
    userId AS openid,
    GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate))) AS psn_free_start_date
  FROM `lufeng-demo.tencent_game.dl2_ps_plus_players`
  GROUP BY 1
),
dwm_profile_snapshot AS (
  SELECT
    a.openid,
    a.dtstatdate,
    PARSE_DATE('%Y%m%d', CAST(a.register_date AS STRING)) AS register_date,
    DATE_SUB(a.dtstatdate, INTERVAL INSTR(a.cbitmap, '1') - 1 DAY) AS last_active_date
  FROM `lufeng-demo.tencent_game.dwm_dl2_full_register_and_active_d_nologinchannel` a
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

**Result:**

| cohort_users | d1_retention_rate | d3_retention_rate | d7_retention_rate | dtstatdate | platform | segment            |
| ------------ | ----------------- | ----------------- | ----------------- | ---------- | -------- | ------------------ |
| 1            | 1.0               | 1.0               | 0.0               | 2024-11-01 | Xbox     | recent registrants |
| 1            | 1.0               | 0.0               | 1.0               | 2024-11-02 | Xbox     | recent registrants |
| 1            | 1.0               | 0.0               | 0.0               | 2024-11-03 | Xbox     | recent registrants |
| 1            | 0.0               | 1.0               | 1.0               | 2024-11-04 | Xbox     | recent registrants |
| 1            | 0.0               | 0.0               | 1.0               | 2024-11-07 | Xbox     | recent registrants |
| 1            | 0.0               | 1.0               | 0.0               | 2024-11-09 | Xbox     | recent registrants |
| 1            | 1.0               | 1.0               | 0.0               | 2024-11-10 | Other    | recent registrants |
| 1            | 1.0               | 1.0               | 1.0               | 2024-11-11 | Xbox     | recent registrants |
| 1            | 1.0               | 0.0               | 1.0               | 2024-11-11 | Other    | recent registrants |
| 1            | 0.0               | 0.0               | 0.0               | 2024-11-12 | Xbox     | recent registrants |
| 1            | 1.0               | 0.0               | 0.0               | 2024-11-12 | Other    | recent registrants |
| 1            | 0.0               | 0.0               | 1.0               | 2024-11-13 | Other    | recent registrants |
| 1            | 0.0               | 0.0               | 1.0               | 2024-11-14 | Xbox     | recent registrants |
| 1            | 0.0               | 1.0               | 1.0               | 2024-11-18 | Xbox     | recent registrants |
| 1            | 0.0               | 1.0               | 1.0               | 2024-11-18 | Other    | recent registrants |
| 1            | 1.0               | 1.0               | 0.0               | 2024-11-20 | PSN Free | recent registrants |
| 1            | 1.0               | 1.0               | 0.0               | 2024-11-20 | Xbox     | recent registrants |
| 1            | 1.0               | 1.0               | 1.0               | 2024-11-20 | Steam    | recent registrants |
| 1            | 1.0               | 0.0               | 1.0               | 2024-11-20 | Other    | recent registrants |

---

## Q30

**Question:** number of unique users for 3 time ranges in DL2:  1) 2025-06-26 to 2025-07-24; 2) 2025-02-06 to 2025-02-26; 3) 2025-10-30 to 2025-11-20. Output one row per time range.

```sql
WITH params AS (
  SELECT
    DATE '2025-06-26' AS start_date,
    DATE '2025-07-24' AS end_date
)


SELECT 
  'Summer Event (2025-06-26 to 2025-07-24)' AS period,
  COUNT(DISTINCT openid) AS unique_users
FROM `lufeng-demo.tencent_game.dwm_dl2_full_register_and_active_d_nologinchannel`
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
FROM `lufeng-demo.tencent_game.dwm_dl2_full_register_and_active_d_nologinchannel`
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
FROM `lufeng-demo.tencent_game.dwm_dl2_full_register_and_active_d_nologinchannel`
WHERE dtstatdate = '2025-11-20'
  AND os != 255
  AND lang_type = '255'
  AND user_type = '255'
  AND INSTR(
    SUBSTR(cbitmap, 1, DATE_DIFF(DATE '2025-11-20', DATE '2025-10-30', DAY) + 1), '1'
  ) > 0
;
```

**Result:**

| period                                     | unique_users |
| ------------------------------------------ | ------------ |
| Summer Event (2025-06-26 to 2025-07-24)    | 0            |
| Feb Event (2025-02-06 to 2025-02-26)       | 0            |
| Halloween Event (2025-10-30 to 2025-11-20) | 50           |

---
