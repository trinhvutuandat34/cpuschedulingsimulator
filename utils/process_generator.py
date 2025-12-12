"""
Random process generator for testing scheduling algorithms.
"""

import random
from typing import List, Tuple
from process import Process

class ProcessGenerator:
    """
    Generates random processes for testing scheduling algorithms.
    """
    
    @staticmethod
    def generate_random_processes(
        num_processes: int = 5,
        max_arrival_time: int = 10,
        priority_range: Tuple[int, int] = (1, 5),
        cpu_burst_range: Tuple[int, int] = (1, 20),
        io_burst_range: Tuple[int, int] = (5, 15),
        max_bursts: int = 5,
        rt_probability: float = 0.2,
        period_range: Tuple[int, int] = (10, 50),
        deadline_factor: float = 0.8
    ) -> List[Process]:
        """
        Generate a list of random processes.
        
        Args:
            num_processes: Number of processes to generate
            max_arrival_time: Maximum arrival time
            priority_range: Range for process priorities
            cpu_burst_range: Range for CPU burst durations
            io_burst_range: Range for I/O burst durations
            max_bursts: Maximum number of CPU/I/O bursts per process
            rt_probability: Probability of generating real-time processes
            period_range: Range for RT process periods
            deadline_factor: Deadline as factor of period for RT processes
            
        Returns:
            List of randomly generated Process objects
        """
        processes = []
        
        for pid in range(1, num_processes + 1):
            # Random arrival time
            arrival_time = random.randint(0, max_arrival_time)
            
            # Random priority
            priority = random.randint(priority_range[0], priority_range[1])
            
            # Generate execution profile
            execution_profile = ProcessGenerator._generate_execution_profile(
                cpu_burst_range, io_burst_range, max_bursts
            )
            
            # Determine if real-time process
            is_realtime = random.random() < rt_probability
            
            if is_realtime:
                period = random.randint(period_range[0], period_range[1])
                deadline = int(period * deadline_factor)
            else:
                period = 0
                deadline = 0
            
            process = Process(pid, arrival_time, priority, execution_profile, period, deadline)
            processes.append(process)
        
        return processes
    
    @staticmethod
    def _generate_execution_profile(
        cpu_range: Tuple[int, int],
        io_range: Tuple[int, int],
        max_bursts: int
    ) -> List[int]:
        """
        Generate execution profile (alternating CPU and I/O bursts).
        
        Args:
            cpu_range: Range for CPU burst durations
            io_range: Range for I/O burst durations
            max_bursts: Maximum number of bursts
            
        Returns:
            List of burst durations
        """
        profile = []
        num_cpu_bursts = random.randint(1, max_bursts)
        
        for i in range(num_cpu_bursts):
            # Add CPU burst
            cpu_burst = random.randint(cpu_range[0], cpu_range[1])
            profile.append(cpu_burst)
            
            # Add I/O burst (except for last CPU burst)
            if i < num_cpu_bursts - 1:
                io_burst = random.randint(io_range[0], io_range[1])
                profile.append(io_burst)
        
        return profile
    
    @staticmethod
    def generate_cpu_intensive_processes(num_processes: int = 3) -> List[Process]:
        """
        Generate CPU-intensive processes (long CPU bursts, minimal I/O).
        
        Args:
            num_processes: Number of processes to generate
            
        Returns:
            List of CPU-intensive processes
        """
        processes = []
        
        for pid in range(1, num_processes + 1):
            arrival_time = random.randint(0, 5)
            priority = random.randint(1, 5)
            
            # Long CPU burst with minimal or no I/O
            cpu_burst = random.randint(15, 30)
            execution_profile = [cpu_burst]
            
            process = Process(pid, arrival_time, priority, execution_profile)
            processes.append(process)
        
        return processes
    
    @staticmethod
    def generate_io_intensive_processes(num_processes: int = 3) -> List[Process]:
        """
        Generate I/O-intensive processes (short CPU bursts, long I/O).
        
        Args:
            num_processes: Number of processes to generate
            
        Returns:
            List of I/O-intensive processes
        """
        processes = []
        
        for pid in range(1, num_processes + 1):
            arrival_time = random.randint(0, 5)
            priority = random.randint(1, 5)
            
            # Multiple short CPU bursts with long I/O
            execution_profile = []
            num_bursts = random.randint(3, 5)
            
            for i in range(num_bursts):
                cpu_burst = random.randint(1, 5)  # Short CPU
                execution_profile.append(cpu_burst)
                
                if i < num_bursts - 1:  # Don't add I/O after last CPU burst
                    io_burst = random.randint(10, 20)  # Long I/O
                    execution_profile.append(io_burst)
            
            process = Process(pid, arrival_time, priority, execution_profile)
            processes.append(process)
        
        return processes
    
    @staticmethod
    def generate_realtime_processes(num_processes: int = 3) -> List[Process]:
        """
        Generate real-time periodic processes.
        
        Args:
            num_processes: Number of RT processes to generate
            
        Returns:
            List of real-time processes
        """
        processes = []
        
        # Common periods for RT systems
        periods = [10, 20, 25, 50, 100]
        
        for pid in range(1, num_processes + 1):
            arrival_time = 0  # RT processes typically start at time 0
            priority = pid  # Priority based on PID (will be overridden by RM/EDF)
            
            period = random.choice(periods)
            deadline = period  # Deadline = Period for simplicity
            
            # CPU requirement should be much less than period
            max_cpu = int(period * 0.3)  # Max 30% utilization per process
            cpu_burst = random.randint(1, max(1, max_cpu))
            
            execution_profile = [cpu_burst]
            
            process = Process(pid, arrival_time, priority, execution_profile, period, deadline)
            processes.append(process)
        
        return processes
    
    @staticmethod
    def generate_mixed_workload(
        num_regular: int = 3,
        num_rt: int = 2,
        save_to_file: str = None
    ) -> List[Process]:
        """
        Generate a mixed workload with regular and real-time processes.
        
        Args:
            num_regular: Number of regular processes
            num_rt: Number of real-time processes
            save_to_file: Optional filename to save the generated processes
            
        Returns:
            List of mixed processes
        """
        processes = []
        
        # Generate regular processes
        regular_processes = ProcessGenerator.generate_random_processes(
            num_processes=num_regular,
            rt_probability=0.0  # No RT in this batch
        )
        
        # Generate RT processes
        rt_processes = ProcessGenerator.generate_realtime_processes(num_rt)
        
        # Adjust PIDs to avoid conflicts
        for i, process in enumerate(rt_processes):
            process.pid = num_regular + i + 1
        
        processes.extend(regular_processes)
        processes.extend(rt_processes)
        
        # Save to file if requested
        if save_to_file:
            from utils.file_io import ProcessFileIO
            ProcessFileIO.save_to_file(processes, save_to_file)
            print(f"Generated mixed workload saved to {save_to_file}")
        
        return processes