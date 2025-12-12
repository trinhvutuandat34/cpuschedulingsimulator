#!/usr/bin/env python3
"""
Demo script showcasing the CPU Scheduling Simulator capabilities.
"""

import sys
import os

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from process import Process
from scheduler.fcfs import FCFSScheduler
from scheduler.srtf import SRTFScheduler
from scheduler.round_robin import RoundRobinScheduler
from scheduler.priority import PriorityScheduler
from scheduler.mlq import MLQScheduler
from scheduler.realtime import RateMonotonicScheduler, EDFScheduler, SchedulabilityTester
from simulation.simulator import CPUSchedulingSimulator
from utils.process_generator import ProcessGenerator
from utils.file_io import ProcessFileIO

def demo_basic_algorithms():
    """Demonstrate basic scheduling algorithms"""
    print("=" * 60)
    print("CPU SCHEDULING SIMULATOR DEMO")
    print("=" * 60)
    
    # Create sample processes
    processes = [
        Process(1, 0, 3, [15], 0, 0),           # P1: Long CPU burst
        Process(2, 2, 2, [3, 10, 4, 12, 5], 0, 0),  # P2: I/O intensive
        Process(3, 5, 1, [8], 0, 0),            # P3: High priority, medium
        Process(4, 1, 5, [25], 0, 0),           # P4: Low priority, very long
    ]
    
    print(f"\nSample Process Set:")
    print(f"{'PID':<4} {'Arrival':<8} {'Priority':<8} {'CPU Profile':<15}")
    print("-" * 40)
    for p in processes:
        profile_str = ','.join(map(str, p.execution_profile))
        print(f"{p.pid:<4} {p.arrival_time:<8} {p.priority:<8} {profile_str:<15}")
    
    algorithms = [
        ("FCFS", FCFSScheduler()),
        ("SRTF", SRTFScheduler()),
        ("Round Robin", RoundRobinScheduler(quantum=4)),
        ("Priority", PriorityScheduler(preemptive=True)),
        ("MLQ", MLQScheduler())
    ]
    
    results = {}
    
    print(f"\n{'Algorithm':<15} {'Avg Wait':<10} {'Avg Turn':<10} {'CPU Util':<10} {'Context SW':<10}")
    print("-" * 60)
    
    for name, scheduler in algorithms:
        # Create fresh process copies
        process_copies = [Process(p.pid, p.arrival_time, p.priority, 
                                 p.execution_profile.copy(), p.period, p.relative_deadline) 
                         for p in processes]
        
        simulator = CPUSchedulingSimulator(scheduler, max_time=100)
        simulator.add_processes(process_copies)
        
        result = simulator.run_simulation()
        results[name] = result
        
        print(f"{name:<15} {result['avg_waiting_time']:<10.2f} "
              f"{result['avg_turnaround_time']:<10.2f} "
              f"{result['cpu_utilization']:<10.1f} "
              f"{result['context_switches']:<10}")
    
    return results

def demo_realtime_scheduling():
    """Demonstrate real-time scheduling"""
    print("\n" + "=" * 60)
    print("REAL-TIME SCHEDULING DEMO")
    print("=" * 60)
    
    # Create real-time processes
    rt_processes = [
        Process(1, 0, 1, [3], 10, 10),    # Period=10, CPU=3, Util=0.3
        Process(2, 0, 2, [2], 15, 15),    # Period=15, CPU=2, Util=0.133
        Process(3, 0, 3, [1], 20, 20),    # Period=20, CPU=1, Util=0.05
    ]
    
    print(f"\nReal-Time Process Set:")
    print(f"{'PID':<4} {'CPU':<4} {'Period':<7} {'Deadline':<9} {'Utilization':<12}")
    print("-" * 40)
    total_util = 0
    for p in rt_processes:
        util = p.total_cpu_time / p.period
        total_util += util
        print(f"{p.pid:<4} {p.total_cpu_time:<4} {p.period:<7} {p.relative_deadline:<9} {util:<12.3f}")
    
    print(f"\nTotal Utilization: {total_util:.3f}")
    
    # Test schedulability
    rm_schedulable, rm_util, rm_bound = SchedulabilityTester.test_rm_schedulability(rt_processes)
    edf_schedulable, edf_util, edf_bound = SchedulabilityTester.test_edf_schedulability(rt_processes)
    
    print(f"\nSchedulability Tests:")
    print(f"Rate Monotonic: U={rm_util:.3f}, Bound={rm_bound:.3f}, {'PASS' if rm_schedulable else 'FAIL'}")
    print(f"EDF: U={edf_util:.3f}, Bound={edf_bound:.3f}, {'PASS' if edf_schedulable else 'FAIL'}")
    
    # Run RT algorithms
    rt_algorithms = [
        ("Rate Monotonic", RateMonotonicScheduler()),
        ("EDF", EDFScheduler())
    ]
    
    print(f"\n{'Algorithm':<15} {'Completed':<10} {'CPU Util':<10} {'Context SW':<10}")
    print("-" * 50)
    
    for name, scheduler in rt_algorithms:
        # Create fresh copies
        process_copies = [Process(p.pid, p.arrival_time, p.priority, 
                                 p.execution_profile.copy(), p.period, p.relative_deadline) 
                         for p in rt_processes]
        
        simulator = CPUSchedulingSimulator(scheduler, max_time=60)  # Run for 3 hyperperiods
        simulator.add_processes(process_copies)
        
        result = simulator.run_simulation()
        
        print(f"{name:<15} {result['completed_processes']:<10} "
              f"{result['cpu_utilization']:<10.1f} "
              f"{result['context_switches']:<10}")

def demo_process_generation():
    """Demonstrate process generation capabilities"""
    print("\n" + "=" * 60)
    print("PROCESS GENERATION DEMO")
    print("=" * 60)
    
    # Generate different types of processes
    print("\n1. Mixed Workload:")
    mixed_processes = ProcessGenerator.generate_random_processes(
        num_processes=5,
        max_arrival_time=8,
        rt_probability=0.4
    )
    
    for p in mixed_processes:
        rt_info = f" (RT: P={p.period}, D={p.relative_deadline})" if p.is_realtime else ""
        profile_str = ','.join(map(str, p.execution_profile))
        print(f"  P{p.pid}: Arrival={p.arrival_time}, Priority={p.priority}, "
              f"Profile=[{profile_str}]{rt_info}")
    
    print("\n2. CPU-Intensive Processes:")
    cpu_processes = ProcessGenerator.generate_cpu_intensive_processes(3)
    for p in cpu_processes:
        profile_str = ','.join(map(str, p.execution_profile))
        print(f"  P{p.pid}: Arrival={p.arrival_time}, CPU=[{profile_str}]")
    
    print("\n3. I/O-Intensive Processes:")
    io_processes = ProcessGenerator.generate_io_intensive_processes(3)
    for p in io_processes:
        profile_str = ','.join(map(str, p.execution_profile))
        print(f"  P{p.pid}: Arrival={p.arrival_time}, Profile=[{profile_str}]")

def demo_file_operations():
    """Demonstrate file I/O operations"""
    print("\n" + "=" * 60)
    print("FILE I/O DEMO")
    print("=" * 60)
    
    # Create sample data
    ProcessFileIO.create_sample_file("demo_processes.csv")
    print("Created sample process file: demo_processes.csv")
    
    # Load and display
    processes = ProcessFileIO.load_from_file("demo_processes.csv")
    print(f"Loaded {len(processes)} processes from file:")
    
    for p in processes:
        rt_info = f" RT(P={p.period},D={p.relative_deadline})" if p.is_realtime else ""
        profile_str = ','.join(map(str, p.execution_profile))
        print(f"  P{p.pid}: Arrival={p.arrival_time}, Priority={p.priority}, "
              f"Profile=[{profile_str}]{rt_info}")
    
    # Clean up
    os.remove("demo_processes.csv")
    print("Cleaned up demo file")

def main():
    """Run all demos"""
    try:
        demo_basic_algorithms()
        demo_realtime_scheduling()
        demo_process_generation()
        demo_file_operations()
        
        print("\n" + "=" * 60)
        print("DEMO COMPLETED SUCCESSFULLY!")
        print("=" * 60)
        print("\nTo run the GUI version:")
        print("  python3 main.py")
        print("\nTo run batch mode:")
        print("  python3 main.py --batch --input data/sample_processes.csv")
        print("=" * 60)
        
    except Exception as e:
        print(f"\nDemo failed with error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()