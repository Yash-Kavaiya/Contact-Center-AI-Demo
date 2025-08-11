"""
WebSocket Connection Manager for Real-time Communication
Implements comprehensive WebSocket management with connection handling,
message broadcasting, and in-memory message queue distribution.
"""

import json
import asyncio
from typing import Dict, List, Optional, Any
from datetime import datetime
from fastapi import WebSocket, WebSocketDisconnect
from enum import Enum
import uuid
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MessageType(str, Enum):
    """WebSocket message types for different communication purposes"""
    INTERACTION_CREATED = "interaction_created"
    INTERACTION_UPDATED = "interaction_updated"
    TRANSCRIPT_UPDATED = "transcript_updated"
    SENTIMENT_UPDATED = "sentiment_updated"
    AGENT_STATUS_CHANGED = "agent_status_changed"
    AI_SUGGESTION = "ai_suggestion"
    NEXT_BEST_ACTION = "next_best_action"
    SYSTEM_ALERT = "system_alert"
    HEARTBEAT = "heartbeat"
    CONNECTION_ACK = "connection_ack"
    ERROR = "error"

class ClientType(str, Enum):
    """Types of WebSocket clients"""
    AGENT = "agent"
    SUPERVISOR = "supervisor"
    CUSTOMER = "customer"
    SYSTEM = "system"

class WebSocketConnection:
    """Represents a WebSocket connection with metadata"""
    
    def __init__(self, websocket: WebSocket, client_id: str, client_type: ClientType, metadata: Dict[str, Any] = None):
        self.websocket = websocket
        self.client_id = client_id
        self.client_type = client_type
        self.connection_id = str(uuid.uuid4())
        self.connected_at = datetime.utcnow()
        self.last_heartbeat = datetime.utcnow()
        self.metadata = metadata or {}
        self.is_active = True
        self.message_queue: List[Dict[str, Any]] = []
        self.subscriptions: List[str] = []  # Topics this client is subscribed to

class MessageQueue:
    """In-memory message queue for WebSocket message distribution"""
    
    def __init__(self, max_size: int = 1000):
        self.max_size = max_size
        self.messages: List[Dict[str, Any]] = []
        self.topic_subscribers: Dict[str, List[str]] = {}  # topic -> list of connection_ids
        self._lock = asyncio.Lock()
    
    async def add_message(self, message: Dict[str, Any]) -> None:
        """Add message to queue"""
        async with self._lock:
            message["queued_at"] = datetime.utcnow().isoformat()
            message["message_id"] = str(uuid.uuid4())
            
            self.messages.append(message)
            
            # Keep queue size under limit
            if len(self.messages) > self.max_size:
                self.messages = self.messages[-self.max_size:]
    
    async def get_messages_for_topic(self, topic: str, since: datetime = None) -> List[Dict[str, Any]]:
        """Get messages for a specific topic"""
        async with self._lock:
            filtered_messages = []
            for message in self.messages:
                if message.get("topic") == topic:
                    if since is None or datetime.fromisoformat(message["queued_at"]) > since:
                        filtered_messages.append(message)
            return filtered_messages
    
    async def subscribe_to_topic(self, connection_id: str, topic: str) -> None:
        """Subscribe connection to a topic"""
        async with self._lock:
            if topic not in self.topic_subscribers:
                self.topic_subscribers[topic] = []
            
            if connection_id not in self.topic_subscribers[topic]:
                self.topic_subscribers[topic].append(connection_id)
    
    async def unsubscribe_from_topic(self, connection_id: str, topic: str) -> None:
        """Unsubscribe connection from a topic"""
        async with self._lock:
            if topic in self.topic_subscribers:
                if connection_id in self.topic_subscribers[topic]:
                    self.topic_subscribers[topic].remove(connection_id)
    
    async def get_subscribers(self, topic: str) -> List[str]:
        """Get all subscribers for a topic"""
        async with self._lock:
            return self.topic_subscribers.get(topic, []).copy()

class WebSocketConnectionManager:
    """
    Comprehensive WebSocket connection manager with broadcasting,
    message queuing, and connection lifecycle management
    """
    
    def __init__(self):
        self.connections: Dict[str, WebSocketConnection] = {}  # connection_id -> connection
        self.client_connections: Dict[str, List[str]] = {}  # client_id -> list of connection_ids
        self.message_queue = MessageQueue()
        self.heartbeat_interval = 30  # seconds
        self.heartbeat_task: Optional[asyncio.Task] = None
        self._lock = asyncio.Lock()
    
    async def connect(self, websocket: WebSocket, client_id: str, client_type: ClientType, metadata: Dict[str, Any] = None) -> WebSocketConnection:
        """Accept and register a new WebSocket connection"""
        try:
            await websocket.accept()
            
            connection = WebSocketConnection(websocket, client_id, client_type, metadata)
            
            async with self._lock:
                self.connections[connection.connection_id] = connection
                
                if client_id not in self.client_connections:
                    self.client_connections[client_id] = []
                self.client_connections[client_id].append(connection.connection_id)
            
            # Send connection acknowledgment
            await self._send_to_connection(connection, {
                "type": MessageType.CONNECTION_ACK,
                "connection_id": connection.connection_id,
                "client_id": client_id,
                "connected_at": connection.connected_at.isoformat(),
                "message": "Connection established successfully"
            })
            
            # Start heartbeat if this is the first connection
            if len(self.connections) == 1 and self.heartbeat_task is None:
                self.heartbeat_task = asyncio.create_task(self._heartbeat_loop())
            
            logger.info(f"WebSocket connection established: {connection.connection_id} for client {client_id}")
            return connection
            
        except Exception as e:
            logger.error(f"Error establishing WebSocket connection for client {client_id}: {e}")
            raise
    
    async def disconnect(self, connection_id: str) -> None:
        """Disconnect and cleanup a WebSocket connection"""
        async with self._lock:
            if connection_id in self.connections:
                connection = self.connections[connection_id]
                connection.is_active = False
                
                # Remove from client connections
                client_id = connection.client_id
                if client_id in self.client_connections:
                    if connection_id in self.client_connections[client_id]:
                        self.client_connections[client_id].remove(connection_id)
                    
                    # Clean up empty client entries
                    if not self.client_connections[client_id]:
                        del self.client_connections[client_id]
                
                # Unsubscribe from all topics
                for topic in connection.subscriptions:
                    await self.message_queue.unsubscribe_from_topic(connection_id, topic)
                
                # Remove connection
                del self.connections[connection_id]
                
                logger.info(f"WebSocket connection disconnected: {connection_id}")
                
                # Stop heartbeat if no connections remain
                if len(self.connections) == 0 and self.heartbeat_task:
                    self.heartbeat_task.cancel()
                    self.heartbeat_task = None
    
    async def send_to_client(self, client_id: str, message: Dict[str, Any]) -> bool:
        """Send message to all connections of a specific client"""
        success_count = 0
        total_connections = 0
        
        if client_id in self.client_connections:
            connection_ids = self.client_connections[client_id].copy()
            total_connections = len(connection_ids)
            
            for connection_id in connection_ids:
                if connection_id in self.connections:
                    connection = self.connections[connection_id]
                    if await self._send_to_connection(connection, message):
                        success_count += 1
        
        return success_count == total_connections and total_connections > 0
    
    async def send_to_connection(self, connection_id: str, message: Dict[str, Any]) -> bool:
        """Send message to a specific connection"""
        if connection_id in self.connections:
            connection = self.connections[connection_id]
            return await self._send_to_connection(connection, message)
        return False
    
    async def broadcast_to_type(self, client_type: ClientType, message: Dict[str, Any], exclude_client: str = None) -> int:
        """Broadcast message to all connections of a specific client type"""
        success_count = 0
        
        for connection in self.connections.values():
            if connection.client_type == client_type and connection.client_id != exclude_client:
                if await self._send_to_connection(connection, message):
                    success_count += 1
        
        return success_count
    
    async def broadcast_to_all(self, message: Dict[str, Any], exclude_client: str = None) -> int:
        """Broadcast message to all active connections"""
        success_count = 0
        
        for connection in self.connections.values():
            if connection.client_id != exclude_client:
                if await self._send_to_connection(connection, message):
                    success_count += 1
        
        return success_count
    
    async def broadcast_to_topic(self, topic: str, message: Dict[str, Any]) -> int:
        """Broadcast message to all subscribers of a topic"""
        message["topic"] = topic
        await self.message_queue.add_message(message)
        
        subscribers = await self.message_queue.get_subscribers(topic)
        success_count = 0
        
        for connection_id in subscribers:
            if connection_id in self.connections:
                connection = self.connections[connection_id]
                if await self._send_to_connection(connection, message):
                    success_count += 1
        
        return success_count
    
    async def subscribe_client_to_topic(self, client_id: str, topic: str) -> bool:
        """Subscribe all connections of a client to a topic"""
        if client_id not in self.client_connections:
            return False
        
        success = True
        for connection_id in self.client_connections[client_id]:
            if connection_id in self.connections:
                connection = self.connections[connection_id]
                if topic not in connection.subscriptions:
                    connection.subscriptions.append(topic)
                await self.message_queue.subscribe_to_topic(connection_id, topic)
            else:
                success = False
        
        return success
    
    async def unsubscribe_client_from_topic(self, client_id: str, topic: str) -> bool:
        """Unsubscribe all connections of a client from a topic"""
        if client_id not in self.client_connections:
            return False
        
        success = True
        for connection_id in self.client_connections[client_id]:
            if connection_id in self.connections:
                connection = self.connections[connection_id]
                if topic in connection.subscriptions:
                    connection.subscriptions.remove(topic)
                await self.message_queue.unsubscribe_from_topic(connection_id, topic)
            else:
                success = False
        
        return success
    
    async def get_connection_stats(self) -> Dict[str, Any]:
        """Get statistics about current connections"""
        stats = {
            "total_connections": len(self.connections),
            "total_clients": len(self.client_connections),
            "connections_by_type": {},
            "active_topics": len(self.message_queue.topic_subscribers),
            "queued_messages": len(self.message_queue.messages)
        }
        
        for connection in self.connections.values():
            client_type = connection.client_type.value
            if client_type not in stats["connections_by_type"]:
                stats["connections_by_type"][client_type] = 0
            stats["connections_by_type"][client_type] += 1
        
        return stats
    
    async def _send_to_connection(self, connection: WebSocketConnection, message: Dict[str, Any]) -> bool:
        """Send message to a specific connection with error handling"""
        if not connection.is_active:
            return False
        
        try:
            # Add timestamp and connection info to message
            enhanced_message = {
                **message,
                "timestamp": datetime.utcnow().isoformat(),
                "connection_id": connection.connection_id
            }
            
            await connection.websocket.send_text(json.dumps(enhanced_message, default=str))
            return True
            
        except WebSocketDisconnect:
            logger.info(f"WebSocket disconnected during send: {connection.connection_id}")
            await self.disconnect(connection.connection_id)
            return False
        except Exception as e:
            logger.error(f"Error sending message to connection {connection.connection_id}: {e}")
            await self.disconnect(connection.connection_id)
            return False
    
    async def _heartbeat_loop(self) -> None:
        """Background task to send heartbeat messages and detect disconnected clients"""
        while len(self.connections) > 0:
            try:
                await asyncio.sleep(self.heartbeat_interval)
                
                current_time = datetime.utcnow()
                disconnected_connections = []
                
                for connection_id, connection in self.connections.items():
                    if connection.is_active:
                        # Send heartbeat
                        heartbeat_message = {
                            "type": MessageType.HEARTBEAT,
                            "server_time": current_time.isoformat()
                        }
                        
                        if not await self._send_to_connection(connection, heartbeat_message):
                            disconnected_connections.append(connection_id)
                        else:
                            connection.last_heartbeat = current_time
                
                # Clean up disconnected connections
                for connection_id in disconnected_connections:
                    await self.disconnect(connection_id)
                
            except asyncio.CancelledError:
                logger.info("Heartbeat loop cancelled")
                break
            except Exception as e:
                logger.error(f"Error in heartbeat loop: {e}")

# Global WebSocket connection manager instance
websocket_manager = WebSocketConnectionManager()