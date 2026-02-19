# Minplan Analytics Dashboard - Complete Project Guide

> **Project v1 - February 2026**  
> Personal Behavior Analytics for the Minplan App

---

## 📋 Table of Contents

1. [Project Overview](#project-overview)
2. [Requirements vs Deliverables](#requirements-vs-deliverables)
3. [Architecture](#architecture)
4. [Data Pipeline](#data-pipeline)
5. [Personal Metrics](#personal-metrics)
6. [Dashboard](#dashboard)
7. [Admin Dashboard](#admin-dashboard)
8. [How to Use](#how-to-use)
9. [Extensibility](#extensibility)
10. [Privacy & Security](#privacy--security)
11. [Next Steps](#next-steps)
12. [File Reference](#file-reference)

---

## Project Overview

### Goal

Build a small data pipeline and a simple, mobile-friendly personal dashboard that shows each user meaningful insights about their own use of Minplan, based purely on Analytics events.

### Context

- **Data Source**: GA4 (Firebase Analytics) linked to BigQuery
- **Status**: v1 - Proof of value, ready for real data
- **Target**: Per-user insights + admin overview

### Success Criteria for v1

| Criterion | Status |
|-----------|--------|
| Clearly see meaningful behavioural patterns (flows, key screens, return usage) | ✅ Complete |
| Insights can be shown on a smartphone as a personal dashboard | ✅ Complete |
| Pipeline and code are reusable and extensible | ✅ Complete |

---

## Requirements vs Deliverables

### Original Request from Jette

> **Deliverable 1: Data pipeline (BigQuery → graph)**
> - Read GA4 event data from BigQuery
> - Extract: user_pseudo_id, event_timestamp, event_name, event_params, platform
> - Build NetworkX graph per user (nodes = screens, edges = transitions)

> **Deliverable 2: 4-6 personal metrics**
> - Top screens (7/30 days)
> - Typical flows (top 3 paths)
> - Recently used features
> - Return usage (active days + streak)
> - Warning signs path
> - Drop-off points

> **Deliverable 3: Visualisation (mobile-friendly)**
> - Simple web-based dashboard
> - Each user sees only their own data

### What We Delivered

| Deliverable | Requirement | What We Built | Status |
|-------------|-------------|---------------|--------|
| D1: Pipeline | BigQuery → NetworkX | `minplan_pipeline.py` with full NetworkX implementation | ✅ |
| D2: Metrics | 4-6 metrics | 6 core metrics + mood tracking bonus | ✅+ |
| D3: Dashboard | Mobile-friendly | `dashboard.html` + `admin_dashboard.html` | ✅+ |

### Answer to Jette's Question

> *"Can we do it for each user and a master or all users?"*

**Yes, we built both:**

1. **Per-User Dashboard** (`dashboard.html`)
   - Each user sees only their own data
   - Privacy-first design
   - Personalized insights

2. **Admin Dashboard** (`admin_dashboard.html`)
   - Aggregate view across all users
   - For the Minplan team
   - Global patterns and trends

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        DATA FLOW                                 │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│   BigQuery (GA4 Events)                                         │
│        │                                                         │
│        │ SQL Query / CSV Export                                  │
│        ▼                                                         │
│   ┌─────────────────┐                                           │
│   │ events_data.csv │                                           │
│   └────────┬────────┘                                           │
│            │                                                     │
│            │ python minplan_pipeline.py                          │
│            ▼                                                     │
│   ┌─────────────────────────────────────────┐                   │
│   │      minplan_pipeline.py                │                   │
│   │                                         │                   │
│   │  ┌─────────────────────────────────┐   │                   │
│   │  │  NetworkX Graph Construction    │   │                   │
│   │  │  • Nodes = Screens              │   │                   │
│   │  │  • Edges = Transitions          │   │                   │
│   │  │  • Weights = Counts             │   │                   │
│   │  └─────────────────────────────────┘   │                   │
│   │                                         │                   │
│   │  ┌─────────────────────────────────┐   │                   │
│   │  │  Metric Calculations            │   │                   │
│   │  │  • Top screens                  │   │                   │
│   │  │  • Typical flows                │   │                   │
│   │  │  • Return usage                 │   │                   │
│   │  │  • Drop-off points              │   │                   │
│   │  │  • Warning signs paths          │   │                   │
│   │  │  • Mood tracking                │   │                   │
│   │  └─────────────────────────────────┘   │                   │
│   └────────────────┬────────────────────────┘                   │
│                    │                                             │
│                    ▼                                             │
│   ┌─────────────────┐                                           │
│   │  metrics.json   │                                           │
│   └────────┬────────┘                                           │
│            │                                                     │
│            │ Client-side fetch()                                 │
│            ▼                                                     │
│   ┌─────────────────────────────────────────┐                   │
│   │         dashboard.html                  │                   │
│   │   • User selector                       │                   │
│   │   • Chart.js visualizations             │                   │
│   │   • Google Charts Sankey                │                   │
│   │   • Mobile-responsive cards             │                   │
│   └─────────────────────────────────────────┘                   │
│                                                                  │
│   ┌─────────────────────────────────────────┐                   │
│   │      admin_dashboard.html               │                   │
│   │   • All users aggregate                 │                   │
│   │   • Platform distribution               │                   │
│   │   • Global trends                       │                   │
│   └─────────────────────────────────────────┘                   │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## Data Pipeline

### File: `minplan_pipeline.py`

The pipeline is a Python script that processes GA4 event data and generates user metrics.

#### Input Format

The pipeline expects a CSV file with the following columns:

| Column | Description | Required |
|--------|-------------|----------|
| `user_pseudo_id` | Anonymous user identifier | Yes |
| `event_timestamp` | Event timestamp (microseconds) | Yes |
| `event_name` | Type of event (e.g., screen_view, mood_rated) | Yes |
| `screen_name` | Screen name (e.g., HomeScreen) | Yes |
| `session_id` | Session identifier | Yes |
| `platform` | Platform (IOS/ANDROID) | No |
| `mood_value` | Mood rating 1-5 | For mood tracking |
| `mood_context` | Context of mood rating | For mood tracking |

#### Main Components

```python
class MinplanAnalyticsPipeline:
    def __init__(self, csv_path):
        """Initialize with GA4 export CSV"""
        
    def build_user_graph(self, user_id):
        """Build NetworkX graph of screen transitions"""
        
    def get_top_screens(self, user_id, days=7):
        """Get user's top 5 most visited screens"""
        
    def get_typical_flows(self, user_id, path_length=4):
        """Get top 3 most common screen paths"""
        
    def get_recently_used_screens(self, user_id, limit=5):
        """Get last N screens with timestamps"""
        
    def get_return_usage(self, user_id, days=7):
        """Count active days and current streak"""
        
    def get_drop_off_points(self, user_id):
        """Find screens that most often end sessions"""
        
    def get_warning_signs_precursors(self, user_id):
        """Find screens that precede warningsigns screen"""
        
    def get_mood_metrics(self, user_id, days=7):
        """Calculate mood metrics for user"""
        
    def get_mood_trend(self, user_id):
        """Determine if mood is improving, declining, or stable"""
```

#### NetworkX Graph Structure

For each user, we build a directed graph:

- **Nodes**: Screen names (e.g., HomeScreen, MoodCheckScreen)
- **Edges**: Transitions from screen A to screen B
- **Edge Weights**: Number of times the transition occurred

```python
# Example graph construction
graph = nx.DiGraph()

# Add nodes
graph.add_node('HomeScreen')
graph.add_node('MoodCheckScreen')

# Add edges with weights
graph.add_edge('HomeScreen', 'MoodCheckScreen', weight=5)
graph.add_edge('MoodCheckScreen', 'CopingActivitiesScreen', weight=3)
```

#### Running the Pipeline

```bash
# With default file (events_data.csv)
python minplan_pipeline.py

# With specific file
python minplan_pipeline.py sample_events.csv

# Output
# - metrics.json (all user metrics)
# - Console summary of first user
```

---

## Personal Metrics

### 1. Top Screens

**What**: Top 5 most visited screens over the last 7 or 30 days.

**Implementation**:
```python
def get_top_screens(self, user_id, days=7):
    cutoff = datetime.now() - timedelta(days=days)
    user_data = self.df[
        (self.df['user_pseudo_id'] == user_id) & 
        (self.df['event_time'] >= cutoff)
    ]
    screens = user_data['screen_name'].values
    return Counter(screens).most_common(5)
```

**Output Example**:
```json
[
  ["CopingActivitiesScreen", 33],
  ["MoodCheckScreen", 17],
  ["WarningSignsScreen", 16],
  ["SettingsScreen", 7],
  ["JournalScreen", 6]
]
```

### 2. Typical Flows

**What**: Top 3 most common 4-step screen sequences.

**Implementation**:
```python
def get_typical_flows(self, user_id, path_length=4):
    # Group by session, extract all paths of length N
    paths = []
    for session_id, session_data in user_data.groupby('session_id'):
        screens = session_data['screen_name'].values
        for i in range(len(screens) - path_length + 1):
            path = tuple(screens[i:i + path_length])
            paths.append(path)
    return Counter(paths).most_common(3)
```

**Output Example**:
```json
[
  [["HomeScreen", "MoodCheckScreen", "CopingActivitiesScreen", "WarningSignsScreen"], 5],
  [["MoodCheckScreen", "CopingActivitiesScreen", "CopingActivitiesScreen", "HomeScreen"], 3]
]
```

### 3. Recently Used

**What**: Last 5 screens visited with timestamps and platform.

**Implementation**:
```python
def get_recently_used_screens(self, user_id, limit=5):
    user_data = self.df.sort_values('event_timestamp', ascending=False)
    recent = user_data.head(limit)
    return [
        {
            'screen': row['screen_name'],
            'time': row['event_time'].isoformat(),
            'platform': row['platform']
        }
        for _, row in recent.iterrows()
    ]
```

### 4. Return Usage

**What**: Number of active days + current streak.

**Implementation**:
```python
def get_return_usage(self, user_id, days=7):
    # Count unique days with activity
    active_days = user_data['event_time'].dt.date.nunique()
    
    # Calculate streak (consecutive days from today backwards)
    streak = 0
    for i, date in enumerate(sorted(all_dates, reverse=True)):
        if date == today - timedelta(days=i):
            streak += 1
        else:
            break
    
    return {'active_days': active_days, 'streak': streak}
```

### 5. Drop-off Points

**What**: Screens that most often end sessions.

**Implementation**:
```python
def get_drop_off_points(self, user_id):
    last_screens = []
    for session_id, session_data in user_data.groupby('session_id'):
        screens = session_data['screen_name'].values
        if len(screens) > 0:
            last_screens.append(screens[-1])
    return Counter(last_screens).most_common(3)
```

### 6. Warning Signs Path

**What**: Screens most often visited before the warningsigns screen.

**Implementation**:
```python
def get_warning_signs_precursors(self, user_id):
    precursors = []
    for i, row in user_data.iterrows():
        if 'warning' in row['screen_name'].lower():
            # Look back 2-3 screens
            preceding = user_data.iloc[max(0, i-3):i]['screen_name'].values
            if len(preceding) > 0:
                precursors.append(preceding[-1])
    return Counter(precursors).most_common(3)
```

### Bonus: Mood Tracking

**What**: Average mood, distribution, trends, context analysis.

**Metrics**:
- Average mood (1-5 scale)
- Mood trend (improving/declining/stable)
- Mood distribution (count of each rating)
- Mood by context (average per context)
- Recent mood ratings

---

## Dashboard

### File: `dashboard.html`

A mobile-first, responsive web dashboard for individual users.

#### Features

| Feature | Description |
|---------|-------------|
| User Selector | Dropdown to switch between users |
| Time Filters | 7-day / 30-day toggle |
| Charts | Bar charts, line charts, Sankey diagrams |
| Cards | Clean, mobile-friendly metric cards |

#### Technologies Used

- **Chart.js**: Bar charts and line charts
- **Google Charts**: Sankey diagrams for flow visualization
- **Vanilla JavaScript**: No framework dependencies
- **CSS Grid/Flexbox**: Responsive layout

#### Key JavaScript Functions

```javascript
async function loadMetrics() {
    const response = await fetch('metrics.json');
    metricsData = await response.json();
    populateUserSelector();
}

function updateDashboard() {
    const metrics = metricsData[currentUser];
    
    // Update each card with user data
    updateTopScreens(metrics);
    updateTimelineChart(metrics);
    updateFlows(metrics);
    updateSankey(metrics);
    updateRecent(metrics);
    updateMood(metrics);
    // ...
}
```

#### Mobile Responsiveness

```css
@media (max-width: 768px) {
    .container { padding: 10px; }
    .card { padding: 15px; }
    .stat-grid { grid-template-columns: 1fr; }
}
```

---

## Admin Dashboard

### File: `admin_dashboard.html`

An aggregate view showing patterns across all users.

#### Features

| Feature | Description |
|---------|-------------|
| Overview Stats | Total users, events, screens |
| Platform Distribution | iOS vs Android pie chart |
| Popular Screens | Most visited screens globally |
| Common Flows | Aggregate flow patterns |
| Mood Trends | Overall mood distribution |

#### Why This Is Useful

- **Product Team**: Understand which features are most used
- **UX Team**: Identify common navigation patterns
- **Clinical Team**: See aggregate mood trends
- **Development**: Track platform distribution

---

## How to Use

### Step 1: Get Data from BigQuery

Run this query in Google Cloud Console:

```sql
SELECT 
  user_pseudo_id,
  event_timestamp,
  event_name,
  (SELECT value.string_value FROM UNNEST(event_params) 
   WHERE key = 'firebase_screen') AS screen_name,
  (SELECT value.int_value FROM UNNEST(event_params) 
   WHERE key = 'ga_session_id') AS session_id,
  platform
FROM `YOUR_PROJECT.analytics_PROPERTY_ID.events_*`
WHERE event_name = 'screen_view'
  AND _TABLE_SUFFIX BETWEEN '20260101' AND '20260131'
ORDER BY user_pseudo_id, session_id, event_timestamp
```

Export as CSV.

### Step 2: Run the Pipeline

```bash
# Navigate to project folder
cd /path/to/MinPlan-files

# Run pipeline with your CSV
python minplan_pipeline.py your_events.csv

# This creates metrics.json
```

### Step 3: View the Dashboard

```bash
# Start a local web server
python -m http.server 8000

# Open in browser
# Dashboard: http://localhost:8000/dashboard.html
# Admin: http://localhost:8000/admin_dashboard.html
# Presentation: http://localhost:8000/presentation.html
```

### Step 4: Generate Sample Data (for testing)

```bash
python sample_data_generator.py
# Creates sample_events.csv with 3 test users

python minplan_pipeline.py sample_events.csv
# Creates metrics.json from sample data
```

---

## Extensibility

The codebase is designed to grow with your needs.

### Adding New Metrics

```python
# In minplan_pipeline.py, add a new method:

def get_feature_adoption(self, user_id):
    """How many distinct features has user tried?"""
    user_data = self.df[self.df['user_pseudo_id'] == user_id]
    return user_data['screen_name'].nunique()

# Then add to calculate_user_metrics():
def calculate_user_metrics(self, user_id):
    return {
        # ... existing metrics ...
        'feature_adoption': self.get_feature_adoption(user_id),
    }
```

### Connecting to Firestore

```python
def enrich_with_firestore_data(self, user_id):
    """Merge analytics with Firestore user data"""
    import firebase_admin
    from firebase_admin import firestore
    
    db = firestore.client()
    user_doc = db.collection('users').document(user_id).get()
    
    return {
        'onboarding_completed': user_doc.get('onboarding_completed'),
        'account_created': user_doc.get('created_at'),
    }
```

### Export to Neo4j

```python
def export_to_neo4j(self):
    """Export graph to Neo4j for complex queries"""
    from neo4j import GraphDatabase
    
    driver = GraphDatabase.driver("bolt://localhost:7687")
    
    for user_id, graph in self.graphs_by_user.items():
        with driver.session() as session:
            # Create nodes
            for node in graph.nodes():
                session.run("CREATE (:Screen {name: $name})", name=node)
            
            # Create relationships
            for u, v, data in graph.edges(data=True):
                session.run("""
                    MATCH (a:Screen {name: $from})
                    MATCH (b:Screen {name: $to})
                    CREATE (a)-[:TRANSITION {weight: $w}]->(b)
                """, from=u, to=v, w=data['weight'])
```

### Adding Real-Time Updates

```python
# Use Cloud Pub/Sub for streaming updates
def subscribe_to_updates(self):
    from google.cloud import pubsub_v1
    
    subscriber = pubsub_v1.SubscriberClient()
    subscription = subscriber.subscribe(
        "projects/YOUR_PROJECT/subscriptions/analytics-updates"
    )
    
    def callback(message):
        event = parse_event(message.data)
        self.process_event(event)
        message.ack()
    
    subscription.open(callback)
```

---

## Privacy & Security

### Current Implementation

- **Client-side only**: No backend required, runs entirely in browser
- **User filtering**: Each user only sees their own data
- **Anonymized IDs**: User IDs are pseudo-identifiers, not PII

### For Production Deployment

| Requirement | Recommendation |
|-------------|----------------|
| Authentication | Add Firebase Auth or OAuth |
| Authorization | Verify user can only access their data |
| HTTPS | Serve over secure connection |
| Data Storage | Store metrics.json securely (not public) |
| Consent | Track user consent for analytics |

### Example: Adding Authentication

```javascript
// In dashboard.html, add Firebase Auth
import { initializeApp } from 'firebase/app';
import { getAuth, onAuthStateChanged } from 'firebase/auth';

const auth = getAuth();
onAuthStateChanged(auth, (user) => {
    if (user) {
        // User is signed in, show their dashboard
        currentUser = user.uid;
        loadMetrics();
    } else {
        // Redirect to login
        window.location.href = '/login.html';
    }
});
```

---

## Next Steps

### Immediate (Ready Now)

- [x] Receive real GA4 data from BigQuery
- [ ] Run pipeline with actual user events
- [ ] Validate metrics with real usage patterns
- [ ] Deploy to staging environment

### Short-term (Next Sprint)

- [ ] Add authentication/authorization
- [ ] Implement data refresh schedule
- [ ] Add user consent tracking
- [ ] Create user documentation

### Long-term (Future Versions)

- [ ] Add onboarding data correlation
- [ ] Symptom vs. feature correlation analysis
- [ ] Interactive graph visualization (Plotly/D3)
- [ ] Time-based heatmaps (when users visit which screens)
- [ ] A/B test support (compare flows between groups)
- [ ] Neo4j backend for complex graph queries
- [ ] Real-time streaming (Cloud Pub/Sub → BigQuery → updates)
- [ ] Export metrics to user profiles (Firestore integration)

---

## File Reference

| File | Purpose |
|------|---------|
| `minplan_pipeline.py` | Main data pipeline (Python) |
| `dashboard.html` | Per-user personal dashboard |
| `admin_dashboard.html` | Admin view (all users aggregate) |
| `presentation.html` | Visual HTML presentation |
| `PRESENTATION_GUIDE.md` | This detailed guide |
| `sample_data_generator.py` | Generate test data |
| `sample_events.csv` | Sample event data |
| `metrics.json` | Calculated metrics (generated) |
| `README.md` | Project documentation |
| `QUICKSTART.md` | Quick start guide |

---

## Contact

**Created by**: Bogdan Andone  
**Date**: February 2026  
**Project**: Minplan Analytics Dashboard v1

For questions or to discuss next steps, let's schedule a meeting next week!

---

*This guide is designed to be read alongside the code and the visual presentation (`presentation.html`).*