#!/bin/bash
# Load all mock CSV data into BigQuery tables in lufeng-demo.tencent_game
# Truncates each table before loading.

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT="lufeng-demo"
DATASET="tencent_game"

declare -A TABLE_MAP
TABLE_MAP=(
  ["dim_quest_objective_info"]="quest_order:FLOAT,quest_id:STRING,eng_quest_name:STRING,alterntive_quest_name:STRING,quest_type:STRING,story_part:STRING,objective_id:STRING,obj_name:STRING,obj_order:FLOAT,remarks:STRING"
  ["dl2_ps_plus_players"]="userId:STRING,platform:STRING,productId:STRING,createdAt:TIMESTAMP,conversionDate:TIMESTAMP,purchaseDate:TIMESTAMP,expirationDate:TIMESTAMP,entitlementId:STRING"
  ["dwd_dl2_player_active_d"]="game_code:STRING,dtstatdate:DATE,openid:STRING,session:STRING,country_code:STRING,os:INTEGER,lang_type:STRING,level_max:INTEGER,login_times:INTEGER,online_time:INTEGER,zone_id:INTEGER,channelid:INTEGER,device_id:INTEGER,client_ip:STRING,role_id:INTEGER"
  ["dwm_dl2_full_register_and_active_d_nologinchannel"]="dtstatdate:DATE,os:INTEGER,game_code:STRING,openid:STRING,zone_id:INTEGER,login_country_code:STRING,ilevel:INTEGER,register_date:INTEGER,lang_type:STRING,user_type:STRING,login_count:INTEGER,online_time:INTEGER,total_login_count:INTEGER,total_online_time:INTEGER,total_login_days:INTEGER,cbitmap:STRING,cbitmap_reverse:STRING"
  ["quests"]="version:INTEGER,user:STRING,platform:STRING,realease_level:STRING,session:STRING,map_name:STRING,timestamp:TIMESTAMP,timeAbsolute:INTEGER,timePlayed:INTEGER,current_version:INTEGER,file_date:STRING,platform_detail:STRING,day_time:FLOAT,number_of_players:INTEGER,category:STRING,quest_name:STRING,quest_id:STRING,objective_name:STRING,objective_id:STRING,state:STRING,file_ts:TIMESTAMP,event_counter:NUMERIC,timeAbsolute_v2:NUMERIC,timePlayed_v2:NUMERIC,session_id:STRING,timeAbsolute_v3:STRING"
  ["session_created"]="version:INTEGER,user:STRING,platform:STRING,realease_level:STRING,session:STRING,map_name:STRING,timestamp:TIMESTAMP,timeAbsolute:INTEGER,timePlayed:INTEGER,current_version:INTEGER,file_date:STRING,platform_detail:STRING,difficulty:INTEGER,new_game_plus:BOOLEAN,modded_game:BOOLEAN,file_ts:TIMESTAMP,event_counter:NUMERIC,timeAbsolute_v2:NUMERIC,timePlayed_v2:NUMERIC,session_id:STRING,build_CL:STRING,build_stage:STRING,release:STRING,environment:STRING,build_name:STRING,timeAbsolute_v3:STRING"
  ["ods_dl2_igc_d"]="dtstatdate:DATE,ts_timestamp:TIMESTAMP,category:STRING,title:STRING,user:STRING,transaction_country:STRING,spend_igc:INTEGER,topup_igc:INTEGER,free_igc:INTEGER,topup_usd:FLOAT,bundle_cnt:INTEGER,igc_cnt:INTEGER,price:FLOAT,dt_release_date:DATE,acc_spend_igc:INTEGER,acc_topup_igc:INTEGER,acc_free_igc:INTEGER,acc_topup_usd:FLOAT,topup_usd_remove_platform_fee:FLOAT"
)

LOAD_ORDER=(
  "dim_quest_objective_info"
  "dl2_ps_plus_players"
  "dwd_dl2_player_active_d"
  "dwm_dl2_full_register_and_active_d_nologinchannel"
  "quests"
  "session_created"
  "ods_dl2_igc_d"
)

echo "Loading mock data into $PROJECT.$DATASET ..."
echo ""

for table in "${LOAD_ORDER[@]}"; do
  csv_file="$SCRIPT_DIR/${table}.csv"
  full_table="$PROJECT:$DATASET.$table"

  echo ">>> Truncating $table ..."
  bq query --project_id="$PROJECT" --use_legacy_sql=false \
    "TRUNCATE TABLE \`$PROJECT.$DATASET.$table\`"

  echo ">>> Loading $table from $(basename "$csv_file") ..."
  bq load --project_id="$PROJECT" \
    --source_format=CSV \
    --skip_leading_rows=1 \
    --allow_quoted_newlines \
    "$full_table" \
    "$csv_file" \
    "${TABLE_MAP[$table]}"

  echo "    Done."
  echo ""
done

echo "All mock data loaded. Verifying row counts..."
echo ""
bq query --project_id="$PROJECT" --use_legacy_sql=false \
  "SELECT table_name, row_count FROM \`$PROJECT.$DATASET.INFORMATION_SCHEMA.TABLES\` ORDER BY table_name"
