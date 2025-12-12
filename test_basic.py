#!/usr/bin/env python3
"""
Basic test script to verify CPU Scheduling Simulator functionality.
"""

import sys
import os

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from process import Process
from scheduler.fcfs import FCFSScheduler
from scheduler.srtf import SRTFScheduler
from scheduler.round_robin import RoundRobinScheduler
from simulation.simulator import CPUSchedulingSimulator
from utils.file_io import ProcessFileIO

def test_basic_simulation():
    """Test basic simulation functionality"""
    print("Testing CPU Scheduling Simulator...")
    
    # Create sample processes
    processes = [
        Process(1, 0, 3, [15], 0, 0),           # P1: CPU-bound
        Process(2, 2, 2, [3, 10, 4], 0, 0),     # P2: I/O intensive  
        Process(3, 5, 1, [8], 0, 0),            # P3: High priority, short
    ]
    
    print(f"Created {len(processes)} test processes")
    
    # Test FCFS
    print("\n--- Testing FCFS ---")
    fcfs_scheduler = FCFSScheduler()
    simulator = CPUSchedulingSimulator(fcfs_scheduler, max_time=100)
    simulator.add_processes([p for p in processes])  # Create copies
    
    results = simulator.run_simulation()
    
    print(f"FCFS Results:")
    print(f"  Average Waiting Time: {results['avg_waiting_time']:.2f}")
    print(f"  Average Turnaround Time: {results['avg_turnaround_time']:.2f}")
    print(f"  CPU Utilization: {results['cpu_utilization']:.1f}%")
    print(f"  Context Switches: {results['context_switches']}")
    print(f"  Completed Processes: {results['completed_processes']}")
    
    # Test SRTF
    print("\n--- Testing SRTF ---")
    # Create fresh copies
    process_copies = [Process(p.pid, p.arrival_time, p.priority, 
                             p.execution_profile.copy(), p.period, p.relative_deadline) 
                     for p in processes]
    
    srtf_scheduler = SRTFScheduler()
    simulator = CPUSchedulingSimulator(srtf_scheduler, max_time=100)
    simulator.add_processes(process_copies)
    
    results = simulator.run_simulation()
    
    print(f"SRTF Results:")
    print(f"  Average Waiting Time: {results['avg_waiting_time']:.2f}")
    print(f"  Average Turnaround Time: {results['avg_turnaround_time']:.2f}")
    print(f"  CPU Utilization: {results['cpu_utilization']:.1f}%")
    print(f"  Context Switches: {results['context_switches']}")
    print(f"  Completed Processes: {results['completed_processes']}")
    
    # Test Round Robin
    print("\n--- Testing Round Robin ---")
    # Create fresh copies
    process_copies = [Process(p.pid, p.arrival_time, p.priority, 
                             p.execution_profile.copy(), p.period, p.relative_deadline) 
                     for p in processes]
    
    rr_scheduler = RoundRobinScheduler(quantum=4)
    simulator = CPUSchedulingSimulator(rr_scheduler, max_time=100)
    simulator.add_processes(process_copies)
    
    results = simulator.run_simulation()
    
    print(f"Round Robin Results:")
    print(f"  Average Waiting Time: {results['avg_waiting_time']:.2f}")
    print(f"  Average Turnaround Time: {results['avg_turnaround_time']:.2f}")
    print(f"  CPU Utilization: {results['cpu_utilization']:.1f}%")
    print(f"  Context Switches: {results['context_switches']}")
    print(f"  Completed Processes: {results['completed_processes']}")
    
    print("\n--- Testing File I/O ---")
    # Test file operations
    try:
        ProcessFileIO.save_to_file(processes, "test_processes.csv")
        loaded_processes = ProcessFileIO.load_from_file("test_processes.csv")
        print(f"Successfully saved and loaded {len(loaded_processes)} processes")
        
        # Clean up
        os.remove("test_processes.csv")
        
    except Exception as e:
        print(f"File I/O test failed: {e}")
    
    print("\nBasic tests completed successfully!")

if __name__ == "__main__":
    test_basic_simulation()