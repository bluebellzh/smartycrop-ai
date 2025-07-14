"""
WebSocket endpoints for real-time updates
"""
import json
import asyncio
from typing import Dict, Set
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, HTTPException
from fastapi.websockets import WebSocketState
import structlog
from uuid import UUID

from app.core.auth import validate_api_key
from app.core.dependencies import get_db
from app.core.redis import get_redis
from app.models.database import ApiKey

logger = structlog.get_logger()
router = APIRouter()


class ConnectionManager:
    """Manage WebSocket connections"""
    
    def __init__(self):
        # Map of job_id -> set of websockets
        self.job_connections: Dict[str, Set[WebSocket]] = {}
        # Map of api_key_id -> set of websockets
        self.api_key_connections: Dict[str, Set[WebSocket]] = {}
        # Map of websocket -> metadata
        self.connection_metadata: Dict[WebSocket, Dict] = {}
    
    async def connect(self, websocket: WebSocket, api_key: ApiKey, job_id: str = None):
        """Connect a WebSocket"""
        await websocket.accept()
        
        api_key_id = str(api_key.id)
        
        # Store connection metadata
        self.connection_metadata[websocket] = {
            "api_key_id": api_key_id,
            "job_id": job_id,
            "connected_at": asyncio.get_event_loop().time()
        }
        
        # Track by API key
        if api_key_id not in self.api_key_connections:
            self.api_key_connections[api_key_id] = set()
        self.api_key_connections[api_key_id].add(websocket)
        
        # Track by job if specified
        if job_id:
            if job_id not in self.job_connections:
                self.job_connections[job_id] = set()
            self.job_connections[job_id].add(websocket)
        
        logger.info(
            "WebSocket connected",
            api_key_id=api_key_id,
            job_id=job_id,
            total_connections=len(self.connection_metadata)
        )
    
    def disconnect(self, websocket: WebSocket):
        """Disconnect a WebSocket"""
        if websocket not in self.connection_metadata:
            return
        
        metadata = self.connection_metadata[websocket]
        api_key_id = metadata["api_key_id"]
        job_id = metadata.get("job_id")
        
        # Remove from API key connections
        if api_key_id in self.api_key_connections:
            self.api_key_connections[api_key_id].discard(websocket)
            if not self.api_key_connections[api_key_id]:
                del self.api_key_connections[api_key_id]
        
        # Remove from job connections
        if job_id and job_id in self.job_connections:
            self.job_connections[job_id].discard(websocket)
            if not self.job_connections[job_id]:
                del self.job_connections[job_id]
        
        # Remove metadata
        del self.connection_metadata[websocket]
        
        logger.info(
            "WebSocket disconnected",
            api_key_id=api_key_id,
            job_id=job_id,
            total_connections=len(self.connection_metadata)
        )
    
    async def send_to_job(self, job_id: str, message: Dict):
        """Send message to all connections watching a specific job"""
        if job_id not in self.job_connections:
            return
        
        connections = self.job_connections[job_id].copy()
        for websocket in connections:
            try:
                if websocket.client_state == WebSocketState.CONNECTED:
                    await websocket.send_json(message)
                else:
                    # Remove disconnected websocket
                    self.disconnect(websocket)
            except Exception as e:
                logger.warning(
                    "Failed to send message to WebSocket",
                    job_id=job_id,
                    error=str(e)
                )
                self.disconnect(websocket)
    
    async def send_to_api_key(self, api_key_id: str, message: Dict):
        """Send message to all connections for an API key"""
        if api_key_id not in self.api_key_connections:
            return
        
        connections = self.api_key_connections[api_key_id].copy()
        for websocket in connections:
            try:
                if websocket.client_state == WebSocketState.CONNECTED:
                    await websocket.send_json(message)
                else:
                    # Remove disconnected websocket
                    self.disconnect(websocket)
            except Exception as e:
                logger.warning(
                    "Failed to send message to WebSocket",
                    api_key_id=api_key_id,
                    error=str(e)
                )
                self.disconnect(websocket)
    
    async def broadcast(self, message: Dict):
        """Broadcast message to all connected clients"""
        disconnected = []
        
        for websocket in self.connection_metadata:
            try:
                if websocket.client_state == WebSocketState.CONNECTED:
                    await websocket.send_json(message)
                else:
                    disconnected.append(websocket)
            except Exception as e:
                logger.warning("Failed to broadcast message", error=str(e))
                disconnected.append(websocket)
        
        # Clean up disconnected websockets
        for websocket in disconnected:
            self.disconnect(websocket)
    
    def get_stats(self) -> Dict:
        """Get connection statistics"""
        return {
            "total_connections": len(self.connection_metadata),
            "job_connections": len(self.job_connections),
            "api_key_connections": len(self.api_key_connections),
            "connections_by_job": {
                job_id: len(connections) 
                for job_id, connections in self.job_connections.items()
            }
        }


# Global connection manager
manager = ConnectionManager()


async def authenticate_websocket(websocket: WebSocket, token: str, db) -> ApiKey:
    """Authenticate WebSocket connection"""
    try:
        if not token.startswith("ik_"):
            raise HTTPException(status_code=401, detail="Invalid API key format")
        
        api_key = await validate_api_key(token, db)
        if not api_key:
            raise HTTPException(status_code=401, detail="Invalid API key")
        
        return api_key
        
    except Exception:
        await websocket.close(code=1008, reason="Authentication failed")
        raise


@router.websocket("/extractions/{job_id}/status")
async def websocket_job_status(
    websocket: WebSocket,
    job_id: str,
    token: str,
    db = Depends(get_db)
):
    """
    WebSocket endpoint for real-time job status updates
    
    Connect to this endpoint to receive real-time updates about a specific job.
    Authentication is done via the 'token' query parameter.
    """
    async for db_session in db:
        # Authenticate
        api_key = await authenticate_websocket(websocket, token, db_session)
        
        # Verify job belongs to API key
        from app.services.extraction import ExtractionService
        extraction_service = ExtractionService()
        
        try:
            job = await extraction_service.get_job(db_session, job_id, api_key.id)
        except Exception:
            await websocket.close(code=1008, reason="Job not found")
            return
        
        # Connect WebSocket
        await manager.connect(websocket, api_key, job_id)
        
        # Send initial job status
        initial_message = {
            "type": "job_status",
            "job_id": job_id,
            "status": job.status.value,
            "progress": job.progress,
            "created_at": job.created_at.isoformat(),
            "updated_at": job.updated_at.isoformat(),
        }
        
        try:
            await websocket.send_json(initial_message)
            
            # Keep connection alive and handle messages
            while True:
                try:
                    # Wait for client messages (ping/pong, etc.)
                    data = await asyncio.wait_for(websocket.receive_json(), timeout=30.0)
                    
                    # Handle client messages
                    if data.get("type") == "ping":
                        await websocket.send_json({"type": "pong"})
                    
                except asyncio.TimeoutError:
                    # Send periodic ping to keep connection alive
                    await websocket.send_json({"type": "ping"})
                except WebSocketDisconnect:
                    break
                
        except WebSocketDisconnect:
            pass
        except Exception as e:
            logger.error(
                "WebSocket error",
                job_id=job_id,
                api_key_id=str(api_key.id),
                error=str(e)
            )
        finally:
            manager.disconnect(websocket)


@router.websocket("/notifications")
async def websocket_notifications(
    websocket: WebSocket,
    token: str,
    db = Depends(get_db)
):
    """
    WebSocket endpoint for general notifications
    
    Connect to this endpoint to receive notifications about all jobs
    associated with your API key.
    """
    async for db_session in db:
        # Authenticate
        api_key = await authenticate_websocket(websocket, token, db_session)
        
        # Connect WebSocket
        await manager.connect(websocket, api_key)
        
        # Send welcome message
        welcome_message = {
            "type": "connected",
            "api_key_id": str(api_key.id),
            "connected_at": asyncio.get_event_loop().time()
        }
        
        try:
            await websocket.send_json(welcome_message)
            
            # Keep connection alive
            while True:
                try:
                    data = await asyncio.wait_for(websocket.receive_json(), timeout=30.0)
                    
                    if data.get("type") == "ping":
                        await websocket.send_json({"type": "pong"})
                    elif data.get("type") == "subscribe" and data.get("job_id"):
                        # Subscribe to specific job updates
                        job_id = data["job_id"]
                        if job_id not in manager.job_connections:
                            manager.job_connections[job_id] = set()
                        manager.job_connections[job_id].add(websocket)
                        
                        await websocket.send_json({
                            "type": "subscribed",
                            "job_id": job_id
                        })
                    
                except asyncio.TimeoutError:
                    await websocket.send_json({"type": "ping"})
                except WebSocketDisconnect:
                    break
                    
        except WebSocketDisconnect:
            pass
        except Exception as e:
            logger.error(
                "WebSocket error",
                api_key_id=str(api_key.id),
                error=str(e)
            )
        finally:
            manager.disconnect(websocket)


# Functions to be called from other parts of the application
async def notify_job_status_change(job_id: str, status: str, progress: float = None, message: str = None):
    """Notify WebSocket clients about job status change"""
    notification = {
        "type": "job_status_update",
        "job_id": job_id,
        "status": status,
        "timestamp": asyncio.get_event_loop().time()
    }
    
    if progress is not None:
        notification["progress"] = progress
    if message:
        notification["message"] = message
    
    await manager.send_to_job(job_id, notification)


async def notify_job_completed(job_id: str, result_data: Dict):
    """Notify WebSocket clients about job completion"""
    notification = {
        "type": "job_completed",
        "job_id": job_id,
        "result_data": result_data,
        "timestamp": asyncio.get_event_loop().time()
    }
    
    await manager.send_to_job(job_id, notification)


async def notify_job_failed(job_id: str, error_message: str):
    """Notify WebSocket clients about job failure"""
    notification = {
        "type": "job_failed",
        "job_id": job_id,
        "error_message": error_message,
        "timestamp": asyncio.get_event_loop().time()
    }
    
    await manager.send_to_job(job_id, notification)


@router.get("/connections/stats")
async def get_connection_stats():
    """Get WebSocket connection statistics (for monitoring)"""
    return manager.get_stats()