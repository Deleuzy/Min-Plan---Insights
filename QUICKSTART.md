# Minplan Analytics - Quick Start Guide

Hi! Here's exactly what to do with your new analytics system.

## What You Have

You've received **3 core files**:

1. **`minplan_pipeline.py`** - The data processing engine
   - Reads your BigQuery GA4 export (CSV)
   - Calculates user behavior metrics
   - Outputs `metrics.json` with insights for each user

2. **`dashboard.html`** - The personal dashboard
   - Open in any web browser
   - Mobile-friendly (works on phones!)
   - Shows personalized insights to each user
   - No backend needed - all processing is client-side

3. **`README.md`** - Full documentation
   - Architecture overview
   - How to extend for future features
   - Neo4j integration guide
   - Troubleshooting

## Getting Started in 3 Steps

### Step 1️⃣: Export Data from BigQuery

Go to **Google Cloud Console** → **BigQuery**

Run this query:
```sql
SELECT 
  user_pseudo_id,
  event_timestamp,
  event_name,
  (SELECT value.string_value FROM UNNEST(event_params) WHERE key = 'firebase_screen') AS screen_name,
  (SELECT value.int_value FROM UNNEST(event_params) WHERE key = 'ga_session_id') AS session_id,
  platform
FROM `minplan-3bc9d.analytics_350193673.events_*`
WHERE event_name = 'screen_view'
  AND _TABLE_SUFFIX BETWEEN '20260101' AND '20260131'
ORDER BY user_pseudo_id, session_id, event_timestamp
```

**Export to CSV** → Save as `events_data.csv`

### Step 2️⃣: Run the Pipeline

Place your CSV file in the same folder as `minplan_pipeline.py`, then run:

```bash
python minplan_pipeline.py
```

You should see output like:
```
============================================================
MINPLAN GA4 ANALYTICS PIPELINE
============================================================

Dataset Summary:
  Total Users: 2
  Total Events: 13
  Unique Screens: 6
  Date Range: 2026-01-01 to 2026-01-28

Processing 2 users...
Metrics exported to metrics.json

✅ Pipeline complete!
```

This creates **`metrics.json`** - the output file with all user metrics.

### Step 3️⃣: View the Dashboard

1. Make sure `metrics.json` is in the **same folder** as `dashboard.html`
2. **Open `dashboard.html` in your web browser**
3. Select a user from the dropdown
4. Explore their insights!

**To serve locally (optional):**
```bash
# In the folder with dashboard.html
python -m http.server 8000

# Then open http://localhost:8000/dashboard.html
```

---

## What the Dashboard Shows

Each user sees:

📈 **Activity** - How many days they used the app, current streak

⭐ **Favorite Screens** - Their top 5 most visited screens (7 or 30 days)

🚀 **Typical Journeys** - Their 3 most common screen sequences

🕐 **Recently Visited** - Last 5 screens with timestamps

🛑 **Exit Points** - Where they usually end their sessions

⚠️ **Warning Signs Journey** - If they use warning signs feature, what screens they come from

---

## Data Flow (Simple)

```
Your GA4 Events in BigQuery
         ↓
    Export as CSV
         ↓
  Run minplan_pipeline.py
         ↓
   Creates metrics.json
         ↓
   Open dashboard.html
         ↓
User sees their personalized insights!
```

---

## Customization Tips

### Change Date Range in Query

To analyze different dates, just change the `_TABLE_SUFFIX`:

```sql
-- For January 2026
_TABLE_SUFFIX BETWEEN '20260101' AND '20260131'

-- For February 2026
_TABLE_SUFFIX BETWEEN '20260201' AND '20260229'
```

### Change Screen Name Parameter

If your GA4 events use a different parameter for screen names, edit this line in the query:

```sql
WHERE key = 'firebase_screen'  -- ← Change this
```

For example, if you track it as `'page'`:

```sql
WHERE key = 'page'
```

### Hide Sensitive Data

If you need to hide real screen names, edit `minplan_pipeline.py`:

```python
def clean_screen_names(self, screen_name):
    # Before: return screen
    # After: return "Screen_" + str(hash(screen))[-6:]
    # This obfuscates real names
```

---

## Deployment

### For Local Testing (Recommended for v1)

1. Keep all 3 files in the same folder
2. Run `python minplan_pipeline.py` whenever you get new data
3. Open `dashboard.html` in browser

### For Team Sharing (With Backend)

Later versions can add:
- Authentication (Google Sign-In)
- Backend server that runs the pipeline automatically
- Database storage for historical metrics
- Real-time updates

For now, v1 is optimized for quick testing with individual users.

---

## Q&A

**Q: Can I see all users' data at once?**
A: Currently no - each user only sees their own. This is by design for privacy. You can modify the dashboard to add an "admin view" if needed.

**Q: How often should I refresh the data?**
A: BigQuery exports run daily. Run the pipeline daily to get fresh metrics. Could automate with Cloud Scheduler or a cron job.

**Q: What if a user's data is wrong?**
A: Check:
1. CSV file has the right date range
2. Screen names are being captured in GA4 (`firebase_screen` parameter)
3. Sessions are being tracked correctly (`ga_session_id` parameter)

**Q: Can I customize the dashboard styling?**
A: Absolutely! Edit `dashboard.html` - it's standard HTML/CSS/JavaScript. Colors, fonts, layouts are all easy to change.

**Q: What's next after v1?**
A: Once you have real data flowing:
- Add symptom/mood data correlation
- Graph visualizations of user journeys
- Retention cohort analysis
- Feature funnel analysis

---

## Files Included

```
minplan_pipeline.py       - Main data processing script
dashboard.html            - Interactive web dashboard
metrics.json              - Output file (created by pipeline)
README.md                 - Full technical documentation
QUICKSTART.md             - This file!
```

---

## Next Meeting Agenda

Since you asked @Bogdan about next steps:

**Option A: Review Together**
- Show him the pipeline output (metrics.json)
- Walk through the dashboard together
- Discuss customizations and next features
- Plan integration with onboarding/symptom data

**Option B: Independent Review + Meeting**
- You explore the pipeline and metrics
- Bogdan does the same independently
- Meet next week to discuss findings
- Plan phases for feature expansion

---

## Support

For questions or issues:
1. Check the **Troubleshooting** section in README.md
2. Review the pipeline code - it's well-commented
3. Check BigQuery logs for export errors
4. Verify CSV has correct columns

Good luck! 🎉

---

*Questions? Suggestions? This is v1 - feedback drives iterations!*
