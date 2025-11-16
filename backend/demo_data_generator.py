"""
Demo Data Generator for Contact Center AI
Generates realistic sample data for testing and demonstration purposes
"""

import random
from datetime import datetime, timedelta
from typing import List, Dict
import json

# Sample data pools
FIRST_NAMES = [
    "James", "Mary", "John", "Patricia", "Robert", "Jennifer", "Michael", "Linda",
    "William", "Elizabeth", "David", "Barbara", "Richard", "Susan", "Joseph", "Jessica"
]

LAST_NAMES = [
    "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
    "Rodriguez", "Martinez", "Hernandez", "Lopez", "Wilson", "Anderson", "Thomas", "Taylor"
]

AGENT_NAMES = [
    ("Sarah", "Johnson"), ("Mike", "Chen"), ("Emily", "Rodriguez"), ("David", "Kim"),
    ("Jessica", "Patel"), ("Chris", "Anderson"), ("Amanda", "Lee"), ("Ryan", "Martinez"),
    ("Nicole", "Singh"), ("Brandon", "Taylor")
]

CUSTOMER_ISSUES = [
    "Account access problem",
    "Billing inquiry",
    "Password reset request",
    "Product feature question",
    "Technical support needed",
    "Upgrade request",
    "Cancellation inquiry",
    "Payment issue",
    "Service outage report",
    "General information request"
]

CHANNELS = ["voice", "chat", "email", "sms"]

AGENT_PHRASES = {
    "greeting": [
        "Hello, thank you for contacting us. My name is {name}, how can I help you today?",
        "Hi, this is {name}. How may I assist you?",
        "Good {time}, welcome to our support center. This is {name}, how can I help?",
        "Thank you for calling. My name is {name}. What can I do for you today?"
    ],
    "acknowledgment": [
        "I understand your concern.",
        "I see what you're saying.",
        "That's a great question.",
        "I appreciate you bringing this to our attention.",
        "Let me help you with that."
    ],
    "resolution": [
        "I've resolved the issue for you.",
        "The problem has been fixed.",
        "Your account is now updated.",
        "I've processed your request.",
        "Everything should be working now."
    ],
    "closing": [
        "Is there anything else I can help you with today?",
        "Thank you for contacting us. Have a great day!",
        "I'm glad I could help. Feel free to reach out if you need anything else.",
        "Thanks for your patience. Have a wonderful day!"
    ]
}

CUSTOMER_PHRASES = {
    "calm": [
        "I need help with my account.",
        "Can you help me reset my password?",
        "I have a question about my bill.",
        "How do I upgrade my service?"
    ],
    "frustrated": [
        "This is really frustrating. I've been trying to fix this for hours.",
        "I don't understand why this isn't working.",
        "I've called multiple times about this issue.",
        "This shouldn't be this complicated."
    ],
    "angry": [
        "This is unacceptable! I want to speak to a manager!",
        "I've been a customer for years and this is how you treat me?",
        "I'm extremely disappointed with your service.",
        "This is the worst customer service I've ever experienced."
    ]
}


def generate_customer(customer_id: str) -> Dict:
    """Generate a random customer profile"""
    first_name = random.choice(FIRST_NAMES)
    last_name = random.choice(LAST_NAMES)

    return {
        "id": customer_id,
        "first_name": first_name,
        "last_name": last_name,
        "email": f"{first_name.lower()}.{last_name.lower()}@example.com",
        "phone": f"+1-{random.randint(200, 999)}-{random.randint(100, 999)}-{random.randint(1000, 9999)}",
        "preferred_language": "en",
        "preferred_channels": random.sample(CHANNELS, k=random.randint(1, 3)),
        "timezone": "America/New_York",
        "lifetime_value": round(random.uniform(100, 10000), 2),
        "churn_risk_score": round(random.uniform(0.0, 1.0), 2),
        "current_emotional_state": random.choice(["calm", "frustrated", "satisfied", "confused"]),
        "patience_level": round(random.uniform(0.3, 1.0), 2),
        "communication_style": random.choice(["professional", "casual", "direct"])
    }


def generate_agent(agent_id: str, name_tuple: tuple) -> Dict:
    """Generate a random agent profile"""
    first_name, last_name = name_tuple

    technical_skills = random.sample([
        "billing", "technical_support", "account_management", "sales",
        "troubleshooting", "product_knowledge", "escalation_handling"
    ], k=random.randint(2, 5))

    return {
        "id": agent_id,
        "first_name": first_name,
        "last_name": last_name,
        "employee_id": f"EMP{random.randint(1000, 9999)}",
        "email": f"{first_name.lower()}.{last_name.lower()}@contactcenter.com",
        "skills": {
            "technical_skills": technical_skills,
            "language_skills": ["en", random.choice(["es", "fr", "de", "zh"])],
            "skill_levels": {skill: round(random.uniform(0.6, 1.0), 2) for skill in technical_skills}
        },
        "emotional_profile": {
            "patience_level": round(random.uniform(0.5, 1.0), 2),
            "empathy_score": round(random.uniform(0.6, 1.0), 2),
            "stress_tolerance": round(random.uniform(0.5, 1.0), 2)
        },
        "performance_metrics": {
            "first_call_resolution_rate": round(random.uniform(0.7, 0.95), 2),
            "customer_satisfaction_avg": round(random.uniform(3.5, 5.0), 1),
            "avg_handle_time": random.randint(180, 480)
        },
        "current_interactions": 0,
        "max_interactions": random.randint(3, 6),
        "preferred_channels": random.sample(CHANNELS, k=random.randint(2, 4))
    }


def generate_transcript(channel: str, emotion: str, duration_minutes: int) -> List[Dict]:
    """Generate a realistic conversation transcript"""
    transcript = []
    time_offset = 0

    # Greeting
    agent_name = random.choice([name[0] for name in AGENT_NAMES])
    time_of_day = random.choice(["morning", "afternoon", "evening"])
    greeting = random.choice(AGENT_PHRASES["greeting"]).format(name=agent_name, time=time_of_day)

    transcript.append({
        "timestamp": datetime.utcnow() - timedelta(minutes=duration_minutes) + timedelta(seconds=time_offset),
        "speaker": "agent",
        "text": greeting,
        "confidence": 0.95
    })
    time_offset += 10

    # Customer issue
    customer_phrase = random.choice(CUSTOMER_PHRASES.get(emotion, CUSTOMER_PHRASES["calm"]))
    transcript.append({
        "timestamp": datetime.utcnow() - timedelta(minutes=duration_minutes) + timedelta(seconds=time_offset),
        "speaker": "customer",
        "text": customer_phrase,
        "confidence": 0.92
    })
    time_offset += 15

    # Acknowledgment
    transcript.append({
        "timestamp": datetime.utcnow() - timedelta(minutes=duration_minutes) + timedelta(seconds=time_offset),
        "speaker": "agent",
        "text": random.choice(AGENT_PHRASES["acknowledgment"]),
        "confidence": 0.96
    })
    time_offset += 20

    # Back and forth (2-4 exchanges)
    num_exchanges = random.randint(2, 4)
    for _ in range(num_exchanges):
        # Customer
        transcript.append({
            "timestamp": datetime.utcnow() - timedelta(minutes=duration_minutes) + timedelta(seconds=time_offset),
            "speaker": "customer",
            "text": random.choice([
                "Can you explain that in more detail?",
                "Okay, I understand.",
                "How long will this take?",
                "Is there anything else I need to do?"
            ]),
            "confidence": 0.90
        })
        time_offset += 12

        # Agent
        transcript.append({
            "timestamp": datetime.utcnow() - timedelta(minutes=duration_minutes) + timedelta(seconds=time_offset),
            "speaker": "agent",
            "text": random.choice([
                "Let me check that for you.",
                "I'll process that right now.",
                "Here's what we can do...",
                "I've updated your account."
            ]),
            "confidence": 0.94
        })
        time_offset += 18

    # Resolution
    transcript.append({
        "timestamp": datetime.utcnow() - timedelta(minutes=duration_minutes) + timedelta(seconds=time_offset),
        "speaker": "agent",
        "text": random.choice(AGENT_PHRASES["resolution"]),
        "confidence": 0.97
    })
    time_offset += 15

    # Customer satisfaction
    satisfaction_phrases = {
        "high": ["Perfect, thank you!", "That's exactly what I needed.", "Great, thanks for your help!"],
        "medium": ["Okay, thank you.", "Alright, thanks.", "I appreciate it."],
        "low": ["I guess that's better than nothing.", "Okay...", "Thanks I suppose."]
    }
    satisfaction_level = random.choice(["high", "medium", "low"]) if emotion != "angry" else "low"

    transcript.append({
        "timestamp": datetime.utcnow() - timedelta(minutes=duration_minutes) + timedelta(seconds=time_offset),
        "speaker": "customer",
        "text": random.choice(satisfaction_phrases[satisfaction_level]),
        "confidence": 0.93
    })
    time_offset += 8

    # Closing
    transcript.append({
        "timestamp": datetime.utcnow() - timedelta(minutes=duration_minutes) + timedelta(seconds=time_offset),
        "speaker": "agent",
        "text": random.choice(AGENT_PHRASES["closing"]),
        "confidence": 0.95
    })

    return transcript


def generate_interaction(
    interaction_id: str,
    customer_id: str,
    agent_id: str,
    days_ago: int = 0
) -> Dict:
    """Generate a random interaction"""
    channel = random.choice(CHANNELS)
    emotion = random.choice(["calm", "frustrated", "satisfied", "confused", "angry"])
    duration_minutes = random.randint(3, 20)

    start_time = datetime.utcnow() - timedelta(days=days_ago, hours=random.randint(0, 23), minutes=random.randint(0, 59))
    end_time = start_time + timedelta(minutes=duration_minutes)

    # Generate transcript
    transcript = generate_transcript(channel, emotion, duration_minutes)

    # Determine resolution and satisfaction based on emotion
    is_resolved = random.random() > 0.2 if emotion in ["calm", "satisfied"] else random.random() > 0.4

    satisfaction_map = {
        "calm": random.uniform(3.5, 5.0),
        "satisfied": random.uniform(4.0, 5.0),
        "confused": random.uniform(3.0, 4.0),
        "frustrated": random.uniform(2.0, 3.5),
        "angry": random.uniform(1.0, 2.5)
    }
    customer_satisfaction = satisfaction_map.get(emotion, 3.5)

    sentiment_score_map = {
        "calm": random.uniform(0.3, 0.7),
        "satisfied": random.uniform(0.6, 1.0),
        "confused": random.uniform(0.0, 0.4),
        "frustrated": random.uniform(-0.4, 0.1),
        "angry": random.uniform(-1.0, -0.5)
    }
    sentiment_score = sentiment_score_map.get(emotion, 0.0)

    return {
        "id": interaction_id,
        "customer_id": customer_id,
        "agent_id": agent_id,
        "channel": channel,
        "status": "completed",
        "start_time": start_time.isoformat(),
        "end_time": end_time.isoformat(),
        "priority": random.randint(2, 4),
        "transcript_segments": transcript,
        "overall_sentiment": sentiment_score,
        "emotional_state": emotion,
        "sentiment_confidence": round(random.uniform(0.75, 0.95), 2),
        "escalation_risk": round(random.uniform(0.0, 0.3), 2) if emotion != "angry" else round(random.uniform(0.6, 1.0), 2),
        "is_resolved": is_resolved,
        "resolution_type": random.choice(["immediate", "escalated", "scheduled_callback"]) if is_resolved else None,
        "customer_satisfaction": round(customer_satisfaction, 1),
        "tags": random.sample(CUSTOMER_ISSUES, k=random.randint(1, 3)),
        "ai_assistance_count": random.randint(0, 5)
    }


def generate_demo_dataset(
    num_customers: int = 50,
    num_agents: int = 10,
    num_interactions: int = 200
) -> Dict:
    """Generate a complete demo dataset"""
    print(f"Generating demo data: {num_customers} customers, {num_agents} agents, {num_interactions} interactions...")

    # Generate customers
    customers = [
        generate_customer(f"cust_{i:04d}")
        for i in range(1, num_customers + 1)
    ]

    # Generate agents
    agents = [
        generate_agent(f"agent_{i:03d}", AGENT_NAMES[i % len(AGENT_NAMES)])
        for i in range(1, num_agents + 1)
    ]

    # Generate interactions (distributed over last 30 days)
    interactions = []
    for i in range(1, num_interactions + 1):
        customer_id = random.choice(customers)["id"]
        agent_id = random.choice(agents)["id"]
        days_ago = random.randint(0, 30)

        interaction = generate_interaction(
            f"int_{i:05d}",
            customer_id,
            agent_id,
            days_ago
        )
        interactions.append(interaction)

    dataset = {
        "customers": customers,
        "agents": agents,
        "interactions": interactions,
        "metadata": {
            "generated_at": datetime.utcnow().isoformat(),
            "num_customers": num_customers,
            "num_agents": num_agents,
            "num_interactions": num_interactions
        }
    }

    print(f"✓ Generated {num_customers} customers")
    print(f"✓ Generated {num_agents} agents")
    print(f"✓ Generated {num_interactions} interactions")

    return dataset


def save_demo_data(dataset: Dict, output_file: str = "demo_data.json"):
    """Save demo dataset to JSON file"""
    with open(output_file, 'w') as f:
        json.dump(dataset, f, indent=2)
    print(f"✓ Demo data saved to {output_file}")


if __name__ == "__main__":
    # Generate demo data
    demo_data = generate_demo_dataset(
        num_customers=50,
        num_agents=10,
        num_interactions=200
    )

    # Save to file
    save_demo_data(demo_data)

    print("\nDemo data generation complete!")
    print("\nSample Statistics:")
    print(f"- Channels: {set(i['channel'] for i in demo_data['interactions'])}")
    print(f"- Emotions: {set(i['emotional_state'] for i in demo_data['interactions'])}")
    print(f"- Resolution Rate: {sum(1 for i in demo_data['interactions'] if i['is_resolved']) / len(demo_data['interactions']) * 100:.1f}%")
    print(f"- Avg Customer Satisfaction: {sum(i['customer_satisfaction'] for i in demo_data['interactions']) / len(demo_data['interactions']):.2f}/5.0")
