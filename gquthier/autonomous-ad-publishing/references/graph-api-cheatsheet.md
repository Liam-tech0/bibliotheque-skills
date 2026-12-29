# Meta Graph API — Quick Reference

Base URL: `https://graph.facebook.com/v21.0`
Auth: `?access_token=<YOUR_TOKEN>` on every request

---

## Object Hierarchy

```
Ad Account
└── Campaign (objective, status)
    └── Ad Set (budget, targeting, optimization, destination)
        └── Ad (creative reference, status)

Page
└── Lead Form (questions, privacy policy)

Business
└── Pixel (tracking code on your site)
```

---

## Status Values

| Status | Meaning |
|---|---|
| `PAUSED` | Created, not delivering, not spending |
| `ACTIVE` | Live and potentially delivering |
| `IN_PROCESS` | Under Meta creative review (ads only) — still PAUSED, not spending |
| `ARCHIVED` | Hidden from default views |

**Always verify both `status` and `effective_status` — they can differ.**

---

## Account Status Codes

| `account_status` | Meaning | Action |
|---|---|---|
| `1` | Active | Proceed |
| `2` | Disabled | Request review in Business Manager → Account Quality |
| `3` | Unsettled | Add/update payment method |
| `7` | Pending review | Wait |
| `9` | In grace period | Add payment method |

---

## Endpoints Cheatsheet

### Authentication
```
GET /debug_token?input_token=TOKEN&access_token=APPID|APPSECRET
GET /me?fields=id,name&access_token=TOKEN
GET /me/adaccounts?fields=id,name,account_status,currency&access_token=TOKEN
```

### Account
```
GET /act_{ID}?fields=name,account_status,disable_reason,currency,funding_source&access_token=TOKEN
```

### Pages
```
GET /{PAGE_ID}?fields=name,access_token,leadgen_tos_accepted&access_token=TOKEN
```

### Pixels
```
GET /act_{ID}/adspixels?fields=id,name&access_token=TOKEN
```

### Lead Forms
```
GET  /{PAGE_ID}/leadgen_forms?fields=id,name,status&access_token=PAGE_TOKEN
POST /{PAGE_ID}/leadgen_forms  (Page token required)
```

### Campaigns
```
GET  /act_{ID}/campaigns?fields=id,name,status,objective&access_token=TOKEN
POST /act_{ID}/campaigns
GET  /{CAMPAIGN_ID}?fields=name,status,effective_status&access_token=TOKEN
POST /{CAMPAIGN_ID}?status=PAUSED&access_token=TOKEN   (pause)
POST /{CAMPAIGN_ID}?status=ACTIVE&access_token=TOKEN   (activate)
```

### Ad Sets
```
GET  /{CAMPAIGN_ID}/adsets?fields=id,name,status,daily_budget&access_token=TOKEN
POST /act_{ID}/adsets
GET  /{ADSET_ID}?fields=name,status,effective_status,daily_budget&access_token=TOKEN
POST /{ADSET_ID}?daily_budget=NEW_CENTS&access_token=TOKEN   (update budget)
```

### Images
```
POST /act_{ID}/adimages  (multipart, field: filename=@/path/to/file.jpg)
→ response: { "images": { "file.jpg": { "hash": "...", "url": "..." } } }
```

### Creatives
```
POST /act_{ID}/adcreatives
GET  /{CREATIVE_ID}?fields=name,object_story_spec&access_token=TOKEN
```

### Ads
```
GET  /{ADSET_ID}/ads?fields=id,name,status,effective_status&access_token=TOKEN
POST /act_{ID}/ads
GET  /{AD_ID}?fields=name,status,effective_status&access_token=TOKEN
```

### Insights
```
GET /act_{ID}/insights?fields=spend,impressions,clicks,reach&date_preset=last_7d&access_token=TOKEN
GET /act_{ID}/insights?fields=spend,impressions,clicks&level=campaign&date_preset=last_30d&access_token=TOKEN
```

### Interest Search
```
GET /search?type=adinterest&q=FITNESS&limit=10&access_token=TOKEN
```

---

## Error Subcode → Fix

| subcode | Message | Fix |
|---|---|---|
| 4834011 | is_adset_budget_sharing_enabled required | Add `is_adset_budget_sharing_enabled=false` to campaign POST |
| 2490487 | Bid amount / strategy required | Add `bid_strategy=LOWEST_COST_WITHOUT_CAP` to ad set |
| 3858081 | dsa_beneficiary missing | Add `dsa_beneficiary` + `dsa_payor` (your company name) to ad set |
| 1870189 | age_max < 65 with Advantage Audience | Use `advantage_audience=0` in targeting |
| 1359188 | No payment method | Add credit card to account in Business Manager (human action) |
| 3858504 | standard_enhancements deprecated | Remove `degrees_of_freedom_spec` from creative |
| 1815089 | Lead Ads ToS not accepted | Visit facebook.com/ads/leadgen/tos?page_id=PAGE_ID (human action) |
| 1892075 | privacy_policy missing on lead form | Add `privacy_policy: {"url": "..."}` to form creation payload |
| 1885316 | Account disabled | account_status=2 → request review in Business Manager |
| 100 | Invalid parameter | Check field name spelling and data types |
| 200 | Permission error | Verify token scopes and System User access grants |

---

## Key Ad Set Fields

| Field | Type | Notes |
|---|---|---|
| `daily_budget` | int | In **cents** — $50 = `5000` |
| `billing_event` | string | Always `IMPRESSIONS` |
| `optimization_goal` | string | `LEAD_GENERATION` (LEADS) / `OFFSITE_CONVERSIONS` (CONVERSION) |
| `destination_type` | string | `ON_AD` (form) / `WEBSITE` (landing page) |
| `promoted_object` | JSON | `{"page_id":"..."}` (LEADS) / `{"pixel_id":"...","custom_event_type":"LEAD"}` (CONVERSION) |
| `bid_strategy` | string | `LOWEST_COST_WITHOUT_CAP` (required when no bid amount) |
| `dsa_beneficiary` | string | Required for EU — your company name |
| `dsa_payor` | string | Required for EU — your company name |
| `is_dynamic_creative` | bool | Set on **ad set** to enable DCO |
| `status` | string | Always `PAUSED` on creation |

---

## Placement IDs

```json
{
  "publisher_platforms": ["facebook", "instagram"],

  "Feed": {
    "facebook_positions": ["feed"],
    "instagram_positions": ["stream", "explore"]
  },

  "Stories & Reels": {
    "facebook_positions": ["story", "facebook_reels"],
    "instagram_positions": ["story", "reels"]
  },

  "Advantage+ (Meta picks all placements)": "omit all position fields"
}
```

---

## Common date_preset Values
`today` · `yesterday` · `last_7d` · `last_14d` · `last_30d` · `last_90d` · `this_month` · `last_month`

## Insight Fields
`spend` · `impressions` · `reach` · `clicks` · `unique_clicks` · `ctr` · `cpc` · `cpm` · `actions` · `action_values` · `cost_per_action_type` · `frequency`
