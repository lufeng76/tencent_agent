````
- desc
Golden query set for DL2 Text2SQL agent training. Covers multi-dimensional analytics across platforms (PSN Free, PSN Paid, Xbox, Steam, Other) with key metrics including new users, retention, MAU, playtime, pay rate, ARPPU, game progression distribution, custom cohort retention, and activity-layer monetization analysis. Each query demonstrates a distinct analytical pattern ranging from simple aggregation to UNION ALL overall rows, DWM cbitmap usage, GROUPING SETS, and cross-dimensional breakdowns.

---

- `question 1`
What are the daily new user registrations and their D1, D3, D7 and D14 retention rates for all platforms (PSN Free, PSN Paid, Xbox, Steam, and Other) from November 19, 2024 to December 31, 2024? Output one row per date per platform.

- `sql`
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
  -- Use the DWM end-date snapshot for static cohort platform attribution.
  -- Prefer non-zero os when duplicated; this keeps one canonical row per openid.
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
    ORDER BY CASE WHEN os = 0 THEN 1 ELSE 0 END ASC,
             register_date ASC
  ) = 1
),
cohort AS (
  SELECT DISTINCT
    a.register_date,
    a.userid,
    CASE
      WHEN a.os IN (11, 12) AND b.psn_free_start_date <= a.register_date THEN 'PSN Free'
      WHEN a.os IN (11, 12)                                             THEN 'PSN Paid'
      WHEN a.os = 5                                                     THEN 'Steam'
      WHEN a.os IN (2, 21)                                              THEN 'Xbox'
      WHEN a.os NOT IN (2, 5, 11, 12, 21, 255)                       THEN 'Other'
    END AS platform
  FROM dwm_user_snapshot a
  LEFT JOIN psn_free_users b ON a.userid = b.userid
  WHERE CASE
      WHEN a.os IN (11, 12) AND b.psn_free_start_date <= a.register_date THEN 'PSN Free'
      WHEN a.os IN (11, 12) THEN 'PSN Paid'
      WHEN a.os = 5 THEN 'Steam'
      WHEN a.os IN (2, 21) THEN 'Xbox'
      WHEN a.os NOT IN (2, 5, 11, 12, 21, 255) THEN 'Other'
    END IS NOT NULL
),
dwd_active AS (
  SELECT DISTINCT dtstatdate AS activity_date, openid AS userid
  FROM `techland-tencent.dl2.dwd_dl2_player_active_d`
  CROSS JOIN params p
  WHERE dtstatdate BETWEEN p.start_date AND DATE_ADD(p.end_date, INTERVAL 14 DAY)
    AND os != 255
),
retention_flag AS (
  SELECT
    c.register_date, c.platform, c.userid,
    MAX(IF(a.activity_date = DATE_ADD(c.register_date, INTERVAL 1 DAY),  1, 0)) AS retained_d1,
    MAX(IF(a.activity_date = DATE_ADD(c.register_date, INTERVAL 3 DAY),  1, 0)) AS retained_d3,
    MAX(IF(a.activity_date = DATE_ADD(c.register_date, INTERVAL 7 DAY),  1, 0)) AS retained_d7,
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
  COUNT(DISTINCT userid)                                                    AS new_users,
  SAFE_DIVIDE(SUM(retained_d1),  COUNT(DISTINCT userid))                   AS d1_retention_rate,
  SAFE_DIVIDE(SUM(retained_d3),  COUNT(DISTINCT userid))                   AS d3_retention_rate,
  SAFE_DIVIDE(SUM(retained_d7),  COUNT(DISTINCT userid))                   AS d7_retention_rate,
  SAFE_DIVIDE(SUM(retained_d14), COUNT(DISTINCT userid))                   AS d14_retention_rate
FROM retention_flag
GROUP BY ALL
ORDER BY 1, 2;
```

- `tables`
`techland-tencent.dl2.dwm_dl2_full_register_and_active_d_nologinchannel`
`techland-tencent.dl2.dwd_dl2_player_active_d`
`loyal-polymer-136423.mongo_data_prod.dl2_ps_plus_players`

- `fields`
`dtstatdate`, `openid`, `os`, `register_date`, `lang_type`, `user_type`, `userId`, `purchaseDate`

- `tags`
`new_users`, `retention`, `platform`, `daily`

---

- `question 2`
What is the monthly MAU, average online time per active user (hours), pay rate, and ARPPU by platform (PSN Free, PSN Paid, Xbox, Steam, Other) from January 2024 to December 2025? Include both per-platform rows and an "Overall" summary row for each month.

- `sql`
```sql

WITH params AS (
  SELECT
    DATE '2024-01-01' AS start_date,
    DATE '2025-12-31' AS end_date
),
psn_free_users AS (
  SELECT
    userId AS openid,
    GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate))) AS psn_free_start_date
  FROM `loyal-polymer-136423.mongo_data_prod.dl2_ps_plus_players`
  GROUP BY 1
),
-- DWD: one row per (activity_date, user, os); aggregate online_time per user per os per day.
-- Keep os=0 only when the user has no non-zero os row on the same day.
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
-- Tag each daily os row by activity_date, then collapse to (month, openid, platform).
-- PSN Free is tagged by each activity_date using psn_free_start_date.
monthly_user_platform AS (
  SELECT
    d.month_start,
    d.openid,
    CASE
      WHEN d.os IN (11, 12) AND f.psn_free_start_date <= d.activity_date THEN 'PSN Free'
      WHEN d.os IN (11, 12) THEN 'PSN Paid'
      WHEN d.os IN (2, 21) THEN 'Xbox'
      WHEN d.os = 5 THEN 'Steam'
      WHEN d.os NOT IN (2, 5, 11, 12, 21, 255) THEN 'Other'
    END AS platform,
    SUM(d.playtime_hrs) AS playtime_hrs
  FROM dwd_user_day d
  LEFT JOIN psn_free_users f ON d.openid = f.openid
  WHERE CASE
      WHEN d.os IN (11, 12) AND f.psn_free_start_date <= d.activity_date THEN 'PSN Free'
      WHEN d.os IN (11, 12) THEN 'PSN Paid'
      WHEN d.os IN (2, 21) THEN 'Xbox'
      WHEN d.os = 5 THEN 'Steam'
      WHEN d.os NOT IN (2, 5, 11, 12, 21, 255) THEN 'Other'
    END IS NOT NULL
  GROUP BY 1, 2, 3
),
-- Monthly payers from payment table: one row per (month, user)
monthly_payers AS (
  SELECT
    DATE_TRUNC(t.dtstatdate, MONTH) AS month_start,
    t.user AS openid,
    SUM(t.topup_usd) AS revenue_usd
  FROM `techland-tencent.analytics_prod.ods_dl2_igc_d` t
  CROSS JOIN params p
  WHERE t.dtstatdate BETWEEN p.start_date AND p.end_date
    AND t.topup_usd > 0
    AND t.category = 'DL Points'
  GROUP BY 1, 2
),
-- Per-platform aggregation at user-month-platform level.
platform_agg AS (
  SELECT
    a.month_start,
    a.platform,
    COUNT(DISTINCT a.openid)                                                          AS mau,
    SAFE_DIVIDE(SUM(a.playtime_hrs), COUNT(DISTINCT a.openid))                        AS avg_playtime_hrs,
    SAFE_DIVIDE(COUNT(DISTINCT p.openid), COUNT(DISTINCT a.openid))                   AS pay_rate,
    SAFE_DIVIDE(SUM(p.revenue_usd), COUNT(DISTINCT IF(p.openid IS NOT NULL, a.openid, NULL))) AS arppu
  FROM monthly_user_platform a
  LEFT JOIN monthly_payers p
    ON a.openid = p.openid AND a.month_start = p.month_start
  GROUP BY 1, 2
),
-- Overall: deduplicate to (month, openid) so each user is counted once regardless of platform.
-- Playtime is summed across all platforms; revenue joins once per user per month.
monthly_user_overall AS (
  SELECT
    month_start,
    openid,
    SUM(playtime_hrs) AS playtime_hrs
  FROM monthly_user_platform
  GROUP BY 1, 2
),
overall_agg AS (
  SELECT
    a.month_start,
    'Overall' AS platform,
    COUNT(DISTINCT a.openid)                                                          AS mau,
    SAFE_DIVIDE(SUM(a.playtime_hrs), COUNT(DISTINCT a.openid))                        AS avg_playtime_hrs,
    SAFE_DIVIDE(COUNT(DISTINCT p.openid), COUNT(DISTINCT a.openid))                   AS pay_rate,
    SAFE_DIVIDE(SUM(p.revenue_usd), COUNT(DISTINCT IF(p.openid IS NOT NULL, a.openid, NULL))) AS arppu
  FROM monthly_user_overall a
  LEFT JOIN monthly_payers p
    ON a.openid = p.openid AND a.month_start = p.month_start
  GROUP BY 1
)
-- Combine platform rows and Overall row
SELECT
  FORMAT_DATE('%b-%y', month_start) AS month,
  month_start,
  platform,
  mau,
  avg_playtime_hrs             AS avg_playtime_hrs_per_mau,
  pay_rate,
  arppu
FROM platform_agg
UNION ALL
SELECT
  FORMAT_DATE('%b-%y', month_start) AS month,
  month_start,
  platform,
  mau,
  avg_playtime_hrs             AS avg_playtime_hrs_per_mau,
  pay_rate,
  arppu
FROM overall_agg
ORDER BY
  month_start,
  CASE platform
    WHEN 'PSN Free' THEN 1 WHEN 'PSN Paid' THEN 2 WHEN 'Xbox' THEN 3
    WHEN 'Steam' THEN 4 WHEN 'Other' THEN 5 WHEN 'Overall' THEN 6
  END;
```

- `tables`
`techland-tencent.dl2.dwd_dl2_player_active_d`
`loyal-polymer-136423.mongo_data_prod.dl2_ps_plus_players`
`techland-tencent.analytics_prod.ods_dl2_igc_d`

- `fields`
`dtstatdate`, `openid`, `os`, `online_time`, `userId`, `purchaseDate`, `topup_usd`, `category`

- `tags`
`mau`, `playtime`, `pay_rate`, `arppu`, `platform`, `monthly`, `overall`, `union_all`

---

- `question 3`
What are the active users (AU), average online time per active user (hours), pay rate, and ARPPU by platform (PSN Free, PSN Paid, Xbox, Steam, Other) during the Halloween 2025 event period (October 30, 2025 to November 20, 2025)? Output one row per platform.

- `sql`
```sql
-- Halloween 2025 event period: AU + avg playtime + pay rate + ARPPU by platform
-- DWD event-window version.
-- PSN Free is tagged as of the event end_date using psn_free_start_date, not by a future global date.
-- Multi-platform activity is intentionally kept; os=0 is only kept when no non-zero os exists for the same user in the event.
-- Revenue joins by openid only because payment facts are not platformized yet, so platform ARPPU can be slightly overstated.

WITH params AS (
  SELECT
    DATE '2025-10-30' AS start_date,
    DATE '2025-11-20' AS end_date
),
psn_free_users AS (
  SELECT
    userId AS openid,
    GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate))) AS psn_free_start_date
  FROM `loyal-polymer-136423.mongo_data_prod.dl2_ps_plus_players`
  GROUP BY 1
),
event_user_platform AS (
  SELECT
    openid,
    platform,
    SUM(online_time) / 3600.0 AS playtime_hrs
  FROM (
    SELECT
      a.openid,
      a.online_time,
      CASE
        WHEN a.os IN (11, 12) AND f.psn_free_start_date <= p.end_date THEN 'PSN Free'
        WHEN a.os IN (11, 12) THEN 'PSN Paid'
        WHEN a.os IN (2, 21) THEN 'Xbox'
        WHEN a.os = 5 THEN 'Steam'
        WHEN a.os NOT IN (2, 5, 11, 12, 21, 255) THEN 'Other'
      END AS platform
    FROM `techland-tencent.dl2.dwd_dl2_player_active_d` a
    LEFT JOIN psn_free_users f ON a.openid = f.openid
    CROSS JOIN params p
    WHERE a.dtstatdate BETWEEN p.start_date AND p.end_date
      AND a.os != 255
  )
  WHERE platform IS NOT NULL
  GROUP BY 1, 2
),
event_payers AS (

  SELECT
    t.user AS openid,
    SUM(t.topup_usd) AS revenue_usd
  FROM `techland-tencent.analytics_prod.ods_dl2_igc_d` t
  CROSS JOIN params p
  WHERE t.dtstatdate BETWEEN p.start_date AND p.end_date
    AND t.topup_usd > 0
    AND t.category = 'DL Points'
  GROUP BY 1
)
SELECT
  a.platform,
  COUNT(DISTINCT a.openid) AS active_users,
  SAFE_DIVIDE(SUM(a.playtime_hrs), COUNT(DISTINCT a.openid)) AS avg_playtime_hrs_per_au,
  SAFE_DIVIDE(COUNT(DISTINCT p.openid), COUNT(DISTINCT a.openid)) AS pay_rate,
  SAFE_DIVIDE(SUM(p.revenue_usd), COUNT(DISTINCT IF(p.openid IS NOT NULL, a.openid, NULL))) AS arppu
FROM event_user_platform a
LEFT JOIN event_payers p ON a.openid = p.openid
GROUP BY a.platform
ORDER BY
  CASE a.platform

    WHEN 'PSN Free' THEN 1 WHEN 'PSN Paid' THEN 2 WHEN 'Xbox' THEN 3
    WHEN 'Steam' THEN 4 WHEN 'Other' THEN 5
  END;
```

- `tables`
`techland-tencent.dl2.dwd_dl2_player_active_d`
`loyal-polymer-136423.mongo_data_prod.dl2_ps_plus_players`
`techland-tencent.analytics_prod.ods_dl2_igc_d`

- `fields`
`dtstatdate`, `openid`, `os`, `online_time`, `userId`, `purchaseDate`, `topup_usd`, `category`

- `tags`
`active_users`, `playtime`, `pay_rate`, `arppu`, `platform`, `event`, `dwd`

---

- `question 4`
What is the distribution of active users by lifetime main-quest progression stages (Prolog, Oldtown, Citycenter, Finished) across platforms and Total during the PS+ campaign period (November 19, 2024 to July 15, 2025)? Lifetime means quest completion is counted from each user's registration date to the campaign end date. Platform attribution is based on the platforms observed during the campaign window; users active on multiple platforms may appear in multiple platform columns, while Total counts distinct users. Output one row per progression stage, with separate columns for PSN Free, PSN Paid, Xbox, Steam, Other, and Total.

- `sql`
```sql
-- Lifetime progression distribution for campaign-active users
-- Quest time range: from user's registration date to campaign end_date
-- Platform attribution comes from campaign-window DWD activity.
-- PSN Free / PSN Paid is evaluated as of the campaign end_date.
-- Users active on multiple platforms can appear in multiple platform buckets; total_users remains deduplicated.

WITH params AS (
  SELECT
    DATE '2024-11-19' AS start_date,
    DATE '2025-07-15' AS end_date
),
campaign_active_user_list AS (
  -- Use campaign-window DWD activity as the platform source.
  -- Keep all observed os values except 255; os=0 is retained here but not mapped to a platform bucket.
  SELECT DISTINCT
    openid,
    os
  FROM `techland-tencent.dl2.dwd_dl2_player_active_d`
  CROSS JOIN params p
  WHERE dtstatdate BETWEEN p.start_date AND p.end_date
    AND os != 255
),
user_reg AS (
  -- Use the DWM end-date snapshot only to recover one registration date per user.
  SELECT
    openid,
    MIN(PARSE_DATE('%Y%m%d', CAST(register_date AS STRING))) AS reg_date
  FROM `techland-tencent.dl2.dwm_dl2_full_register_and_active_d_nologinchannel`
  CROSS JOIN params p
  WHERE dtstatdate = p.end_date
    AND os != 255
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
      WHEN a.os IN (11, 12)                                           THEN 'PSN Paid'
      WHEN a.os IN (2, 21)                                            THEN 'Xbox'
      WHEN a.os = 5                                                   THEN 'Steam'
      WHEN a.os = 0                                                   THEN NULL
      WHEN a.os NOT IN (2, 5, 11, 12, 21, 255)                        THEN 'Other'
    END AS player_tag
  FROM campaign_active_user_list a
  LEFT JOIN user_reg r ON a.openid = r.openid
  LEFT JOIN psn_free_users psn ON a.openid = psn.openid
  CROSS JOIN params p
  WHERE r.reg_date IS NOT NULL
),
quest_info AS (
  -- Max quest_order per user from registration date to end_date (lifetime)
  SELECT u.openid, MAX(d.quest_order) AS max_quest_order
  FROM (
    SELECT DISTINCT openid, reg_date
    FROM platform_tag
  ) u
  CROSS JOIN params p
  LEFT JOIN `loyal-polymer-136423.telemetry_dl2_prod.quests` t
    ON t.user = u.openid
   AND t.category = 'Main'
   AND DATE(t.timestamp) BETWEEN u.reg_date AND p.end_date   -- lifetime range
  LEFT JOIN `techland-tencent.dl2.dim_quest_objective_info` d ON t.quest_id = d.quest_id
  GROUP BY u.openid
),
segmented AS (
  SELECT
    p.openid,
    p.player_tag,
    CASE
      WHEN q.max_quest_order >= 21 THEN '4 Finished'
      WHEN q.max_quest_order >= 11 THEN '3 Citycenter (quest 11+)'
      WHEN q.max_quest_order >= 4  THEN '2 Oldtown (quest 4-10)'
      WHEN q.max_quest_order >= 1  THEN '1 Prolog (quest 1-3)'
    END AS progression_segment
  FROM platform_tag p
  LEFT JOIN quest_info q ON p.openid = q.openid
)
SELECT
  progression_segment,
  COUNT(DISTINCT IF(player_tag = 'PSN Free', openid, NULL)) AS psn_free,
  COUNT(DISTINCT IF(player_tag = 'PSN Paid', openid, NULL)) AS psn_paid,
  COUNT(DISTINCT IF(player_tag = 'Xbox',     openid, NULL)) AS xbox,
  COUNT(DISTINCT IF(player_tag = 'Steam',    openid, NULL)) AS steam,
  COUNT(DISTINCT IF(player_tag = 'Other',    openid, NULL)) AS other,
  COUNT(DISTINCT openid)                                     AS total_users
FROM segmented
WHERE player_tag IS NOT NULL AND progression_segment IS NOT NULL
GROUP BY progression_segment
ORDER BY CASE progression_segment
  WHEN '1 Prolog (quest 1-3)'    THEN 1
  WHEN '2 Oldtown (quest 4-10)'  THEN 2
  WHEN '3 Citycenter (quest 11+)' THEN 3
  WHEN '4 Finished'              THEN 4
END;
```

- `tables`
`techland-tencent.dl2.dwd_dl2_player_active_d`
`techland-tencent.dl2.dwm_dl2_full_register_and_active_d_nologinchannel`
`loyal-polymer-136423.mongo_data_prod.dl2_ps_plus_players`
`loyal-polymer-136423.telemetry_dl2_prod.quests`
`techland-tencent.dl2.dim_quest_objective_info`

- `fields`
`dtstatdate`, `openid`, `os`, `register_date`, `lang_type`, `user_type`, `userId`, `purchaseDate`, `quest_id`, `quest_order`, `category`, `timestamp`

- `tags`
`progression`, `platform`, `active_users`, `lifetime`, `quest`

---

- `question 5`
What is the distribution of active users by main-quest progression stages across platforms during the PS+ campaign period (November 19, 2024 to July 15, 2025)? Progression stages are: Null (no quest data), Prolog, Oldtown, Citycenter, Finished No NG+, NG+ <=3, and NG+ >3. Users with any NG+ sessions during the campaign should be categorized by their NG+ frequency (<=3 or >3) regardless of their quest-order progression. Output one row per progression stage per platform.

- `sql`
```sql
WITH params AS (
  SELECT DATE '2024-11-19' AS start_date, DATE '2025-07-15' AS end_date
),
campaign_active_users AS (
  -- DWD table has no os=0 issue; allow multi-platform attribution (consistent with benchmark Q13)
  SELECT DISTINCT openid, os
  FROM `techland-tencent.dl2.dwd_dl2_player_active_d`
  CROSS JOIN params p
  WHERE dtstatdate BETWEEN p.start_date AND p.end_date
    AND os != 255
    AND os != 0
),
campaign_active_user_list AS (SELECT DISTINCT openid FROM campaign_active_users),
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
      WHEN a.os IN (2, 21)  THEN 'Xbox'
      WHEN a.os = 5         THEN 'Steam'
      WHEN a.os NOT IN (2, 5, 11, 12, 21, 255) THEN 'Other'
    END AS player_tag
  FROM campaign_active_users a
  LEFT JOIN psn_free_users psn ON a.openid = psn.openid
  CROSS JOIN params p
),
quest_info AS (
  SELECT u.openid, MAX(d.quest_order) AS max_quest_order
  FROM campaign_active_user_list u CROSS JOIN params p
  LEFT JOIN `loyal-polymer-136423.telemetry_dl2_prod.quests` t
    ON t.user = u.openid AND t.category = 'Main'
   AND DATE(t.timestamp) BETWEEN p.start_date AND p.end_date
  LEFT JOIN `techland-tencent.dl2.dim_quest_objective_info` d ON t.quest_id = d.quest_id
  GROUP BY u.openid
),
ngp_info AS (
  -- Count NG+ sessions within campaign window
  SELECT u.openid, COUNTIF(s.new_game_plus = TRUE) AS ngp_cnt
  FROM campaign_active_user_list u CROSS JOIN params p
  LEFT JOIN `loyal-polymer-136423.telemetry_dl2_prod.session_created` s
    ON s.user = u.openid AND DATE(s.timestamp) BETWEEN p.start_date AND p.end_date
  GROUP BY u.openid
),
progression_bucket AS (
  SELECT
    a.openid, a.player_tag,
    CASE
      WHEN COALESCE(n.ngp_cnt, 0) > 3  THEN '6 NG+ >3'
      WHEN COALESCE(n.ngp_cnt, 0) > 0  THEN '5 NG+ <=3'
      WHEN COALESCE(q.max_quest_order, 0) >= 21 THEN '4 Finished No NG+'
      WHEN COALESCE(q.max_quest_order, 0) >= 11 THEN '3 Citycenter (quest 11+)'
      WHEN COALESCE(q.max_quest_order, 0) >= 4  THEN '2 Oldtown (quest 4-10)'
      WHEN COALESCE(q.max_quest_order, 0) >= 1  THEN '1 Prolog (quest 1-3)'
      ELSE '0 null'
    END AS progression_segment
  FROM active_user_platform a
  LEFT JOIN quest_info q ON a.openid = q.openid
  LEFT JOIN ngp_info n ON a.openid = n.openid
  WHERE a.player_tag IS NOT NULL
)
SELECT
  progression_segment, player_tag,
  COUNT(DISTINCT openid) AS user_count
FROM progression_bucket
GROUP BY progression_segment, player_tag
ORDER BY
  CASE player_tag WHEN 'PSN Free' THEN 1 WHEN 'PSN Paid' THEN 2 WHEN 'Xbox' THEN 3 WHEN 'Steam' THEN 4 WHEN 'Other' THEN 5 END,
  CASE progression_segment
    WHEN '0 null' THEN 0 WHEN '1 Prolog (quest 1-3)' THEN 1 WHEN '2 Oldtown (quest 4-10)' THEN 2
    WHEN '3 Citycenter (quest 11+)' THEN 3 WHEN '4 Finished No NG+' THEN 4 WHEN '5 NG+ <=3' THEN 5 WHEN '6 NG+ >3' THEN 6
  END;
```

- `tables`
`techland-tencent.dl2.dwd_dl2_player_active_d`
`loyal-polymer-136423.mongo_data_prod.dl2_ps_plus_players`
`loyal-polymer-136423.telemetry_dl2_prod.quests`
`techland-tencent.dl2.dim_quest_objective_info`
`loyal-polymer-136423.telemetry_dl2_prod.session_created`

- `fields`
`dtstatdate`, `openid`, `os`, `userId`, `purchaseDate`, `quest_id`, `quest_order`, `category`, `timestamp`, `new_game_plus`

- `tags`
`progression`, `platform`, `active_users`, `ng_plus`, `quest`

---

- `question 6`
What are the daily D1, D3, and D7 retention rates by player segment (recent registrants, regular existing players, winbackA/B/C) and platforms from December 10, 2024 to January 2, 2025? Output one row per date per platform per segment.

Segment definitions:
- recent registrants: registered within 7 days before start_date or during the period
- regular existing players: last active within 14 days before start_date (excluding recent registrants)
- winbackA: last active 2 weeks to 6 months ago
- winbackB: last active 6 months to 1 year ago
- winbackC: last active more than 1 year ago

- `sql`
```sql
WITH params AS (
  SELECT
    DATE '2024-12-10' AS start_date,
    DATE '2025-01-02' AS end_date
),
dwd_active AS (
  SELECT DISTINCT dtstatdate AS activity_date, openid, os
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
  -- Collapse DWM duplicates to one preferred row per openid per snapshot date.
  -- This matches the Q4 nonzero-priority rule before deriving user-level segment fields.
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
    ORDER BY CASE WHEN a.os = 0 THEN 1 ELSE 0 END ASC,
             a.register_date ASC
  ) = 1
),
user_profile AS (
  SELECT
    s.openid,
    MIN(s.register_date) AS register_date,
    MAX(
      CASE
        WHEN s.dtstatdate = DATE_SUB(p.start_date, INTERVAL 1 DAY)
        THEN s.last_active_date
      END
    ) AS last_active_date
  FROM dwm_profile_snapshot s
  CROSS JOIN params p
  GROUP BY s.openid
),
tagged_user AS (
  -- Freeze segment at period start using one deduplicated DWM profile per user.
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
  -- Daily active users during campaign, joined with user-level segment and per-cohort-date platform tagging.
  SELECT DISTINCT
    a.activity_date AS cohort_date,
    a.openid,
    t.segment,
    CASE
      WHEN a.os IN (11, 12) AND psn.psn_free_start_date <= a.activity_date THEN 'PSN Free'
      WHEN a.os IN (11, 12) THEN 'PSN Paid'
      WHEN a.os IN (2, 21) THEN 'Xbox'
      WHEN a.os = 5 THEN 'Steam'
      WHEN a.os NOT IN (2, 5, 11, 12, 21, 255) THEN 'Other'
    END AS platform
  FROM dwd_active a
  JOIN tagged_user t ON a.openid = t.openid
  LEFT JOIN psn_free_users psn ON a.openid = psn.openid
  CROSS JOIN params p
  WHERE a.activity_date BETWEEN p.start_date AND p.end_date
    AND t.segment IN ('recent registrants', 'regular existing players', 'winbackA', 'winbackB', 'winbackC')
),
retention_flag AS (
  SELECT
    c.cohort_date, c.segment, c.platform, c.openid,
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
  COUNT(DISTINCT openid)                                                    AS cohort_users,
  SAFE_DIVIDE(SUM(retained_d1), COUNT(DISTINCT openid))                    AS d1_retention_rate,
  SAFE_DIVIDE(SUM(retained_d3), COUNT(DISTINCT openid))                    AS d3_retention_rate,
  SAFE_DIVIDE(SUM(retained_d7), COUNT(DISTINCT openid))                    AS d7_retention_rate
FROM retention_flag
GROUP BY ALL
ORDER BY
  dtstatdate,
  CASE platform WHEN 'PSN Free' THEN 1 WHEN 'PSN Paid' THEN 2 WHEN 'Xbox' THEN 3 WHEN 'Steam' THEN 4 ELSE 5 END,
  CASE segment  WHEN 'recent registrants' THEN 1 WHEN 'regular existing players' THEN 2 WHEN 'winbackA' THEN 3 WHEN 'winbackB' THEN 4 WHEN 'winbackC' THEN 5 END;
```

- `tables`
`techland-tencent.dl2.dwd_dl2_player_active_d`
`techland-tencent.dl2.dwm_dl2_full_register_and_active_d_nologinchannel`
`loyal-polymer-136423.mongo_data_prod.dl2_ps_plus_players`

- `fields`
`dtstatdate`, `openid`, `os`, `register_date`, `cbitmap`, `lang_type`, `user_type`, `userId`, `purchaseDate`

- `tags`
`retention`, `cohort`, `segment`, `platform`, `daily`, `cbitmap`

---

- `question 7`
What are the player engagement and monetization metrics for DL2 players active during the non-event period from November 21 to December 9, 2024? Include two breakdown dimensions:
1. Activity layer (New / Retained / Returned) with user count, pay rate, and ARPPU.
2. Period DLP tier (No Topup / Tier1~4) based on topup within the period, with user count, pay rate, and ARPPU.
Output one row per (activity_layer, dlp_period_tier) combination, including subtotals per activity layer, subtotals per DLP tier, and a grand total row (all shown as "Overall").

Activity layer definition (based on the day before period start):
- New = user not found in DWM historical table, or register_date >= period start_date
- Retained = found in DWM historical table with login_days_last_30d > 0 (active in last 30 days before period)
- Returned = found in DWM historical table with login_days_last_30d = 0 (inactive in last 30 days, now returned)

Period DLP tier: based on cumulative topup_usd during the period (start_date to end_date):
No Topup = 0; Tier1 >0 and <=5; Tier2 >5 and <=20; Tier3 >20 and <=50; Tier4 >50

- `sql`
```sql
WITH params AS (
  SELECT
    DATE '2024-11-21' AS start_date,
    DATE '2024-12-09' AS end_date
),

-- Active users during the period
active_users AS (
  SELECT DISTINCT openid
  FROM `techland-tencent.dl2.dwd_dl2_player_active_d`
  CROSS JOIN params p
  WHERE dtstatdate BETWEEN p.start_date AND p.end_date
    AND os <> 255
),

-- Historical data from DWM table (day before period start) for activity layer classification
dwm_historical AS (
  SELECT * FROM (
    SELECT
      openid,
      PARSE_DATE('%Y%m%d', CAST(register_date AS STRING)) AS register_date,
      LENGTH(REGEXP_REPLACE(SUBSTR(cbitmap, 1, 30), '0', '')) AS login_days_last_30d,
      ROW_NUMBER() OVER (
        PARTITION BY openid
        ORDER BY CASE WHEN os = 0 THEN 1 ELSE 0 END ASC,
                 register_date ASC
      ) AS rn
    FROM `techland-tencent.dl2.dwm_dl2_full_register_and_active_d_nologinchannel`
    CROSS JOIN params p
    WHERE dtstatdate = DATE_SUB(p.start_date, INTERVAL 1 DAY)
      AND os != 255
      AND lang_type = '255'
      AND user_type = '255'
  )
  WHERE rn = 1
),

-- Period topup for DLP tier and ARPPU
period_topup AS (
  SELECT user AS openid, SUM(topup_usd) AS f_topup_usd_period
  FROM `techland-tencent.analytics_prod.ods_dl2_igc_d`
  CROSS JOIN params p
  WHERE dtstatdate BETWEEN p.start_date AND p.end_date
    AND topup_usd > 0 AND category = 'DL Points'
  GROUP BY user
),

-- Classify each user into activity layer and DLP tier
user_base AS (
  SELECT
    a.openid,
    CASE
      WHEN b.openid IS NULL OR b.register_date >= (SELECT start_date FROM params) THEN 'New'
      WHEN COALESCE(b.login_days_last_30d, 0) > 0 THEN 'Retained'
      ELSE 'Returned'
    END AS activity_layer,
    CASE
      WHEN COALESCE(pt.f_topup_usd_period, 0) = 0  THEN 'No Topup'
      WHEN pt.f_topup_usd_period <= 5               THEN 'Tier1'
      WHEN pt.f_topup_usd_period <= 20              THEN 'Tier2'
      WHEN pt.f_topup_usd_period <= 50              THEN 'Tier3'
      ELSE 'Tier4'
    END AS dlp_period_tier,
    COALESCE(pt.f_topup_usd_period, 0) AS f_topup_usd_period
  FROM active_users a
  LEFT JOIN dwm_historical b ON a.openid = b.openid
  LEFT JOIN period_topup pt  ON a.openid = pt.openid
),

-- Cross-dimensional aggregation using GROUPING SETS
-- Produces: each (activity_layer x dlp_period_tier) combo + subtotals + grand total
-- Use temporary aliases (al, dt) inside CTE to avoid BigQuery name conflict with GROUP BY columns
cross_agg AS (
  SELECT
    IF(GROUPING(activity_layer) = 1, 'Overall', activity_layer) AS al,
    IF(GROUPING(dlp_period_tier) = 1, 'Overall', dlp_period_tier) AS dt,
    COUNT(DISTINCT openid) AS user_count,
    SAFE_DIVIDE(COUNTIF(f_topup_usd_period > 0), COUNT(DISTINCT openid)) AS pay_rate,
    SAFE_DIVIDE(SUM(f_topup_usd_period), COUNTIF(f_topup_usd_period > 0)) AS arppu
  FROM user_base
  GROUP BY GROUPING SETS (
    (activity_layer, dlp_period_tier),  -- cross: New x Tier1, Retained x No Topup, ...
    (activity_layer),                   -- subtotal by activity layer
    (dlp_period_tier),                  -- subtotal by DLP tier
    ()                                  -- grand total
  )
)
SELECT
  al AS activity_layer,
  dt AS dlp_period_tier,
  user_count,
  pay_rate,
  arppu
FROM cross_agg
ORDER BY
  CASE al
    WHEN 'Overall' THEN 0 WHEN 'New' THEN 1 WHEN 'Retained' THEN 2 WHEN 'Returned' THEN 3
  END,
  CASE dt
    WHEN 'Overall' THEN 0 WHEN 'No Topup' THEN 1 WHEN 'Tier1' THEN 2
    WHEN 'Tier2' THEN 3 WHEN 'Tier3' THEN 4 WHEN 'Tier4' THEN 5
  END;
```

- `tables`
`techland-tencent.dl2.dwd_dl2_player_active_d`
`techland-tencent.dl2.dwm_dl2_full_register_and_active_d_nologinchannel`
`techland-tencent.analytics_prod.ods_dl2_igc_d`

- `fields`
`dtstatdate`, `openid`, `os`, `register_date`, `cbitmap`, `lang_type`, `user_type`, `topup_usd`, `category`

- `tags`
`activity_layer`, `dlp_tier`, `pay_rate`, `arppu`, `grouping_sets`, `monetization`

---

- `question 8`
What is the count of active PS users by PSN tier (PSN Free vs PSN Paid) across multiple events? For each event, classify PSN Free using that event's end date rather than each daily activity date. Output one row per event per PSN tier.

- `sql`
```sql
WITH events AS (
  SELECT 1 AS event_order, 'Halloween 2024' AS event_name,
         DATE '2024-11-06' AS ev_start, DATE '2024-11-25' AS ev_end
  UNION ALL
  SELECT 2 AS event_order, 'Winter Tales 2024' AS event_name,
         DATE '2024-12-10' AS ev_start, DATE '2025-01-02' AS ev_end
),
psn_free_users AS (
  SELECT
    userId AS openid,
    GREATEST(DATE '2024-11-19', MIN(DATE(purchaseDate))) AS psn_free_start_date
  FROM `loyal-polymer-136423.mongo_data_prod.dl2_ps_plus_players`
  GROUP BY 1
),
psn_free_by_event AS (
  -- For multi-event comparisons, classify PSN tier once per event using that event's ev_end.
  -- Do not classify PSN Free by each dtstatdate inside the event.
  SELECT DISTINCT
    e.event_name,
    p.openid
  FROM events e
  JOIN psn_free_users p
    ON p.psn_free_start_date <= e.ev_end
),
event_ps_active_users AS (
  SELECT DISTINCT
    e.event_order,
    e.event_name,
    a.openid
  FROM events e
  JOIN `techland-tencent.dl2.dwd_dl2_player_active_d` a
    ON a.dtstatdate BETWEEN e.ev_start AND e.ev_end
  WHERE a.os IN (11, 12)
)
SELECT
  a.event_order,
  a.event_name,
  CASE
    WHEN f.openid IS NOT NULL THEN 'PSN Free'
    ELSE 'PSN Paid'
  END AS psn_tier,
  COUNT(DISTINCT a.openid) AS active_users
FROM event_ps_active_users a
LEFT JOIN psn_free_by_event f
  ON a.event_name = f.event_name
 AND a.openid = f.openid
GROUP BY 1, 2, 3
ORDER BY 1, 3;
```

- `tables`
`techland-tencent.dl2.dwd_dl2_player_active_d`
`loyal-polymer-136423.mongo_data_prod.dl2_ps_plus_players`

- `fields`
`dtstatdate`, `openid`, `os`, `userId`, `purchaseDate`

- `tags`
`event_compare`, `psn_tier`, `active_users`, `multi_event`, `event_end`

