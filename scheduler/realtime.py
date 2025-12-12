"""
Real-Time Scheduling Algorithms Implementation
Rate Monotonic (RM) and Earliest Deadline First (EDF) schedulers.
"""

from typing import Optional
from process import Process
from .base_scheduler import SchedulerBase
import math

class RateMonotonicScheduler(SchedulerBase):
    """
    Rate Monotonic (RM) scheduler for real-time systems.
    
    Static priority assignment based on period:
    - Shorter period = higher priority
    - Preemptive scheduling
    """
    
    def __init__(self):
        super().__init__("Rate Monotonic")
        self.preemptive = True
    
    def add_process(self, process: Process, current_time: int):
        """
        Add process to ready queue, sorted by period (RM priority).
        
        Args:
            process: Process to add to ready queue
            current_time: Current simulation time
        """
        self.ready_queue.append(process)
        # Sort by period (shorter period = higher priority)
        self.ready_queue.sort(key=lambda p: (p.period if p.period > 0 else float('inf'), p.arrival_time))
        process.set_ready(current_time)
    
    def select_next_process(self, current_time: int) -> Optional[Process]:
        """
        Select process with shortest period (highest RM priority).
        
        Args:
            current_time: Current simulation time
            
        Returns:
            Process with shortest period, or None if queue is empty
        """
        if self.ready_queue:
            process = self.ready_queue.pop(0)
            return process
        return None
    
    def should_preempt(self, current_process: Optional[Process], 
                      new_process: Process, current_time: int) -> bool:
        """
        Preempt if new process has shorter period (higher RM priority).
        
        Args:
            current_process: Currently running process
            new_process: Newly arrived process
            current_time: Current simulation time
            
        Returns:
            True if new process should preempt current process
        """
        if current_process is None:
            return False
        
        # Compare periods (shorter period = higher priority)
        new_period = new_process.period if new_process.period > 0 else float('inf')
        current_period = current_process.period if current_process.period > 0 else float('inf')
        
        return new_period < current_period
    
    def get_info(self) -> str:
        """Get scheduler information"""
        if self.ready_queue:
            periods = [p.period for p in self.ready_queue[:3]]
            return f"RM Scheduler - Ready Queue: {len(self.ready_queue)} processes, Next periods: {periods}"
        return f"RM Scheduler - Ready Queue: {len(self.ready_queue)} processes"


class EDFScheduler(SchedulerBase):
    """
    Earliest Deadline First (EDF) scheduler for real-time systems.
    
    Dynamic priority assignment based on absolute deadline:
    - Earlier deadline = higher priority
    - Preemptive scheduling
    """
    
    def __init__(self):
        super().__init__("Earliest Deadline First")
        self.preemptive = True
    
    def add_process(self, process: Process, current_time: int):
        """
        Add process to ready queue, sorted by absolute deadline.
        
        Args:
            process: Process to add to ready queue
            current_time: Current simulation time
        """
        self.ready_queue.append(process)
        # Sort by absolute deadline (earlier deadline = higher priority)
        self.ready_queue.sort(key=lambda p: (p.absolute_deadline if p.absolute_deadline > 0 else float('inf'), p.arrival_time))
        process.set_ready(current_time)
    
    def select_next_process(self, current_time: int) -> Optional[Process]:
        """
        Select process with earliest absolute deadline.
        
        Args:
            current_time: Current simulation time
            
        Returns:
            Process with earliest deadline, or None if queue is empty
        """
        if self.ready_queue:
            process = self.ready_queue.pop(0)
            return process
        return None
    
    def should_preempt(self, current_process: Optional[Process], 
                      new_process: Process, current_time: int) -> bool:
        """
        Preempt if new process has earlier deadline.
        
        Args:
            current_process: Currently running process
            new_process: Newly arrived process
            current_time: Current simulation time
            
        Returns:
            True if new process should preempt current process
        """
        if current_process is None:
            return False
        
        # Compare absolute deadlines (earlier deadline = higher priority)
        new_deadline = new_process.absolute_deadline if new_process.absolute_deadline > 0 else float('inf')
        current_deadline = current_process.absolute_deadline if current_process.absolute_deadline > 0 else float('inf')
        
        return new_deadline < current_deadline
    
    def get_info(self) -> str:
        """Get scheduler information"""
        if self.ready_queue:
            deadlines = [p.absolute_deadline for p in self.ready_queue[:3]]
            return f"EDF Scheduler - Ready Queue: {len(self.ready_queue)} processes, Next deadlines: {deadlines}"
        return f"EDF Scheduler - Ready Queue: {len(self.ready_queue)} processes"


class SchedulabilityTester:
    """
    Utility class for testing schedulability of real-time task sets.
    """
    
    @staticmethod
    def test_rm_schedulability(processes):
        """
        Test Rate Monotonic schedulability using Liu & Layland bound.
        
        Args:
            processes: List of real-time processes
            
        Returns:
            tuple: (is_schedulable, utilization, bound)
        """
        rt_processes = [p for p in processes if p.is_realtime]
        
        if not rt_processes:
            return True, 0.0, 1.0
        
        n = len(rt_processes)
        utilization = sum(p.total_cpu_time / p.period for p in rt_processes)
        
        # Liu & Layland bound: U <= n * (2^(1/n) - 1)
        bound = n * (2**(1/n) - 1)
        
        is_schedulable = utilization <= bound
        
        return is_schedulable, utilization, bound
    
    @staticmethod
    def test_edf_schedulability(processes):
        """
        Test EDF schedulability (utilization <= 1).
        
        Args:
            processes: List of real-time processes
            
        Returns:
            tuple: (is_schedulable, utilization, bound)
        """
        rt_processes = [p for p in processes if p.is_realtime]
        
        if not rt_processes:
            return True, 0.0, 1.0
        
        utilization = sum(p.total_cpu_time / p.period for p in rt_processes)
        bound = 1.0
        
        is_schedulable = utilization <= bound
        
        return is_schedulable, utilization, bound