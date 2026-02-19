"""
Minplan GA4 Analytics Pipeline
Processes Firebase/GA4 event data and generates user behavior metrics
"""

import pandas as pd
import json
from datetime import datetime, timedelta
from collections import defaultdict, Counter
import networkx as nx

class MinplanAnalyticsPipeline:
    def __init__(self, csv_path):
        """Initialize with GA4 export CSV"""
        self.df = pd.read_csv(csv_path)
        self.df['event_timestamp'] = pd.to_numeric(self.df['event_timestamp'])
        # GA4 timestamps are already in microseconds
        self.df['event_time'] = pd.to_datetime(
            self.df['event_timestamp'], 
            unit='us'
        )
        self.users = self.df['user_pseudo_id'].unique()
        self.metrics_by_user = {}
        self.graphs_by_user = {}
        
    def clean_screen_names(self, screen_name):
        """Normalize screen names (handle empty values, paths, etc)"""
        if pd.isna(screen_name) or screen_name == '':
            return 'Unknown'
        screen = str(screen_name).strip()
        # Prefer named screens over paths, but keep path if that's all we have
        return screen if screen else 'Unknown'
    
    def build_user_graph(self, user_id):
        """Build NetworkX graph of screen transitions for one user"""
        user_data = self.df[self.df['user_pseudo_id'] == user_id].copy()
        user_data = user_data.sort_values('event_timestamp')
        
        # Clean screen names
        user_data['screen_name'] = user_data['screen_name'].apply(self.clean_screen_names)
        
        graph = nx.DiGraph()
        
        # Group by session
        for session_id, session_data in user_data.groupby('session_id'):
            session_data = session_data.sort_values('event_timestamp')
            screens = session_data['screen_name'].values
            
            # Add nodes
            for screen in screens:
                if screen != 'Unknown':
                    graph.add_node(screen)
            
            # Add edges (transitions)
            for i in range(len(screens) - 1):
                from_screen = screens[i]
                to_screen = screens[i + 1]
                
                if from_screen != 'Unknown' and to_screen != 'Unknown':
                    if graph.has_edge(from_screen, to_screen):
                        graph[from_screen][to_screen]['weight'] += 1
                    else:
                        graph.add_edge(from_screen, to_screen, weight=1)
        
        return graph
    
    def get_top_screens(self, user_id, days=7):
        """Get user's top 5 most visited screens in last N days"""
        cutoff = datetime.now() - timedelta(days=days)
        user_data = self.df[
            (self.df['user_pseudo_id'] == user_id) & 
            (self.df['event_time'] >= cutoff)
        ].copy()
        
        user_data['screen_name'] = user_data['screen_name'].apply(self.clean_screen_names)
        screens = user_data[user_data['screen_name'] != 'Unknown']['screen_name'].values
        
        screen_counts = Counter(screens)
        return screen_counts.most_common(5)
    
    def get_typical_flows(self, user_id, path_length=4):
        """Get top 3 most common screen paths (N steps long)"""
        user_data = self.df[self.df['user_pseudo_id'] == user_id].copy()
        user_data = user_data.sort_values(['session_id', 'event_timestamp'])
        user_data['screen_name'] = user_data['screen_name'].apply(self.clean_screen_names)
        
        paths = []
        for session_id, session_data in user_data.groupby('session_id'):
            screens = [s for s in session_data['screen_name'].values if s != 'Unknown']
            
            # Extract all paths of length path_length
            for i in range(len(screens) - path_length + 1):
                path = tuple(screens[i:i + path_length])
                paths.append(path)
        
        path_counts = Counter(paths)
        return path_counts.most_common(3)
    
    def get_recently_used_screens(self, user_id, limit=5):
        """Get last N screens/events with timestamps"""
        user_data = self.df[self.df['user_pseudo_id'] == user_id].copy()
        user_data = user_data.sort_values('event_timestamp', ascending=False)
        user_data['screen_name'] = user_data['screen_name'].apply(self.clean_screen_names)
        
        recent = user_data[user_data['screen_name'] != 'Unknown'].head(limit)
        
        return [
            {
                'screen': row['screen_name'],
                'time': row['event_time'].isoformat(),
                'platform': row['platform']
            }
            for _, row in recent.iterrows()
        ]
    
    def get_return_usage(self, user_id, days=7):
        """Count active days and current streak with complete calendar dates"""
        cutoff = datetime.now() - timedelta(days=days)
        user_data = self.df[
            (self.df['user_pseudo_id'] == user_id) & 
            (self.df['event_time'] >= cutoff)
        ].copy()
        
        if len(user_data) == 0:
            # Return complete calendar with zeros
            daily_activity = {}
            today = datetime.now().date()
            for i in range(days):
                date = today - timedelta(days=i)
                daily_activity[str(date)] = 0
            return {'active_days': 0, 'streak': 0, 'daily_activity': daily_activity}
        
        # Count unique days
        user_data['date'] = user_data['event_time'].dt.date
        active_days = user_data['date'].nunique()
        
        # Get daily activity counts for chart
        daily_activity = user_data.groupby('date').size().to_dict()
        
        # Create complete calendar with ALL dates (including zeros for inactive days)
        today = datetime.now().date()
        complete_daily_activity = {}
        for i in range(days):
            date = today - timedelta(days=i)
            complete_daily_activity[str(date)] = int(daily_activity.get(date, 0))
        
        # Simple streak calculation (consecutive days from today backwards)
        all_dates = sorted(user_data['date'].unique(), reverse=True)
        
        streak = 0
        if len(all_dates) > 0:
            for i, date in enumerate(all_dates):
                expected_date = today - timedelta(days=i)
                if date == expected_date:
                    streak += 1
                else:
                    break
        
        return {
            'active_days': active_days, 
            'streak': streak, 
            'daily_activity': complete_daily_activity
        }
    
    def get_drop_off_points(self, user_id):
        """Find screens that most often end sessions"""
        user_data = self.df[self.df['user_pseudo_id'] == user_id].copy()
        user_data = user_data.sort_values(['session_id', 'event_timestamp'])
        user_data['screen_name'] = user_data['screen_name'].apply(self.clean_screen_names)
        
        last_screens = []
        for session_id, session_data in user_data.groupby('session_id'):
            screens = session_data[session_data['screen_name'] != 'Unknown']['screen_name'].values
            if len(screens) > 0:
                last_screens.append(screens[-1])
        
        if len(last_screens) == 0:
            return []
        
        screen_counts = Counter(last_screens)
        return screen_counts.most_common(3)
    
    def get_warning_signs_precursors(self, user_id):
        """Find screens that precede 'warningsigns' screen"""
        user_data = self.df[self.df['user_pseudo_id'] == user_id].copy()
        user_data = user_data.sort_values('event_timestamp')
        user_data['screen_name'] = user_data['screen_name'].apply(self.clean_screen_names)
        
        precursors = []
        for i, row in user_data.iterrows():
            if 'warning' in row['screen_name'].lower():
                # Look back 2-3 screens
                lookback = max(0, i - 3)
                preceding = user_data.iloc[lookback:i]['screen_name'].values
                preceding = [s for s in preceding if s != 'Unknown']
                if len(preceding) > 0:
                    precursors.append(preceding[-1])
        
        if len(precursors) == 0:
            return []
        
        precursor_counts = Counter(precursors)
        return precursor_counts.most_common(3)
    
    def get_mood_metrics(self, user_id, days=7):
        """Calculate mood metrics for user (1-5 scale)"""
        cutoff = datetime.now() - timedelta(days=days)
        
        # Filter mood_rated events for this user (check both event names)
        mood_events = self.df[
            (self.df['user_pseudo_id'] == user_id) & 
            ((self.df['event_name'] == 'mood_submitted') | (self.df['event_name'] == 'mood_rated')) &
            (self.df['event_time'] >= cutoff)
        ].copy()
        
        if len(mood_events) == 0:
            return {
                'average_mood': None,
                'mood_count': 0,
                'mood_distribution': {},
                'mood_by_context': {},
                'recent_moods': []
            }
        
        # Extract mood values directly from CSV columns (mood_value and mood_context are columns)
        mood_values = []
        mood_contexts = []
        recent_moods = []
        
        for _, row in mood_events.iterrows():
            # mood_value is a column in the CSV, not in event_params
            mood_value = row.get('mood_value')
            mood_context = row.get('mood_context', 'unknown')
            
            # Handle NaN values
            if pd.isna(mood_value):
                continue
            
            if mood_value is not None:
                try:
                    mood_val = int(float(mood_value))  # Handle float values like 2.0
                    if 1 <= mood_val <= 5:
                        mood_values.append(mood_val)
                        if pd.notna(mood_context):
                            mood_contexts.append(str(mood_context))
                        else:
                            mood_contexts.append('unknown')
                        recent_moods.append({
                            'value': mood_val,
                            'context': str(mood_context) if pd.notna(mood_context) else 'unknown',
                            'time': row['event_time'].isoformat(),
                            'screen': row.get('screen_name', 'Unknown')
                        })
                except (ValueError, TypeError):
                    continue
        
        if len(mood_values) == 0:
            return {
                'average_mood': None,
                'mood_count': 0,
                'mood_distribution': {},
                'mood_by_context': {},
                'recent_moods': []
            }
        
        # Calculate metrics
        average_mood = sum(mood_values) / len(mood_values)
        
        # Distribution (count of each rating 1-5)
        distribution = Counter(mood_values)
        mood_distribution = {i: distribution.get(i, 0) for i in range(1, 6)}
        
        # Mood by context
        context_moods = defaultdict(list)
        for ctx, val in zip(mood_contexts, mood_values):
            context_moods[ctx].append(val)
        mood_by_context = {
            ctx: round(sum(vals) / len(vals), 2) 
            for ctx, vals in context_moods.items()
        }
        
        # Sort recent moods by time (newest first) and take last 10
        recent_moods_sorted = sorted(recent_moods, key=lambda x: x['time'], reverse=True)[:10]
        
        return {
            'average_mood': round(average_mood, 2),
            'mood_count': len(mood_values),
            'mood_distribution': mood_distribution,
            'mood_by_context': mood_by_context,
            'recent_moods': recent_moods_sorted
        }
    
    def get_mood_trend(self, user_id):
        """Determine if mood is improving, declining, or stable"""
        # Compare last 7 days vs previous 7 days
        now = datetime.now()
        last_7_start = now - timedelta(days=7)
        prev_7_start = now - timedelta(days=14)
        
        last_7_moods = []
        prev_7_moods = []
        
        # Check both event names (mood_rated and mood_submitted)
        mood_events = self.df[
            (self.df['user_pseudo_id'] == user_id) & 
            ((self.df['event_name'] == 'mood_submitted') | (self.df['event_name'] == 'mood_rated'))
        ].copy()
        
        for _, row in mood_events.iterrows():
            mood_value = row.get('mood_value')
            event_time = row['event_time']
            
            # Handle NaN values
            if pd.isna(mood_value):
                continue
            
            if mood_value is not None:
                try:
                    mood_val = int(float(mood_value))  # Handle float values
                    if 1 <= mood_val <= 5:
                        if last_7_start <= event_time <= now:
                            last_7_moods.append(mood_val)
                        elif prev_7_start <= event_time < last_7_start:
                            prev_7_moods.append(mood_val)
                except (ValueError, TypeError):
                    continue
        
        if len(last_7_moods) == 0 or len(prev_7_moods) == 0:
            return 'insufficient_data'
        
        last_7_avg = sum(last_7_moods) / len(last_7_moods)
        prev_7_avg = sum(prev_7_moods) / len(prev_7_moods)
        
        diff = last_7_avg - prev_7_avg
        
        if diff > 0.3:
            return 'improving'
        elif diff < -0.3:
            return 'declining'
        else:
            return 'stable'
    
    def calculate_user_metrics(self, user_id):
        """Calculate all metrics for one user"""
        return {
            'user_id': user_id,
            'top_screens_7d': self.get_top_screens(user_id, days=7),
            'top_screens_30d': self.get_top_screens(user_id, days=30),
            'typical_flows': self.get_typical_flows(user_id),
            'typical_flows_30d': self.get_typical_flows(user_id),
            'recently_used': self.get_recently_used_screens(user_id),
            'return_usage_7d': self.get_return_usage(user_id, days=7),
            'return_usage_30d': self.get_return_usage(user_id, days=30),
            'drop_off_points': self.get_drop_off_points(user_id),
            'warning_signs_precursors': self.get_warning_signs_precursors(user_id),
            'mood_metrics_7d': self.get_mood_metrics(user_id, days=7),
            'mood_metrics_30d': self.get_mood_metrics(user_id, days=30),
            'mood_trend': self.get_mood_trend(user_id),
        }
    
    def process_all_users(self):
        """Process metrics for all users"""
        for user_id in self.users:
            self.metrics_by_user[user_id] = self.calculate_user_metrics(user_id)
            self.graphs_by_user[user_id] = self.build_user_graph(user_id)
    
    def export_metrics_json(self, output_path):
        """Export metrics as JSON for dashboard"""
        with open(output_path, 'w') as f:
            # Convert tuples to lists for JSON serialization
            export_data = {}
            for user_id, metrics in self.metrics_by_user.items():
                user_export = metrics.copy()
                user_export['top_screens_7d'] = [(s, int(c)) for s, c in metrics['top_screens_7d']]
                user_export['top_screens_30d'] = [(s, int(c)) for s, c in metrics['top_screens_30d']]
                user_export['typical_flows'] = [[list(path), int(count)] for path, count in metrics['typical_flows']]
                user_export['typical_flows_30d'] = [[list(path), int(count)] for path, count in metrics.get('typical_flows_30d', metrics['typical_flows'])]
                user_export['drop_off_points'] = [(s, int(c)) for s, c in metrics['drop_off_points']]
                user_export['warning_signs_precursors'] = [(s, int(c)) for s, c in metrics['warning_signs_precursors']]
                export_data[user_id] = user_export
            
            json.dump(export_data, f, indent=2)
    
    def get_summary_stats(self):
        """Get high-level summary of the dataset"""
        return {
            'total_users': len(self.users),
            'total_events': len(self.df),
            'date_range': {
                'start': self.df['event_time'].min().isoformat(),
                'end': self.df['event_time'].max().isoformat()
            },
            'platforms': self.df['platform'].value_counts().to_dict(),
            'unique_screens': self.df['screen_name'].nunique()
        }

# Main execution
if __name__ == '__main__':
    import sys
    
    # Accept CSV path as command-line argument, or use default
    if len(sys.argv) > 1:
        csv_path = sys.argv[1]
    else:
        csv_path = 'events_data.csv'
    
    pipeline = MinplanAnalyticsPipeline(csv_path)
    
    # Print summary
    print("=" * 60)
    print("MINPLAN GA4 ANALYTICS PIPELINE")
    print("=" * 60)
    
    summary = pipeline.get_summary_stats()
    print(f"\nDataset Summary:")
    print(f"  Total Users: {summary['total_users']}")
    print(f"  Total Events: {summary['total_events']}")
    print(f"  Unique Screens: {summary['unique_screens']}")
    print(f"  Date Range: {summary['date_range']['start']} to {summary['date_range']['end']}")
    print(f"  Platforms: {summary['platforms']}")
    
    # Process all users
    print(f"\nProcessing {len(pipeline.users)} users...")
    pipeline.process_all_users()
    
    # Export metrics
    pipeline.export_metrics_json('metrics.json')
    print(f"Metrics exported to metrics.json")
    
    # Show example output for first user
    if len(pipeline.users) > 0:
        example_user = pipeline.users[0]
        print(f"\n" + "=" * 60)
        print(f"EXAMPLE: User {example_user[:16]}...")
        print("=" * 60)
        
        metrics = pipeline.metrics_by_user[example_user]
        
        print(f"\n📊 Top Screens (Last 7 Days):")
        for screen, count in metrics['top_screens_7d']:
            print(f"  • {screen}: {count} views")
        
        print(f"\n🚀 Typical User Flows:")
        for path, count in metrics['typical_flows']:
            print(f"  • {' → '.join(path)}: {count} times")
        
        print(f"\n⏱️  Recently Used:")
        for item in metrics['recently_used'][:3]:
            print(f"  • {item['screen']} ({item['time'][:10]})")
        
        print(f"\n📈 Return Usage (Last 7 Days):")
        ru = metrics['return_usage_7d']
        print(f"  • Active Days: {ru['active_days']}")
        print(f"  • Current Streak: {ru['streak']}")
        
        if metrics['drop_off_points']:
            print(f"\n🛑 Most Common Exit Screens:")
            for screen, count in metrics['drop_off_points']:
                print(f"  • {screen}: {count} sessions ended")
        
        if metrics['warning_signs_precursors']:
            print(f"\n⚠️  Screens Before Warning Signs:")
            for screen, count in metrics['warning_signs_precursors']:
                print(f"  • {screen}: {count} times")
    
    print(f"\n✅ Pipeline complete!")
