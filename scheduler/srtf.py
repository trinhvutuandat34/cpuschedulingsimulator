"""
Shortest Remaining Time First (SRTF) Scheduler Implementation
Preemptive version of Shortest Job First (SJF) scheduling algorithm.
"""

from typing import Optional
from process import Process
from .base_scheduler import SchedulerBase

class SRTFScheduler(SchedulerBase):
    """
    Shortest Remaining Time First scheduler.
    
    Always selects the process with the shortest remaining CPU time.
    This is a preemptive algorithm - if a new process arrives with
    shorter remaining time than the current process, preemption occurs.
    """
    
    def __init__(self):
        super().__init__("SRTF")
        self.preemptive = True
    
    def add_process(self, process: Process, current_time: int):
        """
        Add process to ready queue, maintaining order by remaining CPU time.
        
        Args:
            process: Process to add to ready queue
            current_time: Current simulation time
        """
        self.ready_queue.append(process)
        # Sort by remaining CPU time (shortest first)
        self.ready_queue.sort(key=lambda p: p.remaining_cpu_time)
        process.set_ready(current_time)
    
    def select_next_process(self, current_time: int) -> Optional[Process]:
        """
        Select process with shortest remaining CPU time.
        
        Args:
            current_time: Current simulation time
            
        Returns:
            Process with shortest remaining CPU time, or None if queue is empty
        """
        if self.ready_queue:
            # Queue is already sorted by remaining CPU time
            process = self.ready_queue.pop(0)
            return process
        return None
    
    def should_preempt(self, current_process: Optional[Process], 
                      new_process: Process, current_time: int) -> bool:
        """
        Preempt if new process has shorter remaining CPU time.
        
        Args:
            current_process: Currently running process
            new_process: Newly arrived process
            current_time: Current simulation time
            
        Returns:
            True if new process should preempt current process
        """
        if current_process is None:
            return False
        
        return new_process.remaining_cpu_time < current_process.remaining_cpu_time
    
    def get_info(self) -> str:
        """Get scheduler information"""
        if self.ready_queue:
            next_times = [p.remaining_cpu_time for p in self.ready_queue[:3]]
            return f"SRTF Scheduler - Ready Queue: {len(self.ready_queue)} processes, Next times: {next_times}"
        return f"SRTF Scheduler - Ready Queue: {len(self.ready_queue)} processes"