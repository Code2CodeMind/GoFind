"""
Async Worker Pool for managing concurrent website scans.
Handles task queue, cancellation, and SSE event streaming.
"""
import asyncio
from typing import Dict, Any, Optional, Callable, Set
from datetime import datetime
from dataclasses import dataclass, field


@dataclass
class WorkerTask:
    """Represents a task in the worker queue."""
    url: str
    run_id: int
    business_name: Optional[str] = None
    industry: Optional[str] = None
    location: Optional[str] = None
    status: str = "pending"  # pending, running, completed, failed, cancelled
    error_message: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None


class ScanWorkerPool:
    """Manages async workers for concurrent website scanning."""
    
    def __init__(self, max_workers: int = 5):
        self.max_workers = max_workers
        self.active_runs: Dict[int, bool] = {}  # run_id -> is_active
        self.tasks: Dict[int, WorkerTask] = {}  # task_id -> task
        self.task_queues: Dict[int, asyncio.Queue] = {}  # run_id -> queue
        self.workers: Dict[int, asyncio.Task] = {}  # worker_id -> task
        self.sse_callbacks: Dict[int, Callable] = {}  # run_id -> callback
        self._task_counter = 0
    
    async def start_run(self, run_id: int, urls: list, process_callback: Callable, sse_callback: Callable = None):
        """Start processing a batch of URLs for a run."""
        
        self.active_runs[run_id] = True
        self.task_queues[run_id] = asyncio.Queue()
        
        if sse_callback:
            self.sse_callbacks[run_id] = sse_callback
        
        # Add all URLs to the queue
        for url_info in urls:
            self._task_counter += 1
            task = WorkerTask(
                url=url_info.get("url"),
                run_id=run_id,
                business_name=url_info.get("title"),
            )
            self.tasks[self._task_counter] = task
            await self.task_queues[run_id].put((self._task_counter, task))
        
        # Start workers
        for i in range(min(self.max_workers, len(urls))):
            worker_task = asyncio.create_task(
                self._worker(i, run_id, process_callback)
            )
            self.workers[f"{run_id}_worker_{i}"] = worker_task
        
        # Wait for all tasks to complete
        await self.task_queues[run_id].join()
        
        # Cancel workers
        for i in range(min(self.max_workers, len(urls))):
            worker_key = f"{run_id}_worker_{i}"
            if worker_key in self.workers:
                self.workers[worker_key].cancel()
                try:
                    await self.workers[worker_key]
                except asyncio.CancelledError:
                    pass
        
        self.active_runs[run_id] = False
    
    async def _worker(self, worker_id: int, run_id: int, process_callback: Callable):
        """Worker coroutine that processes tasks from the queue."""
        
        while self.active_runs.get(run_id, False):
            try:
                # Get task from queue
                task_id, task = await asyncio.wait_for(
                    self.task_queues[run_id].get(),
                    timeout=1.0
                )
                
                if not self.active_runs.get(run_id, False):
                    self.task_queues[run_id].task_done()
                    break
                
                # Mark as running
                task.status = "running"
                task.started_at = datetime.utcnow()
                
                # Emit SSE event
                await self._emit_sse(run_id, "progress", {
                    "task_id": task_id,
                    "url": task.url,
                    "status": "started",
                    "worker_id": worker_id
                })
                
                try:
                    # Process the URL
                    result = await process_callback(task)
                    
                    # Mark as completed
                    task.status = "completed"
                    task.completed_at = datetime.utcnow()
                    
                    # Emit lead found event
                    await self._emit_sse(run_id, "lead_found", {
                        "task_id": task_id,
                        "lead_id": result.get("id"),
                        "url": task.url,
                        "business_name": task.business_name,
                        "redesign_score": result.get("redesign_need_score"),
                        "commercial_score": result.get("commercial_viability_score"),
                    })
                    
                except Exception as e:
                    task.status = "failed"
                    task.error_message = str(e)
                    task.completed_at = datetime.utcnow()
                    
                    await self._emit_sse(run_id, "error", {
                        "task_id": task_id,
                        "url": task.url,
                        "error": str(e)
                    })
                
                finally:
                    self.task_queues[run_id].task_done()
                    
            except asyncio.TimeoutError:
                continue
            except asyncio.CancelledError:
                break
            except Exception as e:
                print(f"Worker {worker_id} error: {e}")
    
    async def _emit_sse(self, run_id: int, event_type: str, data: Dict[str, Any]):
        """Emit Server-Sent Event to connected clients."""
        if run_id in self.sse_callbacks:
            try:
                await self.sse_callbacks[run_id](event_type, data)
            except Exception as e:
                print(f"SSE emit error: {e}")
    
    async def stop_run(self, run_id: int):
        """Stop a running scan."""
        self.active_runs[run_id] = False
        
        # Clear the queue
        if run_id in self.task_queues:
            while not self.task_queues[run_id].empty():
                try:
                    self.task_queues[run_id].get_nowait()
                    self.task_queues[run_id].task_done()
                except asyncio.QueueEmpty:
                    break
        
        # Cancel workers
        for worker_key in list(self.workers.keys()):
            if worker_key.startswith(f"{run_id}_"):
                self.workers[worker_key].cancel()
                try:
                    await self.workers[worker_key]
                except asyncio.CancelledError:
                    pass
        
        await self._emit_sse(run_id, "complete", {"status": "stopped"})
    
    def get_run_status(self, run_id: int) -> Dict[str, Any]:
        """Get current status of a run."""
        run_tasks = [t for t in self.tasks.values() if t.run_id == run_id]
        
        return {
            "run_id": run_id,
            "is_active": self.active_runs.get(run_id, False),
            "total_tasks": len(run_tasks),
            "pending": sum(1 for t in run_tasks if t.status == "pending"),
            "running": sum(1 for t in run_tasks if t.status == "running"),
            "completed": sum(1 for t in run_tasks if t.status == "completed"),
            "failed": sum(1 for t in run_tasks if t.status == "failed"),
            "cancelled": sum(1 for t in run_tasks if t.status == "cancelled"),
        }


# Global worker pool instance
worker_pool = ScanWorkerPool(max_workers=5)
