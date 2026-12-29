<div align="center">

<img src="https://img.shields.io/badge/MARKETING-PAID%20ADS-6E56CF?style=flat-square&labelColor=6E56CF&color=1A1A1A" alt="MARKETING · PAID ADS">

# Autonomous Ad Publishing

### From ad copy to a live campaign structure, without opening Ads Manager.

Hand over your copy, images, targeting and objective.<br>Every campaign, ad set, creative and ad is built for you — all PAUSED,<br>so nothing spends a cent until you say so.

<br>

<a href="https://bizos.cc">
<img src="https://img.shields.io/badge/BizOS-build%20autonomous%20companies-0A0A0A?style=for-the-badge&labelColor=0A0A0A" alt="BizOS — build autonomous companies">
</a>

<br><br>

<a href="https://x.com/gauthierthiry"><img src="https://img.shields.io/badge/@gauthierthiry-0A0A0A?style=flat-square&logo=x&logoColor=white" alt="X"></a>
<a href="https://youtube.com/@gquthier"><img src="https://img.shields.io/badge/@gquthier-FF0000?style=flat-square&logo=youtube&logoColor=white" alt="YouTube"></a>

<br>

<sub>Claude Code skill · Graph API v21.0 · token verify · preflight checks · Lead Forms & Pixel resolution · 12 real API gotchas pre-handled</sub>

</div>

---

## What it does

Give Claude your ad copy, images, targeting, and objective. It handles every API call:

1. **Token verify** — confirms scopes and token validity
2. **Preflight** — checks account status, payment method, page access, Lead Ads ToS or Pixel
3. **Lead Form / Pixel** — creates or reuses a lead form (LEADS mode) or resolves your pixel + event (CONVERSION mode)
4. **Campaign** — creates it with the right objective, PAUSED
5. **Ad Sets** — targeting, budget, optimization, DSA compliance, all PAUSED
6. **Creatives + Ads** — uploads images, creates creatives, creates ads — PAUSED
7. **Recap** — verifies all statuses and delivers a JSON with every created ID

---

## Two modes

| Mode | Objective | Destination |
|---|---|---|
| **LEADS** | `OUTCOME_LEADS` | Native Meta Instant Form (no landing page needed) |
| **CONVERSION** | `OUTCOME_SALES` or `OUTCOME_LEADS` | Your landing page + Meta Pixel |

---

## What's inside

```
SKILL.md                           ← master guide (start here)
references/
  graph-api-cheatsheet.md         ← endpoints, field refs, error subcode → fix
scripts/
  preflight.py                    ← Phase B: account/page/ToS/pixel go/no-go check
  create_lead_form.py             ← Phase C: create a lead form (LEADS mode)
  create_campaign.py              ← Phase D: campaign creation
  create_adset.py                 ← Phase E: ad set (LEADS or CONVERSION)
  upload_images.py                ← Phase F: upload images → get hashes
  create_ads.py                   ← Phase F: creative + ad creation (PAUSED)
```

---

## Quickstart

### 1. Developer setup (one-time)

1. Create a Meta App at [developers.facebook.com/apps](https://developers.facebook.com/apps) → type **Business**
2. Add products: **Marketing API** + **Pages API**
3. Create a **System User** in Meta Business Suite → generate a token with scopes:
   `ads_management`, `pages_manage_ads`, `leads_retrieval`, `business_management`
4. Grant the System User Admin access to your Ad Account and Page

Full setup walkthrough: see **Section 1** of `SKILL.md`.

### 2. Set environment variables

```bash
export META_ACCESS_TOKEN="your_system_user_token"
export META_APP_ID="your_app_id"
export META_APP_SECRET="your_app_secret"
export META_AD_ACCOUNT="act_XXXXXXXXXX"
export META_PAGE_ID="XXXXXXXXXX"
export META_GRAPH_VERSION="v21.0"
```

### 3. Preflight check

```bash
python3 scripts/preflight.py LEADS   # or CONVERSION
```

### 4. Run the full pipeline

```bash
# Create campaign
python3 scripts/create_campaign.py --name "My Campaign" --objective OUTCOME_LEADS

# Create ad set (use campaign ID from above)
python3 scripts/create_adset.py \
  --campaign-id 120xxxxxxx \
  --name "Broad — 25-55" \
  --mode LEADS \
  --form-id 120yyyyyyy \
  --daily-budget 1500 \
  --countries US \
  --dsa-beneficiary "Your Company" --dsa-payor "Your Company"

# Upload images
python3 scripts/upload_images.py creative1.jpg creative2.jpg

# Create ads (use hashes from above)
python3 scripts/create_ads.py \
  --adset-id 120xxxxxxx \
  --mode LEADS \
  --form-id 120yyyyyyy \
  --copy "Your ad copy here." \
  --cta SIGN_UP \
  --hashes "HASH1" "HASH2"
```

### 5. Activate in Meta Ads Manager when ready

Everything is PAUSED. Claude never activates ads programmatically — that's a human decision.

---

## Install as a Claude Code skill

```bash
git clone https://github.com/gquthier/autonomous-ad-publishing.git ~/.claude/skills/meta-ads-publisher
```

Then prompt Claude:
> "Create a Meta Ads campaign in LEADS mode for [your product]"
> "Set up a CONVERSION campaign on my Meta account"
> "Deploy my ads to Meta — use the meta-ads-publisher skill"

---

## 12 API gotchas encoded

All 12 known production errors are documented and pre-handled in the scripts:

| # | Issue | Fix |
|---|---|---|
| G1 | `is_adset_budget_sharing_enabled` missing | Always included |
| G2 | `bid_strategy` missing | Defaults to `LOWEST_COST_WITHOUT_CAP` |
| G3 | DSA fields missing for EU | `--dsa-beneficiary` + `--dsa-payor` flags |
| G4 | Advantage+ Audience + age_max < 65 | Uses `advantage_audience=0` |
| G5 | No payment method → ads fail | Preflight catches it |
| G6 | `standard_enhancements` deprecated | Not included |
| G7 | Lead Ads ToS = human action | Preflight checks + instructs |
| G8 | Lead form needs `privacy_policy.url` | Required flag |
| G9 | DCO max 10 images | Per-ad mode used by default |
| G10 | Account suspended | Preflight stops at status ≠ 1 |
| G11 | `daily_budget` in cents | All scripts use cents |
| G12 | Everything must be PAUSED | Hardcoded everywhere |

---

## Requirements

- Python 3.8+ (stdlib only — no pip dependencies)
- A Meta Business account with an ad account and a Facebook Page
- A System User token with `ads_management` + `pages_manage_ads` scopes

---

## License

MIT — see `LICENSE`.

---

*Made for Claude Code. No external dependencies. No paid SaaS. Just the Graph API.*

---

<div align="center">

<br>

### Building something that runs itself?

**[bizos.cc](https://bizos.cc)** — build autonomous companies.

<br>

<a href="https://x.com/gauthierthiry"><img src="https://img.shields.io/badge/@gauthierthiry-0A0A0A?style=flat-square&logo=x&logoColor=white" alt="X"></a>
<a href="https://youtube.com/@gquthier"><img src="https://img.shields.io/badge/@gquthier-FF0000?style=flat-square&logo=youtube&logoColor=white" alt="YouTube"></a>

<br><br>

<sub>Built by <a href="https://x.com/gauthierthiry">Gauthier Thiry</a></sub>

</div>
