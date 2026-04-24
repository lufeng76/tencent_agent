CREATE TABLE IF NOT EXISTS `lufeng-demo.tencent_game.dwd_dl2_player_active_d`
(
  game_code    STRING  OPTIONS(description="Game code; can be ignored."),
  dtstatdate   DATE    OPTIONS(description="Activity date and partition field. Use DATE_TRUNC(dtstatdate, MONTH) for monthly rollups."),
  openid       STRING  OPTIONS(description="User primary key. Use COUNT(DISTINCT openid) for DAU/MAU."),
  session      STRING  OPTIONS(description="Game session identifier (ID of each save slot)."),
  country_code STRING  OPTIONS(description="Country code observed at activity time."),
  os           INT64   OPTIONS(description="Platform code: 11/12=PlayStation, 2/21=Xbox, 5=Steam, 255=ALL aggregate (exclude from standard breakdown), other values=Other."),
  lang_type    STRING  OPTIONS(description="Language slice; can be ignored."),
  level_max    INT64   OPTIONS(description="Highest level reached by the user on that day."),
  login_times  INT64   OPTIONS(description="Number of logins on that day."),
  online_time  INT64   OPTIONS(description="Online/play time in seconds. Use SUM(online_time)/3600.0 for hours."),
  zone_id      INT64   OPTIONS(description="Zone/shard identifier; can be ignored."),
  channelid    INT64   OPTIONS(description="Channel ID; can be ignored."),
  device_id    INT64   OPTIONS(description="Device ID; can be ignored."),
  client_ip    STRING  OPTIONS(description="Client IP; can be ignored."),
  role_id      INT64   OPTIONS(description="Role ID; can be ignored.")
)
PARTITION BY dtstatdate
OPTIONS(
  description="Primary daily player activity fact table. Used for DAU/MAU/AU, playtime, and platform breakdowns. Preferred over DWM for long-range activity analysis."
);
