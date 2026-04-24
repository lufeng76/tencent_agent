columns:
- name: userId
  description: ""
- name: platform
  description: ""
- name: productId
  description: ""
- name: createdAt
  description: ""
- name: conversionDate
  description: ""
- name: purchaseDate
  description: "Record creation time. PS Plus segmentation data is available from 2024-11-19; for PSN Free users apply DATE(purchaseDate) >= DATE '2024-11-19'."
- name: expirationDate
  description: ""
- name: entitlementId
  description: ""

notes:
- PSN Free users exist only from 2024-11-19 onward; apply DATE(purchaseDate) >= DATE '2024-11-19'.
