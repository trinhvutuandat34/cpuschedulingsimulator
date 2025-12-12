"""
Multi-Level Queue (MLQ) Scheduler Implementation
Three-level queue system with feedback mechanism.
"""

from typing import Optional, List
from process import Process, ProcessState
from .base_scheduler import SchedulerBase
from .round_robin import RoundRobinScheduler
from .fcfs import FCFSScheduler

class MLQScheduler(SchedulerBase):
    """
    Multi-Level Queue scheduler with feedback.
    
    Three queues with different scheduling policies:
    - Queue 0 (Highest): Round Robin with quantum = 8
    - Queue 1 (Medium): Round Robin with quantum = 16  
    - Queue 2 (Lowest): FCFS (no time slicing)
    
    New processes start at the highest queue.
    Processes are demoted if they use their full quantum.
    """
    
    def __init__(self):
        super().__init__("Multi-Level Queue")
        self.preemptive = True
        
        # Initialize the three queues
        self.queues = [
            RoundRobinScheduler(quantum=8),   # Queue 0: RR with Q=8
            RoundRobinScheduler(quantum=16),  # Queue 1: RR with Q=16
            FCFSScheduler()                   # Queue 2: FCFS
        ]
        
        # Track which queue each process is in
        self.process_queues = {}
        
        # Current running process and its queue level
        self.current_process = None
        self.current_queue_level = None
    
    def add_process(self, process: Process, current_time: int):
        """
        Add process to appropriate queue (new processes start at queue 0).
        
        Args:
            process: Process to add
            current_time: Current simulation time
        """
        # New processes start at highest priority queue (queue 0)
        if process.pid not in self.process_queues:
            process.current_queue_level = 0
        
        queue_level = process.current_queue_level
        self.queues[queue_level].add_process(process, current_time)
        self.process_queues[process.pid] = queue_level
        
        # Update our ready_queue for compatibility
        if process not in self.ready_queue:
            self.ready_queue.append(process)
    
    def select_next_process(self, current_time: int) -> Optional[Process]:
        """
        Select next process from highest non-empty queue.
        
        Args:
            current_time: Current simulation time
            
        Returns:
            Next process to run, or None if all queues are empty
        """
        # Check queues from highest to lowest priority
        for level, queue in enumerate(self.queues):
            if not queue.is_empty():
                process = queue.select_next_process(current_time)
                if process:
                    self.current_process = process
                    self.current_queue_level = level
                    
                    # Remove from our ready_queue
                    if process in self.ready_queue:
                        self.ready_queue.remove(process)
                    
                    return process
        
        self.current_process = None
        self.current_queue_level = None
        return None
    
    def should_preempt(self, current_process: Optional[Process], 
                      new_process: Process, current_time: int) -> bool:
        """
        Preempt if new process is in a higher priority queue.
        
        Args:
            current_process: Currently running process
            new_process: Newly arrived process
            current_time: Current simulation time
            
        Returns:
            True if new process should preempt current process
        """
        if current_process is None:
            return False
        
        # New processes start at queue 0 (highest priority)
        new_queue_level = 0
        current_queue_level = self.process_queues.get(current_process.pid, 0)
        
        # Preempt if new process is in higher priority queue
        return new_queue_level < current_queue_level
    
    def handle_quantum_expiry(self, process: Process, current_time: int):
        """
        Handle quantum expiry - demote process to lower queue if possible.
        
        Args:
            process: Process whose quantum expired
            current_time: Current simulation time
        """
        current_level = self.process_queues.get(process.pid, 0)
        
        # Demote to lower queue if not already at lowest
        if current_level < len(self.queues) - 1:
            process.current_queue_level = current_level + 1
        
        # Add back to appropriate queue if not completed
        if not process.is_completed():
            self.add_process(process, current_time)
    
    def tick_quantum(self, current_process: Process):
        """
        Handle quantum tick for current process.
        
        Args:
            current_process: Currently running process
        """
        if current_process and self.current_queue_level is not None:
            # Only tick quantum for RR queues (0 and 1)
            if self.current_queue_level < 2:
                self.queues[self.current_queue_level].tick_quantum(current_process)
    
    def should_preempt_quantum(self, current_process: Process) -> bool:
        """
        Check if current process should be preempted due to quantum expiry.
        
        Args:
            current_process: Currently running process
            
        Returns:
            True if quantum has expired
        """
        if self.current_queue_level is None or self.current_queue_level >= 2:
            return False  # FCFS queue has no quantum
        
        return self.queues[self.current_queue_level].should_preempt_quantum(current_process)
    
    def remove_process(self, process: Process):
        """
        Remove process from all queues.
        
        Args:
            process: Process to remove
        """
        for queue in self.queues:
            queue.remove_process(process)
        
        if process in self.ready_queue:
            self.ready_queue.remove(process)
        
        if process.pid in self.process_queues:
            del self.process_queues[process.pid]
    
    def is_empty(self) -> bool:
        """Check if all queues are empty"""
        return all(queue.is_empty() for queue in self.queues)
    
    def size(self) -> int:
        """Get total size of all queues"""
        return sum(queue.size() for queue in self.queues)
    
    def get_queue_sizes(self) -> List[int]:
        """Get sizes of individual queues"""
        return [queue.size() for queue in self.queues]
    
    def get_info(self) -> str:
        """Get scheduler information"""
        queue_sizes = self.get_queue_sizes()
        return f"MLQ Scheduler - Queue sizes: Q0(RR8)={queue_sizes[0]}, Q1(RR16)={queue_sizes[1]}, Q2(FCFS)={queue_sizes[2]}"