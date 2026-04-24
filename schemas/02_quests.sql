CREATE TABLE IF NOT EXISTS `lufeng-demo.tencent_game.quests`
(
  version           INT64     OPTIONS(description="Game version."),
  user              STRING    OPTIONS(description="User primary key; corresponds to openid in DWD/DWM tables."),
  platform          STRING    OPTIONS(description="Platform string reported by telemetry."),
  realease_level    STRING    OPTIONS(description="Release level (field name is intentionally misspelled upstream)."),
  session           STRING    OPTIONS(description="Game session identifier (ID of each save slot)."),
  map_name          STRING    OPTIONS(description="Name of the currently loaded map."),
  timestamp         TIMESTAMP OPTIONS(description="Event time; core time field and partition field."),
  timeAbsolute      INT64     OPTIONS(description="Absolute time since app start; can be ignored."),
  timePlayed        INT64     OPTIONS(description="Time played within the current session; can be ignored."),
  current_version   INT64     OPTIONS(description="Current version; can be ignored."),
  file_date         STRING    OPTIONS(description="Raw data file date (PLS side); can be ignored."),
  platform_detail   STRING    OPTIONS(description="Platform sub-version / detail; can be ignored."),
  day_time          FLOAT64   OPTIONS(description="In-game time of day (0-1); can be ignored."),
  number_of_players INT64     OPTIONS(description="Players in the current session; can be ignored."),
  category          STRING    OPTIONS(description="Quest category: main / side / facility. Main-story analysis uses category = 'Main'."),
  quest_name        STRING    OPTIONS(description="Quest name."),
  quest_id          STRING    OPTIONS(description="Quest primary key; join to dim_quest_objective_info.quest_id."),
  objective_name    STRING    OPTIONS(description="Objective name."),
  objective_id      STRING    OPTIONS(description="Objective primary key."),
  state             STRING    OPTIONS(description="Quest state: started / completed / failed."),
  file_ts           TIMESTAMP OPTIONS(description="PLS timestamp; can be ignored."),
  event_counter     NUMERIC   OPTIONS(description="User-level event counter."),
  timeAbsolute_v2   NUMERIC   OPTIONS(description="In-game time v2; can be ignored."),
  timePlayed_v2     NUMERIC   OPTIONS(description="Cumulative seconds played. Has NULL ranges, sentinel values, and long-tail outliers — handle with care."),
  session_id        STRING    OPTIONS(description="Session id from network layer; can be ignored."),
  timeAbsolute_v3   STRING    OPTIONS(description="Absolute-time field v3; can be ignored.")
)
PARTITION BY DATE(timestamp)
OPTIONS(
  description="Quest/objective telemetry event table. Used for main-story progression and timePlayed_v2 playtime analysis."
);
