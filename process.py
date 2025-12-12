"""
Process Control Block (PCB) implementation for CPU scheduling simulation.
"""

from enum import Enum
from typing import List, Optional
import copy

class ProcessState(Enum):
    """Process states in the simulation"""
    NEW = "New"
    READY = "Ready"
    RUNNING = "Running"
    WAITING = "Waiting"
    TERMINATED = "Terminated"

class Process:
    """
    Process Control Block (PCB) containing all process information.
    
    Attributes:
        pid: Process ID (unique identifier)
        arrival_time: Time when process arrives in the system
        priority: Process priority (lower number = higher priority)
        execution_profile: List of CPU and I/O bursts [CPU1, IO1, CPU2, IO2, ...]
        period: Period for real-time processes (0 for non-RT processes)
        deadline: Relative deadline for real-time processes (0 for non-RT processes)
    """
    
    def __init__(self, pid: int, arrival_time: int, priority: int, 
                 execution_profile: List[int], period: int = 0, deadline: int = 0):
        # Basic process information
        self.pid = pid
        self.arrival_time = arrival_time
        self.original_priority = priority
        self.priority = priority  # Current priority (can change with aging)
        self.execution_profile = execution_profile.copy()
        self.period = period
        self.relative_deadline = deadline
        
        # Real-time specific
        self.is_realtime = period > 0
        self.absolute_deadline = arrival_time + deadline if self.is_realtime else 0
        self.release_time = arrival_time
        self.instance_number = 1
        
        # Runtime state
        self.state = ProcessState.NEW
        self.current_burst_index = 0
        self.remaining_burst_time = execution_profile[0] if execution_profile else 0
        self.total_cpu_time = sum(execution_profile[i] for i in range(0, len(execution_profile), 2))
        self.remaining_cpu_time = self.total_cpu_time
        
        # Timing statistics
        self.start_time = None  # First time process starts running
        self.completion_time = None
        self.waiting_time = 0
        self.turnaround_time = 0
        self.response_time = None
        self.last_ready_time = arrival_time
        
        # Queue management (for MLQ)
        self.current_queue_level = 0  # Start at highest priority queue
        self.quantum_used = 0
        
        # I/O management
        self.io_completion_time = None
        
    def is_cpu_burst(self) -> bool:
        """Check if current burst is a CPU burst"""
        return self.current_burst_index % 2 == 0
    
    def is_io_burst(self) -> bool:
        """Check if current burst is an I/O burst"""
        return self.current_burst_index % 2 == 1
    
    def get_current_burst_time(self) -> int:
        """Get the total time for current burst"""
        if self.current_burst_index < len(self.execution_profile):
            return self.execution_profile[self.current_burst_index]
        return 0
    
    def complete_current_burst(self):
        """Complete the current burst and move to next one"""
        if self.is_cpu_burst():
            self.remaining_cpu_time -= self.execution_profile[self.current_burst_index]
        
        self.current_burst_index += 1
        if self.current_burst_index < len(self.execution_profile):
            self.remaining_burst_time = self.execution_profile[self.current_burst_index]
        else:
            self.remaining_burst_time = 0
    
    def has_more_bursts(self) -> bool:
        """Check if process has more bursts to execute"""
        return self.current_burst_index < len(self.execution_profile)
    
    def is_completed(self) -> bool:
        """Check if process has completed all bursts"""
        return not self.has_more_bursts()
    
    def execute_cpu(self, time_units: int = 1) -> bool:
        """
        Execute CPU for specified time units.
        Returns True if burst is completed, False otherwise.
        """
        if not self.is_cpu_burst() or self.remaining_burst_time <= 0:
            return True
        
        self.remaining_burst_time -= time_units
        return self.remaining_burst_time <= 0
    
    def start_io(self, current_time: int):
        """Start I/O operation"""
        if self.is_io_burst():
            self.io_completion_time = current_time + self.remaining_burst_time
            self.state = ProcessState.WAITING
    
    def update_waiting_time(self):
        """Update waiting time (called each tick when in Ready state)"""
        if self.state == ProcessState.READY:
            self.waiting_time += 1
    
    def set_running(self, current_time: int):
        """Set process to running state"""
        self.state = ProcessState.RUNNING
        if self.start_time is None:
            self.start_time = current_time
            self.response_time = current_time - self.arrival_time
    
    def set_ready(self, current_time: int):
        """Set process to ready state"""
        self.state = ProcessState.READY
        self.last_ready_time = current_time
    
    def set_terminated(self, current_time: int):
        """Set process to terminated state and calculate final statistics"""
        self.state = ProcessState.TERMINATED
        self.completion_time = current_time
        self.turnaround_time = current_time - self.arrival_time
    
    def create_next_instance(self, current_time: int) -> 'Process':
        """Create next periodic instance for real-time processes"""
        if not self.is_realtime:
            return None
        
        next_release = self.release_time + self.period
        next_process = Process(
            pid=self.pid,
            arrival_time=next_release,
            priority=self.original_priority,
            execution_profile=self.execution_profile.copy(),
            period=self.period,
            deadline=self.relative_deadline
        )
        next_process.instance_number = self.instance_number + 1
        next_process.release_time = next_release
        next_process.absolute_deadline = next_release + self.relative_deadline
        
        return next_process
    
    def apply_aging(self, aging_factor: int = 10):
        """Apply priority aging (decrease priority number = increase actual priority)"""
        if self.state == ProcessState.READY and self.waiting_time > 0:
            priority_boost = self.waiting_time // aging_factor
            self.priority = max(0, self.original_priority - priority_boost)
    
    def reset_quantum(self):
        """Reset quantum usage for round robin scheduling"""
        self.quantum_used = 0
    
    def use_quantum(self, amount: int = 1):
        """Use quantum time"""
        self.quantum_used += amount
    
    def __str__(self) -> str:
        """String representation of the process"""
        rt_info = f" (RT: P={self.period}, D={self.relative_deadline})" if self.is_realtime else ""
        return f"P{self.pid}[{self.state.value}]{rt_info}"
    
    def __repr__(self) -> str:
        return self.__str__()
    
    def get_info_dict(self) -> dict:
        """Get process information as dictionary for display"""
        return {
            'PID': self.pid,
            'State': self.state.value,
            'Priority': self.priority,
            'Remaining CPU': self.remaining_cpu_time,
            'Current Burst': f"{'CPU' if self.is_cpu_burst() else 'I/O'}({self.remaining_burst_time})",
            'Queue Level': self.current_queue_level if hasattr(self, 'current_queue_level') else 0,
            'Waiting Time': self.waiting_time
        }