"""
Sample Data Generator for Minplan Suicide Prevention App
Generates realistic GA4 event data with coping activities and warning signs
"""

import pandas as pd
import random
from datetime import datetime, timedelta

def generate_sample_data(num_users=3, days=30):
    """
    Generate realistic Minplan GA4 event data
    
    Args:
        num_users: Number of test users
        days: Number of days to simulate (default 30 for realistic spread)
    """
    
    # Coping activities users do to feel better
    coping_activities = [
        'meditate',
        'play_guitar',
        'go_for_walk',
        'talk_with_friend',
        'journal_writing',
        'breathing_exercise',
        'listen_music',
        'take_bath',
        'read_book',
        'yoga_exercise',
        'creative_draw',
        'pet_therapy',
        'cook_meal',
        'gardening',
        'call_family'
    ]
    
    # Warning signs / triggers users experience
    warning_signs = [
        'social_anxiety',
        'toxic_workplace',
        'financial_stress',
        'relationship_conflict',
        'insomnia',
        'loneliness',
        'hopelessness',
        'panic_attack',
        'self_harm_ideation',
        'major_life_change',
        'public_anxiety',
        'meeting_toxic_coworker'
    ]
    
    # App screens
    screens = [
        'HomeScreen',
        'MoodCheckScreen',
        'CopingActivitiesScreen',
        'WarningSignsScreen',
        'JournalScreen',
        'EmergencyContactsScreen',
        'ResourcesScreen',
        'SettingsScreen'
    ]
    
    platforms = ['IOS', 'ANDROID']
    events = []
    
    # Generate data spanning the last N days
    base_time = datetime.now() - timedelta(days=days)
    
    for user_idx in range(num_users):
        user_id = f"USER{user_idx:04d}{random.randint(1000, 9999)}"
        
        # Each user has different usage patterns
        usage_pattern = random.choice(['morning_person', 'evening_person', 'throughout_day', 'crisis_focused'])
        
        # Create sessions over the date range - ENSURE EVERY DAY HAS ACTIVITY
        session_counter = 0
        for day in range(days):
            current_date = base_time + timedelta(days=day)
            
            # Create 2-4 sessions per day (each with multiple events)
            num_sessions = random.randint(2, 4)
            
            for session_idx in range(num_sessions):
                session_counter += 1
                
                # Each session has 3-7 events to create meaningful flows
                num_events = random.randint(3, 7)
                
                # First event in session
                time_slot = random.choice(['morning', 'afternoon', 'evening'])
                if time_slot == 'morning':
                    hour = random.randint(7, 11)
                elif time_slot == 'afternoon':
                    hour = random.randint(12, 17)
                else:  # evening
                    hour = random.randint(18, 22)
                
                minute = random.randint(0, 59)
                second = random.randint(0, 59)
                
                session_start_time = current_date.replace(hour=hour, minute=minute, second=second)
                
                for event_idx in range(num_events):
                    # Add some time between events in a session (1-30 minutes)
                    event_time = session_start_time + timedelta(minutes=event_idx * random.randint(1, 30))
                    event_timestamp = int(event_time.timestamp() * 1_000_000)
                    
                    # Use consistent session_id for all events in this session
                    session_id = int(current_date.timestamp() * 10000) + session_counter
                    platform = random.choice(platforms)
                    
                    # Event types: screen_view, coping_activity, warning_sign, mood_rated
                    event_type = random.choices(
                        ['screen_view', 'coping_activity', 'warning_sign', 'mood_rated'],
                        weights=[40, 30, 15, 15]
                    )[0]
                    
                    if event_type == 'screen_view':
                        screen = random.choice(screens)
                        events.append({
                            'user_pseudo_id': user_id,
                            'event_timestamp': event_timestamp,
                            'event_name': 'screen_view',
                            'screen_name': screen,
                            'session_id': session_id,
                            'platform': platform,
                        })
                        
                    elif event_type == 'coping_activity':
                        activity = random.choice(coping_activities)
                        events.append({
                            'user_pseudo_id': user_id,
                            'event_timestamp': event_timestamp,
                            'event_name': 'coping_activity_completed',
                            'screen_name': 'CopingActivitiesScreen',
                            'session_id': session_id,
                            'platform': platform,
                            'activity_type': activity,
                            'duration_minutes': random.randint(5, 45),
                            'helpfulness_rating': random.choices([1, 2, 3, 4, 5], weights=[5, 10, 20, 40, 25])[0]
                        })
                        
                    elif event_type == 'warning_sign':
                        warning = random.choice(warning_signs)
                        severity = random.choices(['low', 'moderate', 'high', 'severe'], weights=[30, 35, 25, 10])[0]
                        events.append({
                            'user_pseudo_id': user_id,
                            'event_timestamp': event_timestamp,
                            'event_name': 'warning_sign_logged',
                            'screen_name': 'WarningSignsScreen',
                            'session_id': session_id,
                            'platform': platform,
                            'warning_type': warning,
                            'severity': severity,
                        })
                        
                    else:  # mood_rated
                        # Mood 1-5, weighted towards lower for crisis app
                        mood_value = random.choices([1, 2, 3, 4, 5], weights=[15, 25, 35, 20, 5])[0]
                        context = random.choice(['morning_check', 'evening_check', 'after_coping', 'after_warning', 'manual'])
                        events.append({
                            'user_pseudo_id': user_id,
                            'event_timestamp': event_timestamp,
                            'event_name': 'mood_rated',
                            'screen_name': 'MoodCheckScreen',
                            'session_id': session_id,
                            'platform': platform,
                            'mood_value': mood_value,
                            'mood_context': context,
                        })
    
    # Create DataFrame
    df = pd.DataFrame(events)
    
    # Sort by user and timestamp
    df = df.sort_values(['user_pseudo_id', 'event_timestamp'])
    
    return df

if __name__ == '__main__':
    print("Generating realistic Minplan suicide prevention data...")
    
    # Generate 30 days of data
    df = generate_sample_data(num_users=3, days=30)
    
    # Save to CSV
    output_path = 'sample_events.csv'
    df.to_csv(output_path, index=False)
    
    print(f"\n✅ Generated {len(df)} events for {df['user_pseudo_id'].nunique()} users")
    print(f"   Saved to: {output_path}")
    print(f"\n📊 Dataset Summary:")
    print(f"   Users: {df['user_pseudo_id'].nunique()}")
    print(f"   Events: {len(df)}")
    
    # Breakdown by event type
    event_breakdown = df['event_name'].value_counts()
    print(f"\n📈 Event Types:")
    for event_type, count in event_breakdown.items():
        print(f"   - {event_type}: {count}")
    
    # Coping activities
    coping_events = df[df['event_name'] == 'coping_activity_completed']
    if len(coping_events) > 0:
        print(f"\n🧘 Coping Activities:")
        activity_counts = coping_events['activity_type'].value_counts().head(5)
        for activity, count in activity_counts.items():
            print(f"   - {activity}: {count} times")
    
    # Warning signs
    warning_events = df[df['event_name'] == 'warning_sign_logged']
    if len(warning_events) > 0:
        print(f"\n⚠️  Warning Signs Logged:")
        warning_counts = warning_events['warning_type'].value_counts().head(5)
        for warning, count in warning_counts.items():
            print(f"   - {warning}: {count} times")
    
    # Mood distribution
    mood_events = df[df['event_name'] == 'mood_rated']
    if len(mood_events) > 0:
        print(f"\n😊 Mood Ratings:")
        mood_dist = mood_events['mood_value'].value_counts().sort_index()
        for mood, count in mood_dist.items():
            emoji = '😔' if mood <= 2 else '😐' if mood == 3 else '😊'
            print(f"   {emoji} {mood}/5: {count} ratings")
    
    print(f"\n\n💡 To test the pipeline:")
    print(f"   1. Make sure 'sample_events.csv' exists in the same folder")
    print(f"   2. Run: python minplan_pipeline.py sample_events.csv")
    print(f"   3. Open dashboard.html in your browser")
