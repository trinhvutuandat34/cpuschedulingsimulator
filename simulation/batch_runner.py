"""
Batch runner for running multiple scheduling algorithms on the same process set.
"""

import os
import json
from typing import List, Dict, Any
from process import Process
from simulation.simulator import CPUSchedulingSimulator
from scheduler.fcfs import FCFSScheduler
from scheduler.srtf import SRTFScheduler
from scheduler.round_robin import RoundRobinScheduler
from scheduler.priority import PriorityScheduler
from scheduler.mlq import MLQScheduler
from scheduler.realtime import RateMonotonicScheduler, EDFScheduler, SchedulabilityTester
from utils.file_io import ProcessFileIO
from utils.gantt_chart import GanttChartGenerator

class BatchRunner:
    """
    Runs multiple scheduling algorithms on the same process set for comparison.
    """
    
    def __init__(self, input_file: str, algorithms: List[str], output_dir: str = "results"):
        self.input_file = input_file
        self.algorithms = algorithms
        self.output_dir = output_dir
        self.processes = []
        self.results = {}
        
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)
        
        # Load processes
        self.load_processes()
    
    def load_processes(self):
        """Load processes from input file"""
        try:
            self.processes = ProcessFileIO.load_from_file(self.input_file)
            print(f"Loaded {len(self.processes)} processes from {self.input_file}")
        except Exception as e:
            print(f"Error loading processes: {e}")
            return
    
    def create_scheduler(self, algorithm: str):
        """Create scheduler instance based on algorithm name"""
        algorithm = algorithm.upper()
        
        if algorithm == "FCFS":
            return FCFSScheduler()
        elif algorithm == "SRTF" or algorithm == "SJF":
            return SRTFScheduler()
        elif algorithm == "RR":
            return RoundRobinScheduler(quantum=4)
        elif algorithm == "PRIORITY":
            return PriorityScheduler(preemptive=True, aging_enabled=False)
        elif algorithm == "PRIORITY_AGING":
            return PriorityScheduler(preemptive=True, aging_enabled=True)
        elif algorithm == "MLQ":
            return MLQScheduler()
        elif algorithm == "RM":
            return RateMonotonicScheduler()
        elif algorithm == "EDF":
            return EDFScheduler()
        else:
            raise ValueError(f"Unknown algorithm: {algorithm}")
    
    def run_algorithm(self, algorithm: str) -> Dict[str, Any]:
        """Run a single algorithm and return results"""
        print(f"\nRunning {algorithm}...")
        
        # Create fresh process copies
        process_copies = [Process(
            pid=p.pid,
            arrival_time=p.arrival_time,
            priority=p.priority,
            execution_profile=p.execution_profile.copy(),
            period=p.period,
            deadline=p.relative_deadline
        ) for p in self.processes]
        
        # Create scheduler
        scheduler = self.create_scheduler(algorithm)
        
        # Test schedulability for RT algorithms
        if algorithm in ["RM", "EDF"]:
            self.test_schedulability(algorithm, process_copies)
        
        # Run simulation
        simulator = CPUSchedulingSimulator(scheduler, max_time=200)
        simulator.add_processes(process_copies)
        
        results = simulator.run_simulation()
        
        print(f"Completed {algorithm}: "
              f"Avg Wait: {results['avg_waiting_time']:.2f}, "
              f"CPU Util: {results['cpu_utilization']:.1f}%, "
              f"Context Switches: {results['context_switches']}")
        
        return results
    
    def test_schedulability(self, algorithm: str, processes: List[Process]):
        """Test and report schedulability for RT algorithms"""
        if algorithm == "RM":
            schedulable, util, bound = SchedulabilityTester.test_rm_schedulability(processes)
            print(f"RM Schedulability Test: U={util:.3f}, Bound={bound:.3f}, "
                  f"{'PASS' if schedulable else 'FAIL'}")
        elif algorithm == "EDF":
            schedulable, util, bound = SchedulabilityTester.test_edf_schedulability(processes)
            print(f"EDF Schedulability Test: U={util:.3f}, Bound={bound:.3f}, "
                  f"{'PASS' if schedulable else 'FAIL'}")
    
    def run(self):
        """Run all algorithms and generate reports"""
        if not self.processes:
            print("No processes to simulate")
            return
        
        print(f"Starting batch simulation with {len(self.algorithms)} algorithms")
        
        # Run each algorithm
        for algorithm in self.algorithms:
            try:
                results = self.run_algorithm(algorithm)
                self.results[algorithm] = results
                
                # Save individual results
                self.save_algorithm_results(algorithm, results)
                
            except Exception as e:
                print(f"Error running {algorithm}: {e}")
                continue
        
        # Generate comparison report
        self.generate_comparison_report()
        
        print(f"\nBatch simulation completed. Results saved to {self.output_dir}/")
    
    def save_algorithm_results(self, algorithm: str, results: Dict[str, Any]):
        """Save results for a single algorithm"""
        # Save detailed log
        log_file = os.path.join(self.output_dir, f"log_{algorithm.lower()}.txt")
        with open(log_file, 'w') as f:
            f.write(f"Simulation Log - {algorithm}\n")
            f.write("=" * 50 + "\n\n")
            
            for event in results['events']:
                f.write(str(event) + "\n")
            
            f.write("\n" + "=" * 50 + "\n")
            f.write("STATISTICS\n")
            f.write("=" * 50 + "\n")
            f.write(f"Algorithm: {results['algorithm']}\n")
            f.write(f"Average Waiting Time: {results['avg_waiting_time']:.2f}\n")
            f.write(f"Average Turnaround Time: {results['avg_turnaround_time']:.2f}\n")
            f.write(f"Average Response Time: {results['avg_response_time']:.2f}\n")
            f.write(f"CPU Utilization: {results['cpu_utilization']:.2f}%\n")
            f.write(f"Context Switches: {results['context_switches']}\n")
            f.write(f"Completed Processes: {results['completed_processes']}/{results['total_processes']}\n")
        
        # Generate Gantt chart
        gantt_file = os.path.join(self.output_dir, f"gantt_{algorithm.lower()}.png")
        GanttChartGenerator.generate_chart(
            results['gantt_chart'], 
            f"Gantt Chart - {algorithm}",
            gantt_file
        )
        
        # Save JSON results
        json_file = os.path.join(self.output_dir, f"results_{algorithm.lower()}.json")
        # Remove non-serializable objects
        json_results = {k: v for k, v in results.items() 
                       if k not in ['events', 'processes', 'gantt_chart']}
        
        with open(json_file, 'w') as f:
            json.dump(json_results, f, indent=2)
    
    def generate_comparison_report(self):
        """Generate comparison report across all algorithms"""
        if not self.results:
            return
        
        # Create comparison table
        report_file = os.path.join(self.output_dir, "comparison_report.txt")
        
        with open(report_file, 'w') as f:
            f.write("CPU SCHEDULING ALGORITHMS COMPARISON REPORT\n")
            f.write("=" * 60 + "\n\n")
            
            f.write("INPUT PROCESSES:\n")
            f.write("-" * 30 + "\n")
            for process in self.processes:
                f.write(f"P{process.pid}: Arrival={process.arrival_time}, "
                       f"Priority={process.priority}, "
                       f"CPU_Profile={process.execution_profile}")
                if process.is_realtime:
                    f.write(f", Period={process.period}, Deadline={process.relative_deadline}")
                f.write("\n")
            
            f.write("\n" + "=" * 60 + "\n")
            f.write("PERFORMANCE COMPARISON\n")
            f.write("=" * 60 + "\n\n")
            
            # Table header
            f.write(f"{'Algorithm':<15} {'Avg Wait':<10} {'Avg Turn':<10} {'CPU Util':<10} {'Context SW':<10}\n")
            f.write("-" * 60 + "\n")
            
            # Table data
            for algorithm, results in self.results.items():
                f.write(f"{algorithm:<15} "
                       f"{results['avg_waiting_time']:<10.2f} "
                       f"{results['avg_turnaround_time']:<10.2f} "
                       f"{results['cpu_utilization']:<10.1f} "
                       f"{results['context_switches']:<10}\n")
            
            f.write("\n" + "=" * 60 + "\n")
            f.write("ANALYSIS\n")
            f.write("=" * 60 + "\n\n")
            
            # Find best performers
            if self.results:
                best_wait = min(self.results.items(), key=lambda x: x[1]['avg_waiting_time'])
                best_turnaround = min(self.results.items(), key=lambda x: x[1]['avg_turnaround_time'])
                best_cpu_util = max(self.results.items(), key=lambda x: x[1]['cpu_utilization'])
                least_context_sw = min(self.results.items(), key=lambda x: x[1]['context_switches'])
                
                f.write(f"Best Average Waiting Time: {best_wait[0]} ({best_wait[1]['avg_waiting_time']:.2f})\n")
                f.write(f"Best Average Turnaround Time: {best_turnaround[0]} ({best_turnaround[1]['avg_turnaround_time']:.2f})\n")
                f.write(f"Best CPU Utilization: {best_cpu_util[0]} ({best_cpu_util[1]['cpu_utilization']:.1f}%)\n")
                f.write(f"Fewest Context Switches: {least_context_sw[0]} ({least_context_sw[1]['context_switches']})\n")
        
        print(f"Comparison report saved to {report_file}")
        
        # Generate comparison charts
        self.generate_comparison_charts()
    
    def generate_comparison_charts(self):
        """Generate comparison charts"""
        try:
            from utils.comparison_charts import ComparisonChartGenerator
            
            chart_file = os.path.join(self.output_dir, "performance_comparison.png")
            ComparisonChartGenerator.generate_performance_comparison(
                self.results, chart_file
            )
            
            print(f"Performance comparison chart saved to {chart_file}")
            
        except ImportError:
            print("Matplotlib not available for comparison charts")
        except Exception as e:
            print(f"Error generating comparison charts: {e}")