CREATE TABLE IF NOT EXISTS `lufeng-demo.tencent_game.dim_quest_objective_info`
(
  quest_order           FLOAT64 OPTIONS(description="Most important field. Quest order in main-story flow. Thresholds: >=1 Prolog, >=4 Oldtown, >=11 Citycenter, >=21 Finished."),
  quest_id              STRING  OPTIONS(description="Quest primary key; join to quests.quest_id."),
  eng_quest_name        STRING  OPTIONS(description="English quest name."),
  alterntive_quest_name STRING  OPTIONS(description="Alternate quest name (field name has a typo for 'alternative')."),
  quest_type            STRING  OPTIONS(description="Quest type."),
  story_part            STRING  OPTIONS(description="Story chapter / stage."),
  objective_id          STRING  OPTIONS(description="Objective primary key."),
  obj_name              STRING  OPTIONS(description="Objective name."),
  obj_order             FLOAT64 OPTIONS(description="Objective order within its quest."),
  remarks               STRING  OPTIONS(description="Remarks / notes field.")
)
OPTIONS(
  description="Quest/objective dimension table. Provides quest_order and obj_order for main-story progression bucketization (Prolog/Oldtown/Citycenter/Finished)."
);
