CREATE TABLE IF NOT EXISTS `lufeng-demo.tencent_game.dwm_dl2_full_register_and_active_d_nologinchannel`
(
  dtstatdate        DATE    OPTIONS(description="Snapshot date and partition field."),
  os                INT64   OPTIONS(description="Platform code (cluster field): 11/12=PlayStation, 2/21=Xbox, 5=Steam, 255=ALL aggregate, 0=flawed/fallback — exclude from real platform breakdowns."),
  game_code         STRING  OPTIONS(description="Game code; can be ignored."),
  openid            STRING  OPTIONS(description="User primary key."),
  zone_id           INT64   OPTIONS(description="Zone/shard identifier; can be ignored."),
  login_country_code STRING OPTIONS(description="Country code at login (e.g. CN, US, JP)."),
  ilevel            INT64   OPTIONS(description="Character/player level."),
  register_date     INT64   OPTIONS(description="User registration date as integer YYYYMMDD. Use PARSE_DATE('%Y%m%d', CAST(register_date AS STRING)) before date math."),
  lang_type         STRING  OPTIONS(description="Language slice; commonly filtered as lang_type = '255'; can be ignored."),
  user_type         STRING  OPTIONS(description="User-type slice; commonly filtered as user_type = '255'; can be ignored."),
  login_count       INT64   OPTIONS(description="Login count for the reporting period."),
  online_time       INT64   OPTIONS(description="Online time for the reporting period."),
  total_login_count INT64   OPTIONS(description="Cumulative login count as of dtstatdate."),
  total_online_time INT64   OPTIONS(description="Cumulative online time as of dtstatdate."),
  total_login_days  INT64   OPTIONS(description="Cumulative distinct login days as of dtstatdate."),
  cbitmap           STRING  OPTIONS(description="Activity bitmap (length 180) from registration; '1'=active day. Use SUBSTR/INSTR for date-range activity checks."),
  cbitmap_reverse   STRING  OPTIONS(description="Reverse activity bitmap (length 180) from most recent date; use SUBSTR offsets for retention-style checks.")
)
PARTITION BY dtstatdate
CLUSTER BY os
OPTIONS(
  description="Daily user snapshot / registration-and-activity profile table. Largest table (~35B rows). os=0 is a known flaw; os=255 is the ALL-platform aggregate row."
);
