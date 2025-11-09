# Sub-Sprint 8.3: Progress Tracking

## Sprint Overview
**Duration**: Week 3
**Objective**: Implement real-time progress monitoring, progress notifications, and progress dashboard for video processing jobs

## Key Tasks

### Task 8.3.1: Real-Time Progress Monitoring
- Implement stage-based progress tracking
- Create progress calculation algorithms
- Build progress state persistence and querying
- Develop progress accuracy validation

**Acceptance Criteria**:
- [ ] Progress is tracked for each processing stage (0-100%)
- [ ] Overall progress is calculated from stage progress
- [ ] Progress updates are persisted and queryable
- [ ] Progress calculation accuracy > 95%

### Task 8.3.2: Progress Notification System
- Create WebSocket-based real-time notifications
- Implement progress change event broadcasting
- Build client-side progress subscription management
- Develop notification filtering and prioritization

**Acceptance Criteria**:
- [ ] Clients receive real-time progress updates via WebSocket
- [ ] Progress changes trigger immediate notifications
- [ ] Multiple clients can subscribe to the same job
- [ ] Notification latency < 100ms

### Task 8.3.3: Processing Stage Tracking
- Implement detailed stage execution tracking
- Create stage transition logging
- Build stage duration estimation
- Develop stage failure detection and reporting

**Acceptance Criteria**:
- [ ] Each processing stage is tracked with start/end times
- [ ] Stage transitions are logged with timestamps
- [ ] Estimated completion times are accurate within 10%
- [ ] Stage failures are detected and reported immediately

### Task 8.3.4: Estimated Completion Algorithms
- Create ML-based completion time estimation
- Implement adaptive estimation based on historical data
- Build real-time estimation updates
- Develop confidence intervals for estimates

**Acceptance Criteria**:
- [ ] Completion time estimates are updated in real-time
- [ ] Estimation accuracy improves with historical data
- [ ] Confidence intervals are provided for estimates
- [ ] Estimation error < 20% for most jobs

### Task 8.3.5: Progress Dashboard and APIs
- Create real-time progress dashboard
- Implement REST APIs for progress data
- Build progress analytics and reporting
- Develop mobile-friendly progress views

**Acceptance Criteria**:
- [ ] Dashboard shows real-time progress for all active jobs
- [ ] REST APIs provide comprehensive progress data
- [ ] Analytics show processing trends and performance
- [ ] Mobile interface is responsive and functional

## Technical Implementation Details

### Progress Tracking System

```python
# Progress Tracking Core
class ProgressTracker:
    def __init__(self):
        self.progress_store = ProgressStore()
        self.notification_manager = NotificationManager()
        self.estimation_engine = EstimationEngine()

    async def update_stage_progress(self, job_id: str, stage_name: str,
                                progress: float, message: str = None):
        """Update progress for a specific processing stage"""

        # Create progress update
        progress_update = StageProgress(
            job_id=job_id,
            stage_name=stage_name,
            progress=progress,
            message=message,
            timestamp=datetime.utcnow()
        )

        # Store progress update
        await self.progress_store.store_stage_progress(progress_update)

        # Calculate overall job progress
        overall_progress = await self.calculate_overall_progress(job_id)

        # Update overall progress
        await self.progress_store.update_overall_progress(
            job_id, overall_progress
        )

        # Send real-time notifications
        await self.notification_manager.broadcast_progress_update(
            job_id, overall_progress, stage_name, message
        )

        # Update completion estimate
        await self.estimation_engine.update_estimate(job_id, progress_update)

    async def calculate_overall_progress(self, job_id: str) -> float:
        """Calculate overall job progress from stage progress"""

        stages = await self.progress_store.get_job_stages(job_id)

        if not stages:
            return 0.0

        # Weight stages based on typical processing time
        stage_weights = {
            'transcript_analysis': 0.2,
            'highlight_detection': 0.15,
            'b_roll_integration': 0.25,
            'metadata_generation': 0.1,
            'final_export': 0.3
        }

        total_weighted_progress = 0.0
        total_weight = 0.0

        for stage in stages:
            stage_weight = stage_weights.get(stage.name, 0.1)
            total_weighted_progress += stage.progress * stage_weight
            total_weight += stage_weight

        return total_weighted_progress / total_weight if total_weight > 0 else 0.0

# Progress Data Models
from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List

@dataclass
class StageProgress:
    job_id: str
    stage_name: str
    progress: float  # 0.0 to 1.0
    message: Optional[str]
    timestamp: datetime
    estimated_duration: Optional[float] = None
    error_details: Optional[str] = None

@dataclass
class JobProgress:
    job_id: str
    overall_progress: float
    current_stage: str
    stages_completed: List[str]
    stages_remaining: List[str]
    estimated_completion: Optional[datetime]
    created_at: datetime
    started_at: datetime
    last_updated: datetime
```

### Real-Time Notification System

```python
# WebSocket Progress Notifications
class ProgressNotificationManager:
    def __init__(self):
        self.connections = {}  # job_id -> set of WebSocket connections
        self.websocket_manager = WebSocketManager()

    async def subscribe_to_progress(self, websocket: WebSocket, job_id: str):
        """Subscribe client to progress updates for specific job"""

        if job_id not in self.connections:
            self.connections[job_id] = set()

        self.connections[job_id].add(websocket)

        # Send current progress state immediately
        current_progress = await self.get_current_progress(job_id)
        await websocket.send_json({
            "type": "progress_update",
            "job_id": job_id,
            "progress": current_progress
        })

    async def unsubscribe_from_progress(self, websocket: WebSocket, job_id: str):
        """Unsubscribe client from progress updates"""
        if job_id in self.connections:
            self.connections[job_id].discard(websocket)

    async def broadcast_progress_update(self, job_id: str, overall_progress: float,
                                     stage_name: str, message: str = None):
        """Broadcast progress update to all subscribed clients"""

        if job_id not in self.connections:
            return

        notification = {
            "type": "progress_update",
            "job_id": job_id,
            "overall_progress": overall_progress,
            "current_stage": stage_name,
            "message": message,
            "timestamp": datetime.utcnow().isoformat()
        }

        # Send to all subscribed clients
        disconnected_clients = []
        for websocket in self.connections[job_id]:
            try:
                await websocket.send_json(notification)
            except Exception as e:
                disconnected_clients.append(websocket)

        # Remove disconnected clients
        for client in disconnected_clients:
            self.connections[job_id].discard(client)

# FastAPI WebSocket Integration
from fastapi import WebSocket, WebSocketDisconnect

@app.websocket("/ws/progress/{job_id}")
async def progress_websocket(websocket: WebSocket, job_id: str):
    await websocket.accept()

    try:
        await notification_manager.subscribe_to_progress(websocket, job_id)

        # Keep connection alive
        while True:
            await websocket.receive_text()  # Ping/Pong for connection health

    except WebSocketDisconnect:
        await notification_manager.unsubscribe_from_progress(websocket, job_id)
```

### Completion Time Estimation

```python
# ML-Based Estimation Engine
class CompletionEstimationEngine:
    def __init__(self):
        self.historical_data = HistoricalDataManager()
        self.model = self._load_estimation_model()

    async def update_estimate(self, job_id: str, stage_progress: StageProgress):
        """Update completion time estimate based on current progress"""

        # Get job details
        job_details = await self.get_job_details(job_id)

        # Calculate estimated remaining time
        remaining_time = await self.calculate_remaining_time(
            job_details, stage_progress
        )

        # Update estimated completion time
        estimated_completion = datetime.utcnow() + timedelta(seconds=remaining_time)

        await self.progress_store.update_estimated_completion(
            job_id, estimated_completion
        )

    async def calculate_remaining_time(self, job_details: dict,
                                     current_stage: StageProgress) -> float:
        """Calculate estimated remaining time in seconds"""

        # Get historical data for similar jobs
        similar_jobs = await self.historical_data.get_similar_jobs(job_details)

        if similar_jobs:
            # Use ML model trained on historical data
            features = self._extract_features(job_details, current_stage)
            predicted_time = self.model.predict([features])[0]
        else:
            # Use rule-based estimation for new job types
            predicted_time = self._rule_based_estimation(job_details, current_stage)

        return predicted_time

    def _extract_features(self, job_details: dict, stage_progress: StageProgress) -> list:
        """Extract features for ML estimation"""

        return [
            job_details.get('video_duration', 0),
            job_details.get('resolution_pixels', 0),
            job_details.get('file_size_mb', 0),
            stage_progress.stage_name_encoded(),
            stage_progress.progress,
            stage_progress.timestamp.timestamp(),
            len(job_details.get('processing_options', {})),
            job_details.get('quality_preset', 0)
        ]

    def _rule_based_estimation(self, job_details: dict,
                              stage_progress: StageProgress) -> float:
        """Rule-based estimation when no historical data available"""

        # Base processing times by stage (in seconds)
        stage_times = {
            'transcript_analysis': job_details.get('video_duration', 0) * 0.1,
            'highlight_detection': job_details.get('video_duration', 0) * 0.15,
            'b_roll_integration': job_details.get('video_duration', 0) * 0.3,
            'metadata_generation': 5.0,
            'final_export': job_details.get('video_duration', 0) * 0.2
        }

        # Calculate remaining time for current and future stages
        current_stage_time = stage_times.get(stage_progress.stage_name, 0)
        remaining_stage_time = current_stage_time * (1 - stage_progress.progress)

        # Add time for future stages
        future_stages = self._get_remaining_stages(stage_progress.stage_name)
        future_time = sum(stage_times.get(stage, 0) for stage in future_stages)

        return remaining_stage_time + future_time
```

### Progress Dashboard

```python
# Dashboard API Endpoints
@app.get("/api/progress/dashboard")
async def get_progress_dashboard():
    """Get progress data for dashboard display"""

    active_jobs = await progress_store.get_active_jobs()

    dashboard_data = []
    for job in active_jobs:
        job_data = {
            "job_id": job.id,
            "video_name": job.video_name,
            "overall_progress": job.overall_progress,
            "current_stage": job.current_stage,
            "estimated_completion": job.estimated_completion.isoformat() if job.estimated_completion else None,
            "processing_time": (datetime.utcnow() - job.started_at).total_seconds(),
            "status": job.status
        }
        dashboard_data.append(job_data)

    return {
        "active_jobs": dashboard_data,
        "total_processing": len(dashboard_data),
        "system_status": await get_system_status()
    }

@app.get("/api/progress/job/{job_id}")
async def get_job_progress(job_id: str):
    """Get detailed progress for specific job"""

    job_progress = await progress_store.get_job_progress(job_id)
    stage_progress = await progress_store.get_stage_progress(job_id)

    return {
        "job_id": job_id,
        "overall_progress": job_progress.overall_progress,
        "current_stage": job_progress.current_stage,
        "stages": stage_progress,
        "estimated_completion": job_progress.estimated_completion,
        "processing_metrics": job_progress.processing_metrics,
        "error_details": job_progress.error_details
    }

# Progress Analytics
@app.get("/api/progress/analytics")
async def get_progress_analytics(time_period: str = "7d"):
    """Get progress analytics and performance metrics"""

    analytics_data = await analytics_engine.generate_progress_report(time_period)

    return {
        "time_period": time_period,
        "average_processing_time": analytics_data["avg_processing_time"],
        "success_rate": analytics_data["success_rate"],
        "stage_performance": analytics_data["stage_performance"],
        "throughput_trends": analytics_data["throughput_trends"],
        "error_analysis": analytics_data["error_analysis"]
    }
```

## Performance Requirements

### Real-Time Updates
- WebSocket message delivery latency < 100ms
- Progress calculation time < 50ms
- Database update latency < 200ms
- Client notification time < 300ms

### Estimation Accuracy
- Completion time estimation error < 20%
- Estimation updates within 5 seconds of progress change
- Confidence interval accuracy > 80%
- Historical model accuracy > 85%

### Dashboard Performance
- Dashboard load time < 2 seconds
- Real-time update refresh < 1 second
- API response time < 500ms
- Concurrent users supported > 100

## Success Metrics
- Real-time progress tracking accuracy > 98%
- WebSocket connection success rate > 99%
- Completion time estimation accuracy > 80%
- Dashboard user engagement > 85%
- Progress notification delivery rate > 99%

## Deliverables
1. Real-time progress tracking system
2. WebSocket notification infrastructure
3. Progress estimation engine
4. Progress dashboard and APIs
5. Analytics and reporting tools
6. Mobile-responsive interface
7. Performance monitoring and optimization

## Dependencies
- WebSocket server (FastAPI/WebSocket)
- Real-time database (Redis)
- Time-series database (InfluxDB)
- Historical data storage
- ML model serving infrastructure

## Risk Mitigation
- WebSocket connection failures: Implement reconnection logic
- Estimation inaccuracy: Continuously train models with new data
- Performance bottlenecks: Implement caching and optimization
- Data loss: Implement persistent message queues