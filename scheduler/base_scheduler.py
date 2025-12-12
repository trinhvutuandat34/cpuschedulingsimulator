"""
Base scheduler interface and common functionality for all scheduling algorithms.
"""

from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
from process import Process, ProcessState
import heapq

class SchedulerBase(ABC):
    """
    Abstract base class for all scheduling algorithms.
    Defines the common interface that all schedulers must implement.
    """
    
    def __init__(self, name: str, **kwargs):
        self.name = name
        self.ready_queue = []
        self.context_switches = 0
        self.last_running_process = None
        self.preemptive = False
        
    @abstractmethod
    def add_process(self, process: Process, current_time: int):
        """Add a process to the ready queue"""
        pass
    
    @abstractmethod
    def select_next_process(self, current_time: int) -> Optional[Process]:
        """Select the next process to run from the ready queue"""
        pass
    
    @abstractmethod
    def should_preempt(self, current_process: Optional[Process], 
                      new_process: Process, current_time: int) -> bool:
        """Determine if current process should be preempted by new process"""
        pass
    
    def remove_process(self, process: Process):
        """Remove a process from the ready queue"""
        if process in self.ready_queue:
            self.ready_queue.remove(process)
    
    def is_empty(self) -> bool:
        """Check if ready queue is empty"""
        return len(self.ready_queue) == 0
    
    def size(self) -> int:
        """Get the size of ready queue"""
        return len(self.ready_queue)
    
    def get_processes(self) -> List[Process]:
        """Get all processes in ready queue"""
        return self.ready_queue.copy()
    
    def handle_process_switch(self, old_process: Optional[Process], 
                            new_process: Optional[Process]):
        """Handle context switch between processes"""
        if old_process != new_process and old_process is not None and new_process is not None:
            self.context_switches += 1
        self.last_running_process = new_process
    
    def reset_statistics(self):
        """Reset scheduler statistics"""
        self.context_switches = 0
        self.last_running_process = None
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get scheduler statistics"""
        return {
            'context_switches': self.context_switches,
            'ready_queue_size': self.size()
        }