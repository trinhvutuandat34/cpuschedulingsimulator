"""
Discrete-time CPU scheduling simulator.
Handles the main simulation loop and event processing.
"""

from typing import List, Dict, Optional, Tuple, Any
from enum import Enum
from process import Process, ProcessState
from scheduler.base_scheduler import SchedulerBase
import copy

class EventType(Enum):
    """Types of simulation events"""
    PROCESS_ARRIVAL = "Process Arrival"
    CPU_BURST_COMPLETE = "CPU Burst Complete"
    IO_COMPLETE = "I/O Complete"
    QUANTUM_EXPIRE = "Quantum Expire"
    PREEMPTION = "Preemption"

class SimulationEvent:
    """Represents a simulation event"""
    def __init__(self, time: int, event_type: EventType, process: Process, description: str = ""):
        self.time = time
        self.event_type = event_type
        self.process = process
        self.description = description
    
    def __str__(self):
        return f"[Time {self.time}] {self.event_type.value}: {self.description}"

class CPUSchedulingSimulator:
    """
    Main simulation engine for CPU scheduling algorithms.
    
    Implements discrete-time simulation with proper event handling:
    - Process arrivals
    - CPU burst completions
    - I/O completions
    - Quantum expiry (for RR and MLQ)
    - Priority preemptions
    """
    
    def __init__(self, scheduler: SchedulerBase, max_time: int = 1000):
        self.scheduler = scheduler
        self.max_time = max_time
        
        # Simulation state
        self.current_time = 0
        self.running_process = None
        self.cpu_idle_time = 0
        
        # Process management
        self.all_processes = []
        self.arriving_processes = []
        self.waiting_processes = []  # Processes doing I/O
        self.completed_processes = []
        
        # Event logging
        self.events = []
        self.gantt_chart = []  # List of (start_time, end_time, process_id)
        
        # Statistics
        self.total_context_switches = 0
        self.cpu_busy_time = 0
        
        # Real-time process management
        self.rt_process_templates = []  # Templates for periodic processes
        
    def add_processes(self, processes: List[Process]):
        """
        Add processes to the simulation.
        
        Args:
            processes: List of processes to simulate
        """
        self.all_processes = processes.copy()
        
        # Separate real-time templates from regular processes
        for process in processes:
            if process.is_realtime:
                self.rt_process_templates.append(process)
            
        # Sort by arrival time for efficient processing
        self.arriving_processes = sorted(processes, key=lambda p: p.arrival_time)
        
    def log_event(self, event_type: EventType, process: Process, description: str = ""):
        """Log a simulation event"""
        event = SimulationEvent(self.current_time, event_type, process, description)
        self.events.append(event)
        
    def handle_process_arrivals(self):
        """Handle processes arriving at current time"""
        arrived_processes = []
        
        # Check for regular process arrivals
        while (self.arriving_processes and 
               self.arriving_processes[0].arrival_time <= self.current_time):
            process = self.arriving_processes.pop(0)
            arrived_processes.append(process)
            
        # Check for periodic real-time process releases
        for template in self.rt_process_templates:
            if self.should_release_rt_process(template):
                new_instance = template.create_next_instance(self.current_time)
                if new_instance and self.current_time < self.max_time:
                    arrived_processes.append(new_instance)
                    self.arriving_processes.append(new_instance)
                    self.arriving_processes.sort(key=lambda p: p.arrival_time)
        
        # Process all arrivals
        for process in arrived_processes:
            self.log_event(EventType.PROCESS_ARRIVAL, process, 
                          f"P{process.pid} arrives (Priority: {process.priority})")
            
            # Add to scheduler's ready queue
            self.scheduler.add_process(process, self.current_time)
            
            # Check for preemption
            if (self.running_process and 
                self.scheduler.should_preempt(self.running_process, process, self.current_time)):
                self.preempt_current_process(process)
    
    def should_release_rt_process(self, template: Process) -> bool:
        """Check if a periodic RT process should release a new instance"""
        if not template.is_realtime:
            return False
            
        # Calculate next release time
        next_release = template.release_time + template.period
        
        # Release if it's time and we haven't exceeded simulation time
        if (self.current_time >= next_release and 
            next_release < self.max_time):
            template.release_time = next_release
            return True
        return False
    
    def handle_cpu_execution(self):
        """Handle CPU execution for current running process"""
        if not self.running_process:
            self.cpu_idle_time += 1
            return
            
        # Execute CPU for one time unit
        self.cpu_busy_time += 1
        burst_completed = self.running_process.execute_cpu(1)
        
        # Handle quantum for time-sliced algorithms
        if hasattr(self.scheduler, 'tick_quantum'):
            self.scheduler.tick_quantum(self.running_process)
            
        # Check for quantum expiry (RR, MLQ)
        if (hasattr(self.scheduler, 'should_preempt_quantum') and 
            self.scheduler.should_preempt_quantum(self.running_process)):
            self.handle_quantum_expiry()
            return
            
        # Handle burst completion
        if burst_completed:
            self.handle_burst_completion()
    
    def handle_burst_completion(self):
        """Handle completion of current CPU burst"""
        if not self.running_process:
            return
            
        process = self.running_process
        self.running_process = None
        
        # Complete current burst
        process.complete_current_burst()
        
        self.log_event(EventType.CPU_BURST_COMPLETE, process,
                      f"P{process.pid} completed CPU burst")
        
        # Check what to do next
        if process.is_completed():
            # Process is completely done
            self.complete_process(process)
        elif process.has_more_bursts() and process.is_io_burst():
            # Start I/O
            self.start_io_operation(process)
        else:
            # Shouldn't happen, but handle gracefully
            self.complete_process(process)
    
    def handle_quantum_expiry(self):
        """Handle quantum expiry for time-sliced algorithms"""
        if not self.running_process:
            return
            
        process = self.running_process
        self.running_process = None
        
        self.log_event(EventType.QUANTUM_EXPIRE, process,
                      f"P{process.pid} quantum expired, preempting")
        
        # Handle MLQ demotion
        if hasattr(self.scheduler, 'handle_quantum_expiry'):
            self.scheduler.handle_quantum_expiry(process, self.current_time)
        else:
            # Regular RR - add back to ready queue
            process.set_ready(self.current_time)
            self.scheduler.add_process(process, self.current_time)
    
    def start_io_operation(self, process: Process):
        """Start I/O operation for process"""
        process.start_io(self.current_time)
        self.waiting_processes.append(process)
        
        self.log_event(EventType.IO_COMPLETE, process,
                      f"P{process.pid} starts I/O (duration: {process.remaining_burst_time})")
    
    def handle_io_completions(self):
        """Handle I/O completions at current time"""
        completed_io = []
        
        for process in self.waiting_processes:
            if process.io_completion_time <= self.current_time:
                completed_io.append(process)
        
        for process in completed_io:
            self.waiting_processes.remove(process)
            process.complete_current_burst()
            
            self.log_event(EventType.IO_COMPLETE, process,
                          f"P{process.pid} completed I/O, back to Ready")
            
            # Add back to ready queue
            self.scheduler.add_process(process, self.current_time)
            
            # Check for preemption
            if (self.running_process and 
                self.scheduler.should_preempt(self.running_process, process, self.current_time)):
                self.preempt_current_process(process)
    
    def preempt_current_process(self, preempting_process: Process):
        """Preempt currently running process"""
        if not self.running_process:
            return
            
        preempted = self.running_process
        self.running_process = None
        
        self.log_event(EventType.PREEMPTION, preempted,
                      f"P{preempted.pid} preempted by P{preempting_process.pid}")
        
        # Add preempted process back to ready queue
        preempted.set_ready(self.current_time)
        self.scheduler.add_process(preempted, self.current_time)
        
        self.total_context_switches += 1
    
    def schedule_next_process(self):
        """Select and start next process if CPU is idle"""
        if self.running_process is not None:
            return  # CPU is busy
            
        next_process = self.scheduler.select_next_process(self.current_time)
        if next_process:
            old_process = self.running_process
            self.running_process = next_process
            next_process.set_running(self.current_time)
            
            # Handle context switch
            self.scheduler.handle_process_switch(old_process, next_process)
            if old_process != next_process and old_process is not None:
                self.total_context_switches += 1
            
            # Start new Gantt chart entry
            self.start_gantt_entry(next_process)
            
            self.log_event(EventType.PROCESS_ARRIVAL, next_process,
                          f"P{next_process.pid} starts running")
    
    def complete_process(self, process: Process):
        """Complete a process"""
        process.set_terminated(self.current_time)
        self.completed_processes.append(process)
        
        self.log_event(EventType.CPU_BURST_COMPLETE, process,
                      f"P{process.pid} completed at time {self.current_time}")
        
        # End current Gantt chart entry
        self.end_gantt_entry()
    
    def start_gantt_entry(self, process: Process):
        """Start a new Gantt chart entry"""
        # End previous entry if exists
        self.end_gantt_entry()
        
        # Start new entry
        self.gantt_chart.append({
            'start_time': self.current_time,
            'end_time': None,
            'process_id': process.pid,
            'process': process
        })
    
    def end_gantt_entry(self):
        """End current Gantt chart entry"""
        if self.gantt_chart and self.gantt_chart[-1]['end_time'] is None:
            self.gantt_chart[-1]['end_time'] = self.current_time
    
    def update_waiting_times(self):
        """Update waiting times for all ready processes"""
        for process in self.scheduler.get_processes():
            if process.state == ProcessState.READY:
                process.update_waiting_time()
        
        # Update scheduler-specific waiting time handling
        if hasattr(self.scheduler, 'update_waiting_processes'):
            self.scheduler.update_waiting_processes()
    
    def run_simulation(self) -> Dict[str, Any]:
        """
        Run the complete simulation.
        
        Returns:
            Dictionary containing simulation results
        """
        self.log_event(EventType.PROCESS_ARRIVAL, None, 
                      f"Simulation started with {self.scheduler.name}")
        
        # Main simulation loop
        while (self.current_time < self.max_time and 
               (self.arriving_processes or self.waiting_processes or 
                self.running_process or not self.scheduler.is_empty())):
            
            # 1. Handle process arrivals
            self.handle_process_arrivals()
            
            # 2. Handle I/O completions
            self.handle_io_completions()
            
            # 3. Schedule next process if CPU is idle
            self.schedule_next_process()
            
            # 4. Execute current process
            self.handle_cpu_execution()
            
            # 5. Update waiting times
            self.update_waiting_times()
            
            # Advance time
            self.current_time += 1
        
        # End final Gantt entry
        self.end_gantt_entry()
        
        # Calculate final statistics
        return self.calculate_statistics()
    
    def calculate_statistics(self) -> Dict[str, Any]:
        """Calculate and return simulation statistics"""
        if not self.completed_processes:
            return {
                'algorithm': self.scheduler.name,
                'avg_waiting_time': 0,
                'avg_turnaround_time': 0,
                'avg_response_time': 0,
                'cpu_utilization': 0,
                'context_switches': self.total_context_switches,
                'completed_processes': 0,
                'gantt_chart': self.gantt_chart,
                'events': self.events
            }
        
        # Calculate averages
        total_waiting = sum(p.waiting_time for p in self.completed_processes)
        total_turnaround = sum(p.turnaround_time for p in self.completed_processes)
        total_response = sum(p.response_time or 0 for p in self.completed_processes)
        
        num_completed = len(self.completed_processes)
        
        avg_waiting_time = total_waiting / num_completed
        avg_turnaround_time = total_turnaround / num_completed
        avg_response_time = total_response / num_completed
        
        # CPU utilization
        cpu_utilization = (self.cpu_busy_time / self.current_time) * 100 if self.current_time > 0 else 0
        
        return {
            'algorithm': self.scheduler.name,
            'avg_waiting_time': avg_waiting_time,
            'avg_turnaround_time': avg_turnaround_time,
            'avg_response_time': avg_response_time,
            'cpu_utilization': cpu_utilization,
            'context_switches': self.total_context_switches + self.scheduler.context_switches,
            'completed_processes': num_completed,
            'total_processes': len(self.all_processes),
            'simulation_time': self.current_time,
            'gantt_chart': self.gantt_chart,
            'events': self.events,
            'processes': self.completed_processes
        }