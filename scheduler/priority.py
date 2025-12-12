"""
Priority Scheduling Implementation
Both static and dynamic priority scheduling with aging support.
"""

from typing import Optional
from process import Process
from .base_scheduler import SchedulerBase

class PriorityScheduler(SchedulerBase):
    """
    Priority-based scheduler with optional aging mechanism.
    
    Processes are scheduled based on priority (lower number = higher priority).
    Supports both static priority and dynamic priority with aging to prevent starvation.
    """
    
    def __init__(self, preemptive: bool = True, aging_enabled: bool = False, aging_factor: int = 10):
        name = f"Priority ({'Preemptive' if preemptive else 'Non-preemptive'}"
        if aging_enabled:
            name += " with Aging"
        name += ")"
        
        super().__init__(name)
        self.preemptive = preemptive
        self.aging_enabled = aging_enabled
        self.aging_factor = aging_factor  # Reduce priority by 1 every aging_factor time units
    
    def add_process(self, process: Process, current_time: int):
        """
        Add process to ready queue, maintaining priority order.
        
        Args:
            process: Process to add to ready queue
            current_time: Current simulation time
        """
        self.ready_queue.append(process)
        # Sort by priority (lower number = higher priority)
        self.ready_queue.sort(key=lambda p: (p.priority, p.arrival_time))
        process.set_ready(current_time)
    
    def select_next_process(self, current_time: int) -> Optional[Process]:
        """
        Select process with highest priority (lowest priority number).
        
        Args:
            current_time: Current simulation time
            
        Returns:
            Highest priority process, or None if queue is empty
        """
        if self.ready_queue:
            # Apply aging if enabled
            if self.aging_enabled:
                self._apply_aging()
                # Re-sort after aging
                self.ready_queue.sort(key=lambda p: (p.priority, p.arrival_time))
            
            process = self.ready_queue.pop(0)
            return process
        return None
    
    def should_preempt(self, current_process: Optional[Process], 
                      new_process: Process, current_time: int) -> bool:
        """
        Preempt if new process has higher priority (lower priority number).
        
        Args:
            current_process: Currently running process
            new_process: Newly arrived process
            current_time: Current simulation time
            
        Returns:
            True if new process should preempt current process
        """
        if not self.preemptive or current_process is None:
            return False
        
        return new_process.priority < current_process.priority
    
    def _apply_aging(self):
        """Apply aging to all processes in ready queue"""
        for process in self.ready_queue:
            if process.waiting_time > 0:
                process.apply_aging(self.aging_factor)
    
    def update_waiting_processes(self):
        """Update waiting time and apply aging if enabled"""
        if self.aging_enabled:
            for process in self.ready_queue:
                process.update_waiting_time()
                if process.waiting_time % self.aging_factor == 0 and process.waiting_time > 0:
                    # Apply aging every aging_factor time units
                    old_priority = process.priority
                    process.apply_aging(self.aging_factor)
                    if process.priority != old_priority:
                        # Re-sort queue if priorities changed
                        self.ready_queue.sort(key=lambda p: (p.priority, p.arrival_time))
    
    def get_info(self) -> str:
        """Get scheduler information"""
        if self.ready_queue:
            priorities = [p.priority for p in self.ready_queue[:3]]
            return f"{self.name} - Ready Queue: {len(self.ready_queue)} processes, Next priorities: {priorities}"
        return f"{self.name} - Ready Queue: {len(self.ready_queue)} processes"