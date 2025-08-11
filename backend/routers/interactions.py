from fastapi import APIRouter, HTTPException, status, WebSocket, WebSocketDisconnect, Query
from models import Interaction, TranscriptSegment, SentimentAnalysis
from storage import json_storage, memory_cache, realtime_interactions
from websocket_manager import websocket_manager, MessageType, ClientType
from typing import List, Optional
import json
from datetime import datetime
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/", response_model=Interaction)
async def create_interaction(interaction: Interaction):
    """Create a new customer interaction"""
    # Save to JSON storage
    success = await json_storage.save_json("interactions", interaction.id, interaction.dict())
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create interaction"
        )
    
    # Cache active interaction
    if interaction.status == "active":
        memory_cache.set(f"active_interaction_{interaction.id}", interaction.dict())
    
    # Start real-time tracking
    realtime_interactions.start_interaction(interaction.id, interaction.dict())
    
    # Broadcast to connected clients
    await websocket_manager.broadcast_to_topic(f"interaction_{interaction.id}", {
        "type": MessageType.INTERACTION_CREATED,
        "interaction_id": interaction.id,
        "data": interaction.dict()
    })
    
    # Broadcast to supervisors and relevant agents
    await websocket_manager.broadcast_to_type(ClientType.SUPERVISOR, {
        "type": MessageType.INTERACTION_CREATED,
        "interaction_id": interaction.id,
        "data": interaction.dict()
    })
    
    return interaction

@router.get("/{interaction_id}", response_model=Interaction)
async def get_interaction(interaction_id: str):
    """Get interaction by ID"""
    # Check active interactions cache first
    cached_interaction = memory_cache.get(f"active_interaction_{interaction_id}")
    if cached_interaction:
        return Interaction(**cached_interaction)
    
    # Load from JSON storage
    interaction_data = await json_storage.load_json("interactions", interaction_id)
    if not interaction_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interaction not found"
        )
    
    return Interaction(**interaction_data)

@router.put("/{interaction_id}", response_model=Interaction)
async def update_interaction(interaction_id: str, interaction: Interaction):
    """Update existing interaction"""
    # Save to JSON storage
    success = await json_storage.save_json("interactions", interaction_id, interaction.dict())
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update interaction"
        )
    
    # Update cache
    if interaction.status == "active":
        memory_cache.set(f"active_interaction_{interaction_id}", interaction.dict())
    else:
        memory_cache.delete(f"active_interaction_{interaction_id}")
    
    # Update real-time tracking
    realtime_interactions.update_interaction(interaction_id, interaction.dict())
    
    # Broadcast update to topic subscribers
    await websocket_manager.broadcast_to_topic(f"interaction_{interaction_id}", {
        "type": MessageType.INTERACTION_UPDATED,
        "interaction_id": interaction_id,
        "data": interaction.dict()
    })
    
    # Broadcast to supervisors
    await websocket_manager.broadcast_to_type(ClientType.SUPERVISOR, {
        "type": MessageType.INTERACTION_UPDATED,
        "interaction_id": interaction_id,
        "data": interaction.dict()
    })
    
    return interaction

@router.get("/customer/{customer_id}", response_model=List[Interaction])
async def get_customer_interactions(customer_id: str, limit: int = 50):
    """Get all interactions for a specific customer"""
    # TODO: Implement efficient customer interaction lookup
    # For now, return mock data
    
    mock_interaction = Interaction(
        id=f"int_{customer_id}_001",
        customer_id=customer_id,
        agent_id="agent_123",
        channel="voice",
        transcript=[
            TranscriptSegment(
                timestamp=datetime.utcnow(),
                speaker="customer",
                text="I need help with my account",
                confidence=0.95
            )
        ]
    )
    
    return [mock_interaction]

@router.post("/{interaction_id}/transcript")
async def add_transcript_segment(interaction_id: str, segment: TranscriptSegment):
    """Add new transcript segment to interaction"""
    # Get current interaction
    interaction_data = await json_storage.load_json("interactions", interaction_id)
    if not interaction_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interaction not found"
        )
    
    interaction = Interaction(**interaction_data)
    interaction.transcript.append(segment)
    
    # Update interaction
    success = await json_storage.save_json("interactions", interaction_id, interaction.dict())
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update transcript"
        )
    
    # Update cache and real-time tracking
    memory_cache.set(f"active_interaction_{interaction_id}", interaction.dict())
    realtime_interactions.add_transcript_segment(interaction_id, segment.dict())
    
    # Broadcast transcript update to topic subscribers
    await websocket_manager.broadcast_to_topic(f"interaction_{interaction_id}", {
        "type": MessageType.TRANSCRIPT_UPDATED,
        "interaction_id": interaction_id,
        "segment": segment.dict()
    })
    
    # Send to assigned agent if available
    if interaction.agent_id:
        await websocket_manager.send_to_client(interaction.agent_id, {
            "type": MessageType.TRANSCRIPT_UPDATED,
            "interaction_id": interaction_id,
            "segment": segment.dict()
        })
    
    return {"message": "Transcript segment added successfully"}

@router.websocket("/ws/{client_id}")
async def websocket_endpoint(
    websocket: WebSocket, 
    client_id: str,
    client_type: ClientType = Query(ClientType.AGENT),
    agent_id: str = Query(None),
    interaction_id: str = Query(None)
):
    """Enhanced WebSocket endpoint for real-time interaction management"""
    metadata = {
        "agent_id": agent_id,
        "interaction_id": interaction_id,
        "connected_from": "interactions_router"
    }
    
    connection = None
    try:
        # Establish connection using the enhanced manager
        connection = await websocket_manager.connect(websocket, client_id, client_type, metadata)
        
        # Subscribe to relevant topics based on client type and context
        if client_type == ClientType.AGENT and agent_id:
            await websocket_manager.subscribe_client_to_topic(client_id, f"agent_{agent_id}")
        
        if client_type == ClientType.SUPERVISOR:
            await websocket_manager.subscribe_client_to_topic(client_id, "supervisor_alerts")
            await websocket_manager.subscribe_client_to_topic(client_id, "system_events")
        
        if interaction_id:
            await websocket_manager.subscribe_client_to_topic(client_id, f"interaction_{interaction_id}")
        
        # Handle incoming messages
        while True:
            try:
                data = await websocket.receive_text()
                message = json.loads(data)
                
                await handle_websocket_message(client_id, client_type, message, connection)
                
            except json.JSONDecodeError:
                await websocket_manager.send_to_connection(connection.connection_id, {
                    "type": MessageType.ERROR,
                    "message": "Invalid JSON format"
                })
            except Exception as e:
                logger.error(f"Error handling WebSocket message from {client_id}: {e}")
                await websocket_manager.send_to_connection(connection.connection_id, {
                    "type": MessageType.ERROR,
                    "message": f"Error processing message: {str(e)}"
                })
                
    except WebSocketDisconnect:
        logger.info(f"WebSocket client {client_id} disconnected")
    except Exception as e:
        logger.error(f"WebSocket error for client {client_id}: {e}")
    finally:
        if connection:
            await websocket_manager.disconnect(connection.connection_id)

async def handle_websocket_message(client_id: str, client_type: ClientType, message: dict, connection) -> None:
    """Handle incoming WebSocket messages based on message type and client context"""
    message_type = message.get("type")
    
    try:
        if message_type == "subscribe_to_interaction":
            interaction_id = message.get("interaction_id")
            if interaction_id:
                await websocket_manager.subscribe_client_to_topic(client_id, f"interaction_{interaction_id}")
                await websocket_manager.send_to_connection(connection.connection_id, {
                    "type": MessageType.CONNECTION_ACK,
                    "message": f"Subscribed to interaction {interaction_id}"
                })
        
        elif message_type == "unsubscribe_from_interaction":
            interaction_id = message.get("interaction_id")
            if interaction_id:
                await websocket_manager.unsubscribe_client_from_topic(client_id, f"interaction_{interaction_id}")
                await websocket_manager.send_to_connection(connection.connection_id, {
                    "type": MessageType.CONNECTION_ACK,
                    "message": f"Unsubscribed from interaction {interaction_id}"
                })
        
        elif message_type == "heartbeat_response":
            # Update last heartbeat time
            connection.last_heartbeat = datetime.utcnow()
        
        elif message_type == "request_interaction_status":
            interaction_id = message.get("interaction_id")
            if interaction_id:
                # Get current interaction status
                interaction_data = realtime_interactions.get_active_interaction(interaction_id)
                if interaction_data:
                    await websocket_manager.send_to_connection(connection.connection_id, {
                        "type": MessageType.INTERACTION_UPDATED,
                        "interaction_id": interaction_id,
                        "data": interaction_data
                    })
                else:
                    await websocket_manager.send_to_connection(connection.connection_id, {
                        "type": MessageType.ERROR,
                        "message": f"Interaction {interaction_id} not found or not active"
                    })
        
        elif message_type == "agent_status_update" and client_type == ClientType.AGENT:
            # Handle agent status updates
            status = message.get("status")
            if status:
                # Update agent status in cache (this would integrate with agent management)
                await websocket_manager.broadcast_to_type(ClientType.SUPERVISOR, {
                    "type": MessageType.AGENT_STATUS_CHANGED,
                    "agent_id": client_id,
                    "status": status,
                    "timestamp": datetime.utcnow().isoformat()
                })
        
        else:
            await websocket_manager.send_to_connection(connection.connection_id, {
                "type": MessageType.ERROR,
                "message": f"Unknown message type: {message_type}"
            })
    
    except Exception as e:
        logger.error(f"Error handling message type {message_type} from {client_id}: {e}")
        await websocket_manager.send_to_connection(connection.connection_id, {
            "type": MessageType.ERROR,
            "message": f"Error processing {message_type}: {str(e)}"
        })

@router.get("/ws/stats")
async def get_websocket_stats():
    """Get WebSocket connection statistics"""
    return await websocket_manager.get_connection_stats()

@router.post("/broadcast/{topic}")
async def broadcast_to_topic(topic: str, message: dict):
    """Broadcast a message to all subscribers of a topic"""
    count = await websocket_manager.broadcast_to_topic(topic, message)
    return {"message": f"Broadcasted to {count} subscribers", "topic": topic}