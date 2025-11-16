# Contact Center AI - API Documentation

## Overview

The Contact Center AI Platform provides a comprehensive RESTful API for managing customer interactions, AI-powered insights, intelligent routing, quality management, workforce optimization, and analytics.

**Base URL**: `http://localhost:8000`

**API Documentation**: `http://localhost:8000/docs` (Swagger UI)

**Alternative Documentation**: `http://localhost:8000/redoc` (ReDoc)

## Authentication

### JWT Authentication (Future Implementation)

```http
POST /api/auth/login
Content-Type: application/json

{
  "username": "agent@example.com",
  "password": "password123"
}
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

**Usage:**
```http
Authorization: Bearer <access_token>
```

---

## Core API Endpoints

### 1. AI Context Management

#### Get Customer Context

Retrieve comprehensive AI-powered customer context.

```http
GET /api/context/customer/{customer_id}
```

**Parameters:**
- `customer_id` (path, required): Unique customer identifier

**Response:** `200 OK`
```json
{
  "customer_id": "cust_12345",
  "interaction_history": [...],
  "preferences": {
    "preferred_channels": ["voice", "chat"],
    "contact_time_preferences": {},
    "language_preference": "en",
    "accessibility_needs": []
  },
  "emotional_profile": {
    "current_state": "calm",
    "patience_level": 0.7,
    "communication_style": "professional"
  },
  "predicted_needs": [],
  "lifetime_value": 2500.50,
  "churn_risk": 0.15,
  "last_interaction": "2024-11-15T14:30:00Z",
  "context_summary": "Loyal customer with consistent positive interactions..."
}
```

#### Update Customer Context

```http
POST /api/context/customer/{customer_id}
Content-Type: application/json
```

**Request Body:**
```json
{
  "customer_id": "cust_12345",
  "emotional_profile": {
    "current_state": "frustrated",
    "patience_level": 0.4
  },
  "lifetime_value": 2600.00,
  "churn_risk": 0.25
}
```

**Response:** `200 OK`
```json
{
  "message": "Customer context updated successfully",
  "context_version": 5,
  "updated_at": "2024-11-16T10:30:00Z"
}
```

#### Get Customer Interaction History

```http
GET /api/context/customer/{customer_id}/history?limit=20&days=30
```

**Parameters:**
- `customer_id` (path, required)
- `limit` (query, optional): Maximum interactions to return (default: 20)
- `days` (query, optional): Days to look back (default: 30)

**Response:** `200 OK`
```json
{
  "customer_id": "cust_12345",
  "total_interactions": 8,
  "date_range": {
    "start": "2024-10-16T00:00:00Z",
    "end": "2024-11-16T00:00:00Z"
  },
  "interactions": [
    {
      "interaction_id": "int_001",
      "channel": "voice",
      "status": "completed",
      "start_time": "2024-11-15T14:30:00Z",
      "duration_minutes": 8.5,
      "sentiment": {
        "overall_sentiment": 0.6,
        "emotional_state": "satisfied"
      }
    }
  ]
}
```

#### Get AI Recommendations

```http
GET /api/context/recommendations/{customer_id}?agent_id=agent_123
```

**Response:** `200 OK`
```json
[
  {
    "recommendation_id": "rec_001",
    "customer_id": "cust_12345",
    "agent_id": "agent_123",
    "recommendation_type": "next_best_action",
    "content": "Offer premium support upgrade based on interaction history",
    "confidence": 0.85,
    "next_best_actions": [
      {
        "action_type": "upsell",
        "description": "Present premium support package",
        "confidence": 0.85,
        "priority": 2
      }
    ],
    "created_at": "2024-11-16T10:30:00Z"
  }
]
```

---

### 2. Interaction Management

#### Create Interaction

```http
POST /api/interactions/
Content-Type: application/json
```

**Request Body:**
```json
{
  "id": "int_001",
  "customer_id": "cust_12345",
  "agent_id": "agent_123",
  "channel": "voice",
  "status": "active",
  "priority": 3
}
```

**Response:** `200 OK`

#### Get Interaction

```http
GET /api/interactions/{interaction_id}
```

**Response:** `200 OK`
```json
{
  "id": "int_001",
  "customer_id": "cust_12345",
  "agent_id": "agent_123",
  "channel": "voice",
  "status": "active",
  "start_time": "2024-11-16T10:30:00Z",
  "transcript": [
    {
      "timestamp": "2024-11-16T10:30:05Z",
      "speaker": "customer",
      "text": "I need help with my account",
      "confidence": 0.95
    }
  ],
  "sentiment": {
    "overall_sentiment": 0.1,
    "emotional_state": "confused",
    "confidence": 0.8
  }
}
```

#### Add Transcript Segment

```http
POST /api/interactions/{interaction_id}/transcript
Content-Type: application/json
```

**Request Body:**
```json
{
  "timestamp": "2024-11-16T10:30:10Z",
  "speaker": "agent",
  "text": "I'd be happy to help you with your account. What seems to be the issue?",
  "confidence": 0.98
}
```

**Response:** `200 OK`
```json
{
  "message": "Transcript segment added successfully"
}
```

#### WebSocket Connection

```javascript
const ws = new WebSocket(
  'ws://localhost:8000/api/interactions/ws/client_123?client_type=agent&agent_id=agent_123'
);

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Received:', data);
};

// Subscribe to interaction
ws.send(JSON.stringify({
  type: 'subscribe_to_interaction',
  interaction_id: 'int_001'
}));
```

---

### 3. Intelligent Routing

#### Route Interaction

```http
POST /api/routing/route?interaction_id=int_001
Content-Type: application/json
```

**Request Body:**
```json
{
  "customer_emotional_state": "frustrated",
  "required_skills": ["technical_support", "billing"],
  "priority": 4,
  "channel": "voice",
  "language_requirement": "en"
}
```

**Response:** `200 OK`
```json
{
  "agent_id": "agent_123",
  "confidence": 0.87,
  "estimated_wait_time": 45,
  "routing_reason": "Best skill match and emotional compatibility",
  "alternative_agents": ["agent_456", "agent_789"]
}
```

#### Get Queue Status

```http
GET /api/routing/queue-status
```

**Response:** `200 OK`
```json
[
  {
    "queue_id": "general",
    "queue_name": "General Support",
    "waiting_interactions": 5,
    "average_wait_time": 120,
    "available_agents": 3,
    "longest_wait_time": 300
  }
]
```

#### Predict Wait Time

```http
GET /api/routing/predict-wait-time/technical?priority=3
```

**Response:** `200 OK`
```json
{
  "queue_id": "technical",
  "predicted_wait_time": 180,
  "confidence": 0.75,
  "factors": ["current_queue_length", "agent_availability", "priority_level"]
}
```

#### Get Agent-Customer Compatibility

```http
GET /api/routing/agent-compatibility/agent_123/cust_12345
```

**Response:** `200 OK`
```json
{
  "agent_id": "agent_123",
  "customer_id": "cust_12345",
  "compatibility_score": 0.85,
  "factors": {
    "emotional_compatibility": 0.9,
    "skill_match": 0.8,
    "language_match": 1.0,
    "historical_success": 0.85
  },
  "recommendation": "Highly compatible - recommended pairing"
}
```

---

### 4. Quality Management

#### Get Interaction Quality Score

```http
GET /api/quality/score/{interaction_id}
```

**Response:** `200 OK`
```json
{
  "interaction_id": "int_001",
  "overall_score": 85.5,
  "compliance_score": 92.0,
  "customer_satisfaction_score": 88.0,
  "resolution_effectiveness": 80.0,
  "communication_quality": 82.0,
  "areas_for_improvement": [
    "Response time could be improved",
    "Consider proactive communication"
  ],
  "coaching_recommendations": [
    "Review escalation procedures",
    "Practice active listening techniques"
  ]
}
```

---

### 5. Workforce Management

#### Get Demand Forecast

```http
GET /api/workforce/forecast?date=2024-11-17&interval=hourly
```

**Response:** `200 OK`
```json
{
  "forecast_date": "2024-11-17T00:00:00Z",
  "interval": "hourly",
  "forecasts": [
    {
      "hour": 9,
      "predicted_volume": 45,
      "confidence_interval": [38, 52],
      "confidence": 0.82
    }
  ]
}
```

#### Get Agent Schedule

```http
GET /api/workforce/schedule/agent_123?start_date=2024-11-16&end_date=2024-11-22
```

---

### 6. Analytics & Reporting

#### Get Executive Dashboard

```http
GET /api/analytics/executive-dashboard
```

**Response:** `200 OK`
```json
{
  "date": "2024-11-16",
  "key_metrics": [
    {
      "name": "Customer Satisfaction",
      "value": 4.2,
      "unit": "score",
      "trend": "up",
      "change_percentage": 5.2,
      "target": 4.0,
      "status": "good"
    }
  ],
  "customer_satisfaction": 4.2,
  "operational_efficiency": 0.78,
  "cost_per_interaction": 8.75
}
```

#### Get Real-time Metrics

```http
GET /api/analytics/real-time-metrics
```

**Response:** `200 OK`
```json
{
  "timestamp": "2024-11-16T10:30:00Z",
  "active_interactions": 23,
  "queued_interactions": 8,
  "available_agents": 15,
  "busy_agents": 18,
  "average_wait_time": 45,
  "service_level_today": 0.873
}
```

#### Predict Customer Lifetime Value

```http
GET /api/analytics/customer-lifetime-value/cust_12345
```

**Response:** `200 OK`
```json
{
  "customer_id": "cust_12345",
  "predicted_clv": 2450.75,
  "confidence": 0.82,
  "time_horizon": "24_months",
  "factors": {
    "interaction_frequency": 0.3,
    "satisfaction_scores": 0.25,
    "product_usage": 0.2
  }
}
```

#### Predict Customer Churn

```http
GET /api/analytics/churn-prediction/cust_12345
```

**Response:** `200 OK`
```json
{
  "customer_id": "cust_12345",
  "churn_probability": 0.23,
  "risk_level": "medium",
  "confidence": 0.87,
  "key_indicators": [
    "Decreased interaction frequency",
    "Lower satisfaction scores"
  ],
  "intervention_recommendations": [
    {
      "action": "personal_outreach",
      "priority": "high",
      "timeline": "within_48_hours",
      "expected_impact": 0.65
    }
  ]
}
```

#### Generate Analytics Report

```http
POST /api/analytics/generate-report
Content-Type: application/json
```

**Request Body:**
```json
{
  "report_type": "monthly_performance",
  "date_range": {
    "start": "2024-10-01",
    "end": "2024-10-31"
  }
}
```

**Response:** `200 OK`
```json
{
  "report_id": "report_20241116_103000",
  "report_type": "monthly_performance",
  "generated_at": "2024-11-16T10:30:00Z",
  "data": {
    "summary": {
      "total_interactions": 1250,
      "unique_customers": 890,
      "average_satisfaction": 4.1
    }
  },
  "insights": [
    "Voice channel shows highest customer satisfaction scores",
    "Peak volume occurs between 2-4 PM daily"
  ],
  "recommendations": [
    "Increase chat agent training on technical issues",
    "Consider staffing adjustments for afternoon peak hours"
  ]
}
```

---

## Error Responses

All endpoints return standard HTTP status codes and error responses:

### 400 Bad Request
```json
{
  "detail": "Invalid request parameters"
}
```

### 404 Not Found
```json
{
  "detail": "Customer not found"
}
```

### 500 Internal Server Error
```json
{
  "detail": "Failed to update customer context: Database error"
}
```

---

## Rate Limiting

- **Rate Limit**: 60 requests per minute per IP
- **Headers**:
  - `X-RateLimit-Limit`: Maximum requests allowed
  - `X-RateLimit-Remaining`: Remaining requests
  - `X-RateLimit-Reset`: Timestamp when limit resets

---

## WebSocket Events

### Message Types

**From Server:**
- `INTERACTION_CREATED`: New interaction created
- `INTERACTION_UPDATED`: Interaction status changed
- `TRANSCRIPT_UPDATED`: New transcript segment
- `SENTIMENT_UPDATED`: Sentiment analysis complete
- `AGENT_STATUS_CHANGED`: Agent availability changed
- `CONNECTION_ACK`: Connection acknowledged
- `ERROR`: Error occurred

**From Client:**
- `subscribe_to_interaction`: Subscribe to interaction updates
- `unsubscribe_from_interaction`: Unsubscribe from updates
- `heartbeat_response`: Respond to heartbeat
- `request_interaction_status`: Request current status
- `agent_status_update`: Update agent status

---

## SDKs and Examples

### Python Example

```python
import requests

BASE_URL = "http://localhost:8000"

# Get customer context
response = requests.get(f"{BASE_URL}/api/context/customer/cust_12345")
context = response.json()
print(f"Customer CLV: ${context['lifetime_value']}")

# Create interaction
interaction = {
    "id": "int_new",
    "customer_id": "cust_12345",
    "channel": "voice",
    "priority": 3
}
response = requests.post(f"{BASE_URL}/api/interactions/", json=interaction)
```

### JavaScript Example

```javascript
const BASE_URL = 'http://localhost:8000';

// Get customer context
async function getCustomerContext(customerId) {
  const response = await fetch(`${BASE_URL}/api/context/customer/${customerId}`);
  const context = await response.json();
  return context;
}

// WebSocket connection
const ws = new WebSocket('ws://localhost:8000/api/interactions/ws/agent_123');

ws.onmessage = (event) => {
  const message = JSON.parse(event.data);
  handleMessage(message);
};
```

---

## Versioning

Current API Version: **v1.0**

Future versions will be accessible via: `/api/v2/...`

---

## Support

For API support and questions:
- **Documentation**: http://localhost:8000/docs
- **GitHub Issues**: [Repository Issues](https://github.com/your-org/contact-center-ai/issues)
- **Email**: support@contactcenter.ai

---

## Changelog

### Version 1.0.0 (2024-11-16)
- Initial API release
- Core endpoints for context, interactions, routing, quality, workforce, and analytics
- WebSocket support for real-time updates
- AI-powered recommendations and predictions
