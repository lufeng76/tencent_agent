columns:
- name: dtstatdate
  description: "Activity date / partition field. Use it for precise daily filters and monthly rollups via DATE_TRUNC(dtstatdate, MONTH)."
- name: openid
  description: "User identifier for distinct active-user counts and joins to entitlement / payment tables."
- name: os
  description: "Platform / OS code observed on the activity record. 11/12 are PlayStation, 2/21 are Xbox, 5 is Steam. Exclude `os = 255` from the standard DL2 platform breakdown; map `Other` with `os NOT IN (2, 5, 11, 12, 21, 255)`."

notes:
- Preferred activity source for long-range DAU / MAU and other active-user metrics when the time span is greater than about six months.
- For monthly active users, a common pattern is `DATE_TRUNC(dtstatdate, MONTH)` plus `COUNT(DISTINCT openid)` after grouping by month and platform bucket.
- To distinguish PSN Free vs PSN Paid, join `openid` to `loyal-polymer-136423.mongo_data_prod.dl2_ps_plus_players.userId` and apply `DATE(createdAt) >= DATE '2024-11-19'` with `DATE(purchaseDate) <= analysis_end_date`.
