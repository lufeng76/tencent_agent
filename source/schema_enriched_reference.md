# kb_snapshot_2604 Enhanced Schema Reference

## Document Purpose

This document is a **consolidated enhanced reference** for the 7 tables under `thoth/staging/notes/kb_snapshot_2604/schema/`. Due to historical reasons, the data used in this project contains many redundant and inconsistent fields.


## I. Overview

### Partitioning and Data Size   

- **Partitioning ** :
  - `dl2_ps_plus_players`: `DAY` partitioned by `conversionDate` (**not** `purchaseDate`)
  - `quests`: `DAY` partitioned by `timestamp`
  - `session_created`: `DAY` partitioned by `timestamp`
  - `ods_dl2_igc_d`: `DAY` partitioned by `dtstatdate`
  - `dwd_dl2_player_active_d`: `DAY` partitioned by `dtstatdate`
  - `dwm_dl2_full_register_and_active_d_nologinchannel`: `DAY` partitioned by `dtstatdate`, clustered by `os`
  - `dim_quest_objective_info`: unpartitioned

- **Relative data volume ** :
  - `dwm_dl2_full_register_and_active_d_nologinchannel`: ~35.39B rows / ~46,076.674 GiB, by far the largest table in this set
  - `quests`: ~9.32B rows / ~2,295.05 GiB, also very large
  - `session_created`: ~166.71M rows / ~23.73 GiB
  - `dwd_dl2_player_active_d`: ~169.36M rows / ~22.405 GiB
  - `ods_dl2_igc_d`: ~8.14M rows / ~1.402 GiB
  - `dl2_ps_plus_players`: ~2.09M rows / ~0.175 GiB
  - `dim_quest_objective_info`: ~1.5K rows / ~0 GiB


### Unified Date Range Used in This Project

- **Global min date**: `2024-01-01`
- **Global max date**: `2026-01-24`

Note: this range is the **maximum combined coverage** already used by the tables and SQL scenarios appearing in this document. Therefore, the rest of the document no longer repeats date-range conventions at the table level.


### Mapping

- `techland-tencent.dl2.dwd_dl2_player_active_d.openid`
- `techland-tencent.dl2.dwm_dl2_full_register_and_active_d_nologinchannel.openid`
- `loyal-polymer-136423.mongo_data_prod.dl2_ps_plus_players.userId`
- `loyal-polymer-136423.telemetry_dl2_prod.quests.user`
- `loyal-polymer-136423.telemetry_dl2_prod.session_created.user`
- `techland-tencent.analytics_prod.ods_dl2_igc_d.user`

In project SQL, the fields above are usually treated as the same user key.

### Quest Dimension Mapping

- `loyal-polymer-136423.telemetry_dl2_prod.quests.quest_id`
- `techland-tencent.dl2.dim_quest_objective_info.quest_id`

In this project, main-story progression analysis usually joins event tables to the quest dimension table through `quest_id`, and then reads `quest_order` / `obj_order`.

### Stable Derived Platform Buckets

The most stable derived platform enums in this project are:

- `PSN Free`
- `PSN Paid`
- `Xbox`
- `Steam`
- `Other`
- Some aggregate questions also include `Overall`

Common platform CASE:

```sql
CASE
  WHEN os IN (11, 12) AND psn_free_start_date <= event_date THEN 'PSN Free'
  WHEN os IN (11, 12) THEN 'PSN Paid'
  WHEN os IN (2, 21) THEN 'Xbox'
  WHEN os = 5 THEN 'Steam'
  WHEN os NOT IN (2, 5, 11, 12, 21, 255) THEN 'Other'
END
```

## II. Enhanced Table Notes

## 1. `loyal-polymer-136423.mongo_data_prod.dl2_ps_plus_players`

### What This Table Records

The game had a **PS Plus free-play campaign** on **PlayStation**. This table is used to record users' free-play eligibility on PlayStation.

- `PSN Free`: users in the PS membership free-play period
- `PSN Paid`: other PlayStation users who actually purchased the product

Reference: [Official announcement](https://dyinglightgame.com/news/dying-light-2-stay-human-joins-playstation-plus-with-ps5-pro-support#:~:text=Support-,Dying%20Light%202:%20Stay%20Human%20Joins%20PlayStation,with%20PlayStation%205%20Pro%20Support&text=Exciting%20news%20for%20PlayStation%20players,Extra%20and%20Premium%20Game%20Catalog.)

### Field Dictionary

- `userId` (`STRING`): User primary key. Aligned with `openid` / `user` in this project.
- `platform` (`STRING`): Platform string.
- `productId` (`STRING`): Product / entitlement SKU.
- `createdAt` (`TIMESTAMP`): Record creation / ingestion time. The project has **explicitly concluded that it should not** replace `purchaseDate` when determining PSN Free eligibility.
- `conversionDate` (`TIMESTAMP`): Conversion time; invalid field, all `NULL`.
- `purchaseDate` (`TIMESTAMP`): **The most important field**. The project treats it as the business-effective time for entitlement / PSN Free identity; `MIN(DATE(purchaseDate))` is usually used as the first time the user became PSN Free.
- `expirationDate` (`TIMESTAMP`): Entitlement expiration time. Briefly noted only.
- `entitlementId` (`STRING`): Entitlement primary key. Similar to an SKU; can be ignored.

---

## 2. `loyal-polymer-136423.telemetry_dl2_prod.quests`

### What This Table Records

This table is a **quest / objective telemetry event table**. It records player events related to quests and objectives in DL2, for example:

- The triggering of a quest / objective
- A quest state transition
- Context information for a quest process segment

Its most important uses in this project are:

- Joining with `dim_quest_objective_info` to calculate main-story progression
- Identifying whether the player is in `Prolog / Oldtown / Citycenter / Finished`
- Using `timePlayed_v2` as a **cumulative-seconds** gameplay-time reference source

### Project-confirmed Enums / Business Semantics

- `category`: examples given in the schema are
  - `main`
  - `side`
  - `facility`
  Stable project SQL usage is `category = 'Main'`
- `state`: examples given in the schema are
  - `started`
  - `completed`
  - `failed`

### Field Dictionary

- `version` (`INTEGER`): Game version.
- `user` (`STRING`): User primary key, corresponding to `openid` in other tables.
- `platform` (`STRING`): Platform string reported by telemetry.
- `realease_level` (`STRING`): Upstream field name appears misspelled (should be `release_level`).
- `session` (`STRING`): Game session identifier; the schema describes it as “the ID of each save slot”.
- `map_name` (`STRING`): Name of the currently loaded map.
- `timestamp` (`TIMESTAMP`): Event time; the core time field in the `quests` table.
- `timeAbsolute` (`INTEGER`): Absolute time accumulated since app start; can be ignored.
- `timePlayed` (`INTEGER`): Time played within the current session; can be ignored.
- `current_version` (`INTEGER`): Current version; can be ignored.
- `file_date` (`STRING`): Date when the raw data file was generated on the PLS side; can be ignored.
- `platform_detail` (`STRING`): Platform sub-version / platform detail info; can be ignored.
- `day_time` (`FLOAT`): In-game time, position within a day `(0-1)`; can be ignored.
- `number_of_players` (`INTEGER`): Number of players in the current session; can be ignored.
- `category` (`STRING`): Quest category. Known examples include `main / side / facility`; main-story analysis in this project uses `Main`.
- `quest_name` (`STRING`): Quest name.
- `quest_id` (`STRING`): Quest primary key, used to join `dim_quest_objective_info`.
- `objective_name` (`STRING`): Objective name.
- `objective_id` (`STRING`): Objective primary key.
- `state` (`STRING`): Quest state. Known examples: `started / completed / failed`.
- `file_ts` (`TIMESTAMP`): PLS timestamp; can be ignored.
- `event_counter` (`NUMERIC`): User-level event counter.
- `timeAbsolute_v2` (`NUMERIC`): In-game time; can be ignored.
- `timePlayed_v2` (`NUMERIC`): **Needs special attention**. Cumulative seconds, but has `NULL` ranges, sentinel values, and extreme long-tail outliers.
- `session_id` (`STRING`): Session id added by the network layer; can be ignored.
- `timeAbsolute_v3` (`STRING`): New absolute-time field version; can be ignored.

---

## 3. `loyal-polymer-136423.telemetry_dl2_prod.session_created`

### What This Table Records

This table records **session creation / game-start events**. Its most important uses in this project are:

- Identifying whether a player has enabled `NG+` (New Game Plus)
- Counting the number of `NG+` occurrences within a time window

### Common Joins / Filters / Derived Usage

- Common join: `session_created.user = openid`
- Common filter: `DATE(timestamp) BETWEEN p.start_date AND p.end_date`
- Common derived metric: `COUNTIF(new_game_plus = TRUE) AS ngp_cnt`

### Project-confirmed Enums / Business Semantics

- `new_game_plus`: boolean field; `TRUE` means an NG+ session
- `modded_game`: boolean field indicating whether the game is modded
- `difficulty`: has values, but the project does not yet have a stable mapping table

### Field Dictionary

- `version` (`INTEGER`): Game version.
- `user` (`STRING`): User primary key, corresponding to `openid` in other tables.
- `platform` (`STRING`): Platform string reported by telemetry.
- `realease_level` (`STRING`): Upstream field name appears misspelled (should be `release_level`).
- `session` (`STRING`): Game session identifier; the schema describes it as “the ID of each save slot”.
- `map_name` (`STRING`): Name of the currently loaded map.
- `timestamp` (`TIMESTAMP`): Event time; the core time field in this table.
- `timeAbsolute` (`INTEGER`): Absolute time accumulated since app start; can be ignored.
- `timePlayed` (`INTEGER`): Time played within the current session; can be ignored.
- `current_version` (`INTEGER`): Current version; can be ignored.
- `file_date` (`STRING`): Date when the raw data file was generated on the PLS side; can be ignored.
- `platform_detail` (`STRING`): Platform sub-version / platform detail info; can be ignored.
- `difficulty` (`INTEGER`): Difficulty field, with values `1, 2, 3, 4, 5`.
- `new_game_plus` (`BOOLEAN`): **Key field**. Whether the session is an NG+ session; the project directly uses `COUNTIF(new_game_plus = TRUE)` to count NG+ sessions.
- `modded_game` (`BOOLEAN`): Whether the game is modded.
- `file_ts` (`TIMESTAMP`): PLS timestamp; can be ignored.
- `event_counter` (`NUMERIC`): User-level event counter.
- `timeAbsolute_v2` (`NUMERIC`): In-game time; can be ignored.
- `timePlayed_v2` (`NUMERIC`): **Needs special attention**. Cumulative seconds, but has `NULL` ranges, sentinel values, and extreme long-tail outliers.
- `session_id` (`STRING`): Session id added by the network layer; can be ignored.
- `build_CL` (`STRING`): Sentry build CL.
- `build_stage` (`STRING`): Sentry build stage.
- `release` (`STRING`): Sentry release identifier.
- `environment` (`STRING`): Sentry environment.
- `build_name` (`STRING`): Sentry build name.
- `timeAbsolute_v3` (`STRING`): New absolute-time field version; can be ignored.

---

## 4. `techland-tencent.analytics_prod.ods_dl2_igc_d`

### What This Table Records

This table stores in-game top-up and item purchase facts, i.e. an **IGC / DL Points / item-and-top-up fact table**. For current use cases, only in-game top-up matters, i.e. `category = 'DL Points'`.

### Field Dictionary

- `dtstatdate` (`DATE`): Daily date granularity; also the partition field.
- `ts_timestamp` (`TIMESTAMP`): Finer-grained timestamp.
- `category` (`STRING`): Business category field. The schema mentions `bundle/vc`; project analysis commonly uses `category = 'DL Points'` to identify top-up facts.
- `title` (`STRING`): Item / product name.
- `user` (`STRING`): User primary key, corresponding to `openid` in other tables.
- `transaction_country` (`STRING`): Country of top-up transaction.
- `spend_igc` (`INTEGER`): Amount of IGC spent; can be ignored.
- `topup_igc` (`INTEGER`): Amount of IGC topped up; can be ignored.
- `free_igc` (`INTEGER`): Amount of free IGC obtained; can be ignored.
- `topup_usd` (`FLOAT`): USD value of the top-up; the core field for payer / pay rate / ARPPU analysis.
- `bundle_cnt` (`INTEGER`): Number of bundle purchases; can be ignored.
- `igc_cnt` (`INTEGER`): Number of IGC top-up events; can be ignored.
- `price` (`FLOAT`): Item price; can be ignored.
- `dt_release_date` (`DATE`): Release date. Item/content release date in project context; can be ignored.
- `acc_spend_igc` (`INTEGER`): Cumulative IGC spent; can be ignored.
- `acc_topup_igc` (`INTEGER`): Cumulative IGC topped up; can be ignored.
- `acc_free_igc` (`INTEGER`): Cumulative free IGC; can be ignored.
- `acc_topup_usd` (`FLOAT`): Cumulative USD top-up value; can be ignored.
- `topup_usd_remove_platform_fee` (`FLOAT`): USD top-up value after removing platform fees; can be ignored.

---

## 5. `techland-tencent.dl2.dim_quest_objective_info`

### What This Table Records

This is a **quest/objective dimension table**. It maps quest events into sortable, stage-based business dimensions. Its most important roles in this project are:

- Providing `quest_order`
- Providing `obj_order`
- Supporting main-story progression bucketization

Reference: `https://www.ign.com/wikis/dying-light-2/walkthrough`

### Common Joins / Filters / Derived Usage

- Common join: `dim_quest_objective_info.quest_id = quests.quest_id`
- Rarely filtered directly as a standalone table
- Most common usage: `MAX(quest_order)`

### Project-confirmed Business Semantics

Main-story stage segmentation in this project almost always relies on `quest_order` thresholds:

- `quest_order >= 1` → `Prolog`
- `quest_order >= 4` → `Oldtown`
- `quest_order >= 11` → `Citycenter`
- `quest_order >= 21` → `Finished`

### Field Dictionary

- `quest_order` (`FLOAT`): **The most important field**. The order of the quest in the main-story / quest flow, used to define the player's highest progression.
- `quest_id` (`STRING`): Quest primary key, used to join the `quests` event table.
- `eng_quest_name` (`STRING`): English quest name.
- `alterntive_quest_name` (`STRING`): Alternate / secondary quest name. The field name itself contains a typo in `alternative`.
- `quest_type` (`STRING`): Quest type. The project does not yet have a direct enum definition for it.
- `story_part` (`STRING`): Story chapter. The project does not yet have a direct enum definition, but based on segmentation habits it may relate to stages such as Prolog / Oldtown / Citycenter.
- `objective_id` (`STRING`): Objective primary key.
- `obj_name` (`STRING`): Objective name.
- `obj_order` (`FLOAT`): Objective order.
- `remarks` (`STRING`): Remarks field.

---

## 6. `techland-tencent.dl2.dwd_dl2_player_active_d`

### What This Table Records

This is the most important **daily player activity fact table** in the project.

It records:

- Whether a given user was active on a given day
- Which `os` the activity occurred on
- That day's `online_time`
- Other daily attributes such as login counts, level, and country

Almost all DAU / MAU / AU / playtime / event-period platform analyses in this project are built around it. It is also the project's explicitly recommended **primary table for long-range activity analysis**.

### Project-confirmed Important Conclusions

- For long-range DAU / MAU / active-user metrics, this table is the **preferred source**.
- For cumulative playtime, project research supports:
  - `SUM(dwd.online_time)` is closer to true in-window cumulative playtime than the DWM snapshot-delta approach.
- DWD does **not** have the same large-scale historical `os=0` pollution found in DWM.
- However, in some queries, `os=0` is still treated as a low-priority fuzzy platform code: if the same user-day also has a non-zero `os`, the `os=0` row is excluded.

### Project-confirmed `os` Enum Semantics

- `11`, `12` → PlayStation
- `2`, `21` → Xbox
- `5` → Steam
- `255` → Aggregate / ALL row; should not be included in standard platform breakdowns
- Other values → Usually mapped to `Other`
- `0` → Fuzzy / low-priority platform code; not the main issue in DWD, but if it coexists with a real platform on the same user-day, it is usually deprioritized

### Field Dictionary

- `game_code` (`STRING`): Game code; can be ignored.
- `dtstatdate` (`DATE`): **The most important field**. Activity date and partition field; also the main time axis for daily/monthly active-user analysis.
- `openid` (`STRING`): User primary key, used for distinct active counts and joins to other tables.
- `session` (`STRING`): Game session identifier; the schema describes it as “the ID of each save slot”.
- `country_code` (`STRING`): Country code observed at activity time.
- `os` (`INTEGER`): **Key platform code**. Enum semantics are listed above.
- `lang_type` (`STRING`): Language slice field; can be ignored.
- `level_max` (`INTEGER`): Highest level observed for the user on that day.
- `login_times` (`INTEGER`): Number of logins on that day.
- `online_time` (`INTEGER`): **Core field**. Online / play time for that day; the project often uses `SUM(online_time) / 3600.0` to convert it into hours.
- `zone_id` (`INTEGER`): Zone / shard identifier; can be ignored.
- `channelid` (`INTEGER`): Channel ID; can be ignored.
- `device_id` (`INTEGER`): Device ID or device-type identifier; can be ignored.
- `client_ip` (`STRING`): Client IP; can be ignored.
- `role_id` (`INTEGER`): Role ID; can be ignored.

---

## 7. `techland-tencent.dl2.dwm_dl2_full_register_and_active_d_nologinchannel`

### What This Table Records

This is a **daily user snapshot / registration-and-activity profile table**.

Its difference from DWD is:

- DWD is more like **fact detail / daily activity facts**
- DWM is more like a **snapshot of user state on a given day**

### Additional Notes for This Project

- `os = 0` is a known flaw case in DWM. It should be treated as a fallback / bad platform value rather than a real platform. In practice it can create pseudo-multi-platform combinations and distort platform attribution.
- DWM is effectively a roll-up / snapshot layer relative to DWD. Because platform attribution in DWM already has quality issues, platform-level results between DWM and DWD may be inconsistent.
- For each partition date, DWM records **all players in the snapshot**, regardless of whether the player is active on that day. Therefore each partition is relatively large in data volume compared with daily activity facts.

### Project-confirmed `os` Enum Semantics

- `11`, `12` → PlayStation
- `2`, `21` → Xbox
- `5` → Steam
- `255` → Aggregate / ALL row
- `0` → flawed / fallback platform code
- Other values → Usually mapped to `Other`

### Field Dictionary

- `dtstatdate` (`DATE`): **Snapshot date**. It means this row describes the user's state as observed on that day.
- `os` (`INTEGER`): Platform code. `255` is the aggregate row. `0` is a flawed / fallback platform value and should not be treated as a real platform bucket.
- `game_code` (`STRING`): Game code; can be ignored.
- `openid` (`STRING`): User primary key.
- `zone_id` (`INTEGER`): Zone / shard identifier; can be ignored.
- `login_country_code` (`STRING`): Country code observed at login, e.g. `CN`, `US`, `JP`.
- `ilevel` (`INTEGER`): Character / player level.
- `register_date` (`INTEGER`): **Key field**. User registration date, usually stored as an integer in `YYYYMMDD` format and needs `PARSE_DATE` before use.
- `lang_type` (`STRING`): Language slice field; commonly filtered as `lang_type = '255'`, can be ignored.
- `user_type` (`STRING`): User-type slice field; commonly filtered as `user_type = '255'`, can be ignored.
- `login_count` (`INTEGER`): Login count for the current statistical period.
- `online_time` (`INTEGER`): Online time for the current statistical period.
- `total_login_count` (`INTEGER`): Cumulative login count as of `dtstatdate`.
- `total_online_time` (`INTEGER`): Cumulative online time as of `dtstatdate`; the project once tried to use it for snapshot-delta playtime.
- `total_login_days` (`INTEGER`): Cumulative login days as of `dtstatdate`.
- `cbitmap` (`STRING`): **Key field**. Activity bitmap, length 180; from registration onward, each day's activity bit is `1` if active, otherwise `0`.
- `cbitmap_reverse` (`STRING`): Reverse bitmap, length 180; from the most recent date backward, each day's activity bit is `1` if active, otherwise `0`.
