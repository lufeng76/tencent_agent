CREATE TABLE IF NOT EXISTS `lufeng-demo.tencent_game.dl2_ps_plus_players`
(
  userId         STRING    OPTIONS(description="User primary key; aligned with openid/user in other tables."),
  platform       STRING    OPTIONS(description="Platform string."),
  productId      STRING    OPTIONS(description="Product / entitlement SKU."),
  createdAt      TIMESTAMP OPTIONS(description="Record creation / ingestion time. Do NOT use as PSN Free eligibility start."),
  conversionDate TIMESTAMP OPTIONS(description="Conversion time; partition field. All values are NULL in practice."),
  purchaseDate   TIMESTAMP OPTIONS(description="Business-effective entitlement time. MIN(DATE(purchaseDate)) = first PSN Free date. PSN Free data available from 2024-11-19."),
  expirationDate TIMESTAMP OPTIONS(description="Entitlement expiration time."),
  entitlementId  STRING    OPTIONS(description="Entitlement primary key (SKU-like); can be ignored.")
)
PARTITION BY DATE(conversionDate)
OPTIONS(
  description="PS Plus free-play eligibility records; used to classify PSN Free vs PSN Paid users."
);
