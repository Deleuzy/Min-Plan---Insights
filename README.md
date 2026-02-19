# Minplan Analytics Dashboard - v1

A personal behavior analytics dashboard built on Firebase/GA4 event data, showing meaningful insights about how users interact with the Minplan app.

## What You Get

### 📊 Pipeline (`minplan_pipeline.py`)
Automatically extracts from your GA4 BigQuery export:
- **User journeys**: Screen-to-screen transitions with frequency
- **Top screens**: Most visited screens by time period
- **Typical flows**: Most common user paths (4-step sequences)
- **Return usage**: Active days count + current streak
- **Drop-off analysis**: Where users typically exit
- **Warning signs paths**: Screens visited before warning signs feature

### 📱 Dashboard (`dashboard.html`)
- Mobile-first design (responsive on all devices)
- User selector (multi-user support)
- Time filters (7-day / 30-day views)
- Beautiful cards showing personalized metrics
- Privacy-first (each user only sees their own data)

## Quick Start

### Step 1: Get Your Data

Run this query in Google Cloud Console (BigQuery):

```sql
SELECT 
  user_pseudo_id,
  event_timestamp,
  event_name,
  (SELECT value.string_value FROM UNNEST(event_params) WHERE key = 'firebase_screen') AS screen_name,
  (SELECT value.int_value FROM UNNEST(event_params) WHERE key = 'ga_session_id') AS session_id,
  platform
FROM `YOUR_PROJECT.analytics_PROPERTY_ID.events_*`
WHERE event_name = 'screen_view'
  AND _TABLE_SUFFIX BETWEEN '20260101' AND '20260131'
ORDER BY user_pseudo_id, session_id, event_timestamp
```

Export as CSV. You now have your dataset!

### Step 2: Run the Pipeline

```bash
python minplan_pipeline.py
```

This creates `metrics.json` containing all calculated metrics for every user.

**Output files:**
- `metrics.json` - All user metrics (used by dashboard)

### Step 3: View the Dashboard

1. Make sure `metrics.json` is in the same folder as `dashboard.html`
2. Open `dashboard.html` in any browser
3. Select a user and explore their insights

**Or serve locally:**
```bash
# Python 3
python -m http.server 8000

# Then open http://localhost:8000/dashboard.html
```

## Understanding the Metrics

### 📈 Activity (7 Days)
- **Active Days**: How many distinct days the user used the app
- **Day Streak**: Current consecutive days of usage

### ⭐ Favorite Screens
Your most visited screens (7-day or 30-day view). Helps identify:
- Key features users rely on
- Navigation patterns
- Feature adoption

### 🚀 Typical Journeys
Most common 4-step screen sequences. Shows:
- Natural user workflows
- Feature combinations users commonly use together
- Onboarding/feature discovery patterns

### 🕐 Recently Visited
Last 5 screens with exact timestamps and platform (iOS/Android). Useful for:
- Understanding current usage
- Troubleshooting issues
- Session context

### 🛑 Where You Usually Stop
Screens where sessions typically end. Indicates:
- Natural exit points (e.g., Settings)
- Potential drop-off points (e.g., stuck in payment flow)
- Feature completion screens

### ⚠️ Warning Signs Journey
For users who access the warning signs feature, which screens they came from. Helps understand:
- Which features lead users to check warning signs
- Feature interconnection
- User concern patterns

## Data Architecture

### Input Flow
```
BigQuery (GA4 Events)
    ↓
CSV Export (via Cloud Console)
    ↓
minplan_pipeline.py
    ↓
metrics.json
    ↓
dashboard.html (client-side rendering)
```

### The Graph (NetworkX)
Internally, the pipeline builds a directed graph per user:
- **Nodes** = Screen names
- **Edges** = Transitions (A → B means "user went from screen A to B")
- **Edge weights** = Number of times that transition occurred

You can extend this to:
- Visualize user journeys (Graphviz/Plotly)
- Import into Neo4j for graph queries
- Calculate centrality metrics (which screens are "hubs")
- Detect flow anomalies

## Code Structure

```
minplan_pipeline.py
├── MinplanAnalyticsPipeline (main class)
│   ├── build_user_graph()        # Creates NetworkX graph per user
│   ├── get_top_screens()         # Top 5 visited screens
│   ├── get_typical_flows()       # Top 3 common paths
│   ├── get_recently_used()       # Last 5 screens + timestamps
│   ├── get_return_usage()        # Active days + streak
│   ├── get_drop_off_points()     # Most common session exits
│   ├── get_warning_signs_precursors()  # Screens before warnings
│   ├── calculate_user_metrics()  # Aggregates all above
│   └── export_metrics_json()     # Outputs to JSON for dashboard
```

## Extensibility

This v1 is designed to evolve. Easy additions:

### Add New Metrics
```python
def get_feature_adoption(self, user_id):
    """Example: How many distinct features has user tried?"""
    user_data = self.df[self.df['user_pseudo_id'] == user_id]
    return user_data['screen_name'].nunique()
```

Then add to `calculate_user_metrics()` and the dashboard.

### Connect to More Data
When you add Firestore or Realtime Database:
```python
def enrich_with_symptom_data(self, user_id):
    """Merge analytics with symptom entries"""
    metrics = self.metrics_by_user[user_id]
    symptom_data = fetch_from_firestore(user_id)
    metrics['symptom_correlation'] = correlate(metrics, symptom_data)
    return metrics
```

### Visualize the Graph
```python
import matplotlib.pyplot as plt

graph = pipeline.graphs_by_user[user_id]
pos = nx.spring_layout(graph)
nx.draw_networkx_nodes(graph, pos)
nx.draw_networkx_edges(graph, pos, width=[graph[u][v]['weight'] for u,v in graph.edges()])
plt.show()
```

### Import to Neo4j
```python
from neo4j import GraphDatabase

driver = GraphDatabase.driver("bolt://localhost:7687")
for user_id, graph in pipeline.graphs_by_user.items():
    # Write nodes and edges to Neo4j
    for node in graph.nodes():
        create_screen_node(driver, node)
    for u, v, data in graph.edges(data=True):
        create_transition_edge(driver, u, v, data['weight'])
```

## Privacy & Security Notes

- Dashboard is **client-side only** - no backend required
- Each user's data is filtered client-side (by select dropdown)
- `metrics.json` contains all user data (so protect the file)
- When deploying: serve over HTTPS, implement authentication/authorization

## Troubleshooting

### No data showing in dashboard
- Check `metrics.json` exists and is in same folder as `dashboard.html`
- Open browser console (F12) for errors
- Make sure CSV has proper columns: `user_pseudo_id`, `event_timestamp`, `event_name`, `screen_name`, `session_id`, `platform`

### Wrong timestamps (1970 dates)
- Event timestamps are in **microseconds**, not milliseconds
- Pipeline handles this automatically, but verify your SQL query returns microseconds

### Empty metrics for a user
- They may have no screen_view events
- Check raw CSV data for the user_pseudo_id
- Make sure `firebase_screen` parameter exists in GA4 events

### "Unknown" screens appearing
- Screen name param wasn't captured in GA4
- Either:
  a) Add screen tracking to app: `Analytics.logEvent('screen_view', {'firebase_screen': screenName})`
  b) Use alternative param (e.g., `screen_name` instead of `firebase_screen`)
  c) Keep paths only (e.g., `/home`, `/moods`) - edit `clean_screen_names()` if needed

## Next Steps (Roadmap)

- [ ] Add onboarding data correlation
- [ ] Symptom vs. feature correlation analysis
- [ ] Graph visualization in dashboard (Plotly)
- [ ] Time-based heatmaps (when do users visit which screens)
- [ ] A/B test support (compare flows between groups)
- [ ] Neo4j backend for complex graph queries
- [ ] Real-time streaming (Cloud Pub/Sub → BigQuery → updates)
- [ ] Export metrics to user profiles (Firestore integration)

## Questions?

This is v1 - meant to iterate quickly. Suggestions for improvements welcome!

---

**Created:** January 2026  
**Version:** 1.0  
**Status:** Ready for production (single user testing)
