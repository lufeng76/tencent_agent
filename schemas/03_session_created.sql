CREATE TABLE IF NOT EXISTS `lufeng-demo.tencent_game.session_created`
(
  version          INT64     OPTIONS(description="Game version."),
  user             STRING    OPTIONS(description="User primary key; corresponds to openid in DWD/DWM tables."),
  platform         STRING    OPTIONS(description="Platform string reported by telemetry."),
  realease_level   STRING    OPTIONS(description="Release level (field name is intentionally misspelled upstream)."),
  session          STRING    OPTIONS(description="Game session identifier (ID of each save slot)."),
  map_name         STRING    OPTIONS(description="Name of the currently loaded map."),
  timestamp        TIMESTAMP OPTIONS(description="Event time; core time field and partition field."),
  timeAbsolute     INT64     OPTIONS(description="Absolute time since app start; can be ignored."),
  timePlayed       INT64     OPTIONS(description="Time played within the current session; can be ignored."),
  current_version  INT64     OPTIONS(description="Current version; can be ignored."),
  file_date        STRING    OPTIONS(description="Raw data file date (PLS side); can be ignored."),
  platform_detail  STRING    OPTIONS(description="Platform sub-version / detail; can be ignored."),
  difficulty       INT64     OPTIONS(description="Difficulty level (values: 1, 2, 3, 4, 5)."),
  new_game_plus    BOOL      OPTIONS(description="TRUE if this session is a New Game Plus (NG+) session."),
  modded_game      BOOL      OPTIONS(description="TRUE if the game is modded."),
  file_ts          TIMESTAMP OPTIONS(description="PLS timestamp; can be ignored."),
  event_counter    NUMERIC   OPTIONS(description="User-level event counter."),
  timeAbsolute_v2  NUMERIC   OPTIONS(description="In-game time v2; can be ignored."),
  timePlayed_v2    NUMERIC   OPTIONS(description="Cumulative seconds played. Has NULL ranges, sentinel values, and long-tail outliers — handle with care."),
  session_id       STRING    OPTIONS(description="Session id from network layer; can be ignored."),
  build_CL         STRING    OPTIONS(description="Sentry build CL."),
  build_stage      STRING    OPTIONS(description="Sentry build stage."),
  release          STRING    OPTIONS(description="Sentry release identifier."),
  environment      STRING    OPTIONS(description="Sentry environment."),
  build_name       STRING    OPTIONS(description="Sentry build name."),
  timeAbsolute_v3  STRING    OPTIONS(description="Absolute-time field v3; can be ignored.")
)
PARTITION BY DATE(timestamp)
OPTIONS(
  description="Session creation / game-start events. Used for NG+ identification and session-level analysis."
);
