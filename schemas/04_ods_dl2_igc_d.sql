CREATE TABLE IF NOT EXISTS `lufeng-demo.tencent_game.ods_dl2_igc_d`
(
  dtstatdate                    DATE      OPTIONS(description="Daily date granularity; partition field."),
  ts_timestamp                  TIMESTAMP OPTIONS(description="Finer-grained event timestamp."),
  category                      STRING    OPTIONS(description="Business category: bundle / vc / DL Points. Use category = 'DL Points' for top-up analysis."),
  title                         STRING    OPTIONS(description="Item / product name."),
  user                          STRING    OPTIONS(description="User primary key; corresponds to openid in other tables."),
  transaction_country           STRING    OPTIONS(description="Country of top-up transaction."),
  spend_igc                     INT64     OPTIONS(description="IGC spent; can be ignored."),
  topup_igc                     INT64     OPTIONS(description="IGC topped up; can be ignored."),
  free_igc                      INT64     OPTIONS(description="Free IGC obtained; can be ignored."),
  topup_usd                     FLOAT64   OPTIONS(description="USD value of the top-up; core field for payer / pay-rate / ARPPU analysis."),
  bundle_cnt                    INT64     OPTIONS(description="Number of bundle purchases; can be ignored."),
  igc_cnt                       INT64     OPTIONS(description="Number of IGC top-up events; can be ignored."),
  price                         FLOAT64   OPTIONS(description="Item price; can be ignored."),
  dt_release_date               DATE      OPTIONS(description="Item/content release date; can be ignored."),
  acc_spend_igc                 INT64     OPTIONS(description="Cumulative IGC spent; can be ignored."),
  acc_topup_igc                 INT64     OPTIONS(description="Cumulative IGC topped up; can be ignored."),
  acc_free_igc                  INT64     OPTIONS(description="Cumulative free IGC; can be ignored."),
  acc_topup_usd                 FLOAT64   OPTIONS(description="Cumulative USD top-up; can be ignored."),
  topup_usd_remove_platform_fee FLOAT64   OPTIONS(description="USD top-up after removing platform fees; can be ignored.")
)
PARTITION BY dtstatdate
OPTIONS(
  description="In-game top-up and item purchase fact table (IGC / DL Points). Use category = 'DL Points' to isolate top-up facts."
);
