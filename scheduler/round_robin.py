"""
Round Robin (RR) Scheduler Implementation
Time-sharing scheduling algorithm with fixed time quantum.
"""

from typing import Optional
from process import Process
from .base_scheduler import SchedulerBase

class RoundRobinScheduler(SchedulerBase):
    """
    Round Robin scheduler with time quantum.
    
    Each process gets a fixed time slice (quantum) to execute.
    When quantum expires, the process is moved to the end of the queue.
    """
    
    def __init__(self, quantum: int = 4):
        super().__init__("Round Robin")
        self.quantum = quantum
        self.preemptive = True
        self.current_quantum_used = 0
    
    def add_process(self, process: Process, current_time: int):
        """
        Add process to the end of the ready queue (circular queue).
        
        Args:
            process: Process to add to ready queue
            current_time: Current simulation time
        """
        self.ready_queue.append(process)
        process.set_ready(current_time)
        process.reset_quantum()
    
    def select_next_process(self, current_time: int) -> Optional[Process]:
        """
        Select the first process in the queue (FIFO for fairness).
        
        Args:
            current_time: Current simulation time
            
        Returns:
            Next process to run, or None if queue is empty
        """
        if self.ready_queue:
            process = self.ready_queue.pop(0)
            process.reset_quantum()
            self.current_quantum_used = 0
            return process
        return None
    
    def should_preempt(self, current_process: Optional[Process], 
                      new_process: Process, current_time: int) -> bool:
        """
        Round Robin doesn't preempt on arrival, only on quantum expiry.
        
        Args:
            current_process: Currently running process
            new_process: Newly arrived process
            current_time: Current simulation time
            
        Returns:
            False (RR only preempts on quantum expiry)
        """
        return False
    
    def should_preempt_quantum(self, current_process: Process) -> bool:
        """
        Check if current process should be preempted due to quantum expiry.
        
        Args:
            current_process: Currently running process
            
        Returns:
            True if quantum has expired
        """
        return current_process.quantum_used >= self.quantum
    
    def tick_quantum(self, current_process: Process):
        """
        Increment quantum usage for current process.
        
        Args:
            current_process: Currently running process
        """
        if current_process:
            current_process.use_quantum()
            self.current_quantum_used += 1
    
    def preempt_quantum_expired(self, process: Process, current_time: int):
        """
        Handle quantum expiry preemption.
        
        Args:
            process: Process whose quantum expired
            current_time: Current simulation time
        """
        if process and not process.is_completed():
            # Move process back to ready queue
            self.add_process(process, current_time)
    
    def get_info(self) -> str:
        """Get scheduler information"""
        return f"RR Scheduler (Q={self.quantum}) - Ready Queue: {len(self.ready_queue)} processes, Current quantum used: {self.current_quantum_used}"