columns:
- name: dtstatdate
  description: "Snapshot / partition date for the record; commonly used as the reporting date."
- name: os
  description: "Platform / OS code. 11,12 are commonly used for PlayStation. `os = 255` indicates an ALL/total row (not broken down by OS). For OS breakdown queries, filter `os != 255`. For overall totals (no OS breakdown), use `os = 255` when appropriate."
- name: game_code
  description: ""
- name: openid
  description: "User identifier used for distinct user counts (e.g., MAU)."
- name: zone_id
  description: ""
- name: login_country_code
  description: "Country code observed at login."
- name: ilevel
  description: ""
- name: register_date
  description: "User registration date (often stored as YYYYMMDD)."
- name: lang_type
  description: ""
- name: user_type
  description: ""
- name: login_count
  description: "Login count for the reporting period represented by the snapshot."
- name: online_time
  description: "Online time for the reporting period represented by the snapshot."
- name: total_login_count
  description: "Cumulative login count as of dtstatdate."
- name: total_online_time
  description: "Cumulative online time as of dtstatdate."
- name: total_login_days
  description: "Cumulative distinct login days as of dtstatdate."
- name: cbitmap
  description: "Activity bitmap string used to check whether the user was active within a date range via SUBSTR/INSTR patterns."
- name: cbitmap_reverse
  description: "Reverse-ordered activity bitmap used for retention-style checks via SUBSTR offsets."
