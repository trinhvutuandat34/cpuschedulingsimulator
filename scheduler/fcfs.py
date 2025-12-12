"""
First-Come, First-Served (FCFS) Scheduler Implementation
Non-preemptive scheduling algorithm that serves processes in arrival order.
"""

from typing import Optional
from process import Process
from .base_scheduler import SchedulerBase

class FCFSScheduler(SchedulerBase):
    """
    First-Come, First-Served scheduler.
    
    Processes are served in the order they arrive (FIFO).
    This is a non-preemptive algorithm - once a process starts running,
    it continues until it completes its CPU burst or blocks for I/O.
    """
    
    def __init__(self):
        super().__init__("FCFS")
        self.preemptive = False
    
    def add_process(self, process: Process, current_time: int):
        """
        Add process to the end of the ready queue (FIFO order).
        
        Args:
            process: Process to add to ready queue
            current_time: Current simulation time
        """
        self.ready_queue.append(process)
        process.set_ready(current_time)
    
    def select_next_process(self, current_time: int) -> Optional[Process]:
        """
        Select the first process in the queue (FIFO).
        
        Args:
            current_time: Current simulation time
            
        Returns:
            Next process to run, or None if queue is empty
        """
        if self.ready_queue:
            process = self.ready_queue.pop(0)  # Remove from front of queue
            return process
        return None
    
    def should_preempt(self, current_process: Optional[Process], 
                      new_process: Process, current_time: int) -> bool:
        """
        FCFS is non-preemptive, so never preempt.
        
        Args:
            current_process: Currently running process
            new_process: Newly arrived process
            current_time: Current simulation time
            
        Returns:
            False (FCFS never preempts)
        """
        return False
    
    def get_info(self) -> str:
        """Get scheduler information"""
        return f"FCFS Scheduler - Ready Queue: {len(self.ready_queue)} processes"