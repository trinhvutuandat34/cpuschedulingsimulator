import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading
from typing import List, Dict, Any
import os

from process import Process
from simulation.simulator import CPUSchedulingSimulator
from scheduler.fcfs import FCFSScheduler
from scheduler.srtf import SRTFScheduler
from scheduler.round_robin import RoundRobinScheduler
from scheduler.priority import PriorityScheduler
from scheduler.mlq import MLQScheduler
from scheduler.realtime import RateMonotonicScheduler, EDFScheduler, SchedulabilityTester
from utils.file_io import ProcessFileIO
from utils.process_generator import ProcessGenerator
from utils.gantt_chart import GanttChartGenerator
from utils.comparison_charts import ComparisonChartGenerator

class MainWindow:
    """
    Main GUI window for the CPU Scheduling Simulator.
    """
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("CPU Scheduling Simulator")
        self.root.geometry("1200x800")
        
        # Data
        self.processes = []
        self.results = {}
        
        # GUI Components
        self.setup_gui()
        
    def setup_gui(self):
        """Set up the main GUI components"""
        # Create main notebook for tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Create tabs
        self.create_input_tab()
        self.create_simulation_tab()
        self.create_results_tab()
        
    def create_input_tab(self):
        """Create the input/configuration tab"""
        input_frame = ttk.Frame(self.notebook)
        self.notebook.add(input_frame, text="Process Input")
        
        # Process input section
        process_frame = ttk.LabelFrame(input_frame, text="Process Configuration", padding=10)
        process_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # File operations
        file_frame = ttk.Frame(process_frame)
        file_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(file_frame, text="Load from File", command=self.load_from_file).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(file_frame, text="Save to File", command=self.save_to_file).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(file_frame, text="Generate Random", command=self.generate_random_processes).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(file_frame, text="Create Sample", command=self.create_sample_processes).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(file_frame, text="Clear All", command=self.clear_processes).pack(side=tk.LEFT, padx=(0, 5))
        
        # Process table
        table_frame = ttk.Frame(process_frame)
        table_frame.pack(fill=tk.BOTH, expand=True)
        
        # Treeview for process display
        columns = ('PID', 'Arrival', 'Priority', 'CPU Profile', 'Period', 'Deadline')
        self.process_tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=10)
        
        for col in columns:
            self.process_tree.heading(col, text=col)
            self.process_tree.column(col, width=100)
        
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.process_tree.yview)
        self.process_tree.configure(yscrollcommand=scrollbar.set)
        
        self.process_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Add/Edit process section
        edit_frame = ttk.LabelFrame(process_frame, text="Add/Edit Process", padding=10)
        edit_frame.pack(fill=tk.X, pady=(10, 0))
        
        # Input fields
        fields_frame = ttk.Frame(edit_frame)
        fields_frame.pack(fill=tk.X)
        
        # PID
        ttk.Label(fields_frame, text="PID:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        self.pid_var = tk.StringVar()
        ttk.Entry(fields_frame, textvariable=self.pid_var, width=10).grid(row=0, column=1, padx=(0, 10))
        
        # Arrival Time
        ttk.Label(fields_frame, text="Arrival:").grid(row=0, column=2, sticky=tk.W, padx=(0, 5))
        self.arrival_var = tk.StringVar()
        ttk.Entry(fields_frame, textvariable=self.arrival_var, width=10).grid(row=0, column=3, padx=(0, 10))
        
        # Priority
        ttk.Label(fields_frame, text="Priority:").grid(row=0, column=4, sticky=tk.W, padx=(0, 5))
        self.priority_var = tk.StringVar()
        ttk.Entry(fields_frame, textvariable=self.priority_var, width=10).grid(row=0, column=5, padx=(0, 10))
        
        # CPU Profile
        ttk.Label(fields_frame, text="CPU Profile:").grid(row=1, column=0, sticky=tk.W, padx=(0, 5), pady=(5, 0))
        self.profile_var = tk.StringVar()
        ttk.Entry(fields_frame, textvariable=self.profile_var, width=30).grid(row=1, column=1, columnspan=3, sticky=tk.W, pady=(5, 0))
        
        # Period
        ttk.Label(fields_frame, text="Period:").grid(row=1, column=4, sticky=tk.W, padx=(0, 5), pady=(5, 0))
        self.period_var = tk.StringVar()
        ttk.Entry(fields_frame, textvariable=self.period_var, width=10).grid(row=1, column=5, pady=(5, 0))
        
        # Deadline
        ttk.Label(fields_frame, text="Deadline:").grid(row=2, column=0, sticky=tk.W, padx=(0, 5), pady=(5, 0))
        self.deadline_var = tk.StringVar()
        ttk.Entry(fields_frame, textvariable=self.deadline_var, width=10).grid(row=2, column=1, pady=(5, 0))
        
        # Buttons
        button_frame = ttk.Frame(edit_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(button_frame, text="Add Process", command=self.add_process).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(button_frame, text="Update Process", command=self.update_process).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(button_frame, text="Delete Process", command=self.delete_process).pack(side=tk.LEFT, padx=(0, 5))
        
        # Bind selection event
        self.process_tree.bind('<<TreeviewSelect>>', self.on_process_select)
        
    def create_simulation_tab(self):
        """Create the simulation configuration and control tab"""
        sim_frame = ttk.Frame(self.notebook)
        self.notebook.add(sim_frame, text="Simulation")
        
        # Algorithm selection
        algo_frame = ttk.LabelFrame(sim_frame, text="Algorithm Selection", padding=10)
        algo_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Checkboxes for algorithms
        self.algorithm_vars = {}
        algorithms = [
            ('FCFS', 'First-Come, First-Served'),
            ('SRTF', 'Shortest Remaining Time First'),
            ('RR', 'Round Robin'),
            ('PRIORITY', 'Priority Scheduling'),
            ('PRIORITY_AGING', 'Priority with Aging'),
            ('MLQ', 'Multi-Level Queue'),
            ('RM', 'Rate Monotonic'),
            ('EDF', 'Earliest Deadline First')
        ]
        
        for i, (key, name) in enumerate(algorithms):
            var = tk.BooleanVar()
            self.algorithm_vars[key] = var
            ttk.Checkbutton(algo_frame, text=name, variable=var).grid(
                row=i//2, column=i%2, sticky=tk.W, padx=10, pady=2
            )
        
        # Simulation parameters
        param_frame = ttk.LabelFrame(sim_frame, text="Simulation Parameters", padding=10)
        param_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Quantum for RR
        ttk.Label(param_frame, text="RR Quantum:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        self.quantum_var = tk.StringVar(value="4")
        ttk.Entry(param_frame, textvariable=self.quantum_var, width=10).grid(row=0, column=1, padx=(0, 20))
        
        # Max simulation time
        ttk.Label(param_frame, text="Max Time:").grid(row=0, column=2, sticky=tk.W, padx=(0, 5))
        self.max_time_var = tk.StringVar(value="200")
        ttk.Entry(param_frame, textvariable=self.max_time_var, width=10).grid(row=0, column=3)
        
        # Control buttons
        control_frame = ttk.Frame(sim_frame)
        control_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(control_frame, text="Run Simulation", command=self.run_simulation, 
                  style='Accent.TButton').pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(control_frame, text="Test Schedulability", command=self.test_schedulability).pack(side=tk.LEFT, padx=(0, 10))
        
        # Progress bar
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(control_frame, variable=self.progress_var, mode='indeterminate')
        self.progress_bar.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(10, 0))
        
        # Log display
        log_frame = ttk.LabelFrame(sim_frame, text="Simulation Log", padding=10)
        log_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.log_text = tk.Text(log_frame, height=15, wrap=tk.WORD)
        log_scrollbar = ttk.Scrollbar(log_frame, orient=tk.VERTICAL, command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=log_scrollbar.set)
        
        self.log_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        log_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
    def create_results_tab(self):
        """Create the results display tab"""
        results_frame = ttk.Frame(self.notebook)
        self.notebook.add(results_frame, text="Results")
        
        # Results table
        table_frame = ttk.LabelFrame(results_frame, text="Performance Metrics", padding=10)
        table_frame.pack(fill=tk.X, padx=10, pady=5)
        
        columns = ('Algorithm', 'Avg Wait', 'Avg Turnaround', 'CPU Util %', 'Context SW')
        self.results_tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=8)
        
        for col in columns:
            self.results_tree.heading(col, text=col)
            self.results_tree.column(col, width=120)
        
        results_scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.results_tree.yview)
        self.results_tree.configure(yscrollcommand=results_scrollbar.set)
        
        self.results_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        results_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Chart buttons
        chart_frame = ttk.Frame(results_frame)
        chart_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Button(chart_frame, text="Show Gantt Charts", command=self.show_gantt_charts).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(chart_frame, text="Performance Comparison", command=self.show_performance_charts).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(chart_frame, text="Export Results", command=self.export_results).pack(side=tk.LEFT, padx=(0, 5))
        
        # Detailed results display
        detail_frame = ttk.LabelFrame(results_frame, text="Detailed Results", padding=10)
        detail_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.detail_text = tk.Text(detail_frame, wrap=tk.WORD)
        detail_scrollbar = ttk.Scrollbar(detail_frame, orient=tk.VERTICAL, command=self.detail_text.yview)
        self.detail_text.configure(yscrollcommand=detail_scrollbar.set)
        
        self.detail_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        detail_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Bind results selection
        self.results_tree.bind('<<TreeviewSelect>>', self.on_result_select)
    
    def load_from_file(self):
        """Load processes from file"""
        filename = filedialog.askopenfilename(
            title="Load Process File",
            filetypes=[("CSV files", "*.csv"), ("Text files", "*.txt"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                self.processes = ProcessFileIO.load_from_file(filename)
                self.update_process_display()
                self.log(f"Loaded {len(self.processes)} processes from {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load file: {e}")
    
    def save_to_file(self):
        """Save processes to file"""
        if not self.processes:
            messagebox.showwarning("Warning", "No processes to save")
            return
            
        filename = filedialog.asksaveasfilename(
            title="Save Process File",
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("Text files", "*.txt"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                ProcessFileIO.save_to_file(self.processes, filename)
                self.log(f"Saved {len(self.processes)} processes to {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save file: {e}")
    
    def generate_random_processes(self):
        """Generate random processes"""
        dialog = RandomProcessDialog(self.root)
        if dialog.result:
            self.processes = dialog.result
            self.update_process_display()
            self.log(f"Generated {len(self.processes)} random processes")
    
    def create_sample_processes(self):
        """Create sample processes for testing"""
        self.processes = [
            Process(1, 0, 3, [15], 0, 0),
            Process(2, 2, 2, [3, 10, 4, 12, 5], 0, 0),
            Process(3, 5, 1, [8], 0, 0),
            Process(4, 1, 5, [25], 0, 0),
            Process(5, 0, 0, [4], 10, 10),
            Process(6, 0, 0, [7], 25, 25),
            Process(7, 8, 4, [6, 8, 6], 0, 0)
        ]
        self.update_process_display()
        self.log("Created sample processes")
    
    def clear_processes(self):
        """Clear all processes"""
        self.processes = []
        self.update_process_display()
        self.log("Cleared all processes")
    
    def add_process(self):
        """Add a new process"""
        try:
            pid = int(self.pid_var.get())
            arrival = int(self.arrival_var.get())
            priority = int(self.priority_var.get())
            profile = [int(x.strip()) for x in self.profile_var.get().split(',')]
            period = int(self.period_var.get()) if self.period_var.get() else 0
            deadline = int(self.deadline_var.get()) if self.deadline_var.get() else 0
            
            # Check if PID already exists
            if any(p.pid == pid for p in self.processes):
                messagebox.showerror("Error", f"Process with PID {pid} already exists")
                return
            
            process = Process(pid, arrival, priority, profile, period, deadline)
            self.processes.append(process)
            self.update_process_display()
            self.clear_input_fields()
            self.log(f"Added process P{pid}")
            
        except ValueError as e:
            messagebox.showerror("Error", f"Invalid input: {e}")
    
    def update_process(self):
        """Update selected process"""
        selection = self.process_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a process to update")
            return
        
        try:
            pid = int(self.pid_var.get())
            arrival = int(self.arrival_var.get())
            priority = int(self.priority_var.get())
            profile = [int(x.strip()) for x in self.profile_var.get().split(',')]
            period = int(self.period_var.get()) if self.period_var.get() else 0
            deadline = int(self.deadline_var.get()) if self.deadline_var.get() else 0
            
            # Find and update process
            for process in self.processes:
                if process.pid == pid:
                    process.arrival_time = arrival
                    process.priority = priority
                    process.original_priority = priority
                    process.execution_profile = profile
                    process.period = period
                    process.relative_deadline = deadline
                    process.is_realtime = period > 0
                    break
            
            self.update_process_display()
            self.clear_input_fields()
            self.log(f"Updated process P{pid}")
            
        except ValueError as e:
            messagebox.showerror("Error", f"Invalid input: {e}")
    
    def delete_process(self):
        """Delete selected process"""
        selection = self.process_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a process to delete")
            return
        
        item = selection[0]
        pid = int(self.process_tree.item(item)['values'][0])
        
        self.processes = [p for p in self.processes if p.pid != pid]
        self.update_process_display()
        self.clear_input_fields()
        self.log(f"Deleted process P{pid}")
    
    def on_process_select(self, event):
        """Handle process selection"""
        selection = self.process_tree.selection()
        if selection:
            item = selection[0]
            values = self.process_tree.item(item)['values']
            
            self.pid_var.set(values[0])
            self.arrival_var.set(values[1])
            self.priority_var.set(values[2])
            self.profile_var.set(values[3])
            self.period_var.set(values[4])
            self.deadline_var.set(values[5])
    
    def clear_input_fields(self):
        """Clear all input fields"""
        self.pid_var.set("")
        self.arrival_var.set("")
        self.priority_var.set("")
        self.profile_var.set("")
        self.period_var.set("")
        self.deadline_var.set("")
    
    def update_process_display(self):
        """Update the process display table"""
        # Clear existing items
        for item in self.process_tree.get_children():
            self.process_tree.delete(item)
        
        # Add processes
        for process in sorted(self.processes, key=lambda p: p.pid):
            profile_str = ','.join(map(str, process.execution_profile))
            self.process_tree.insert('', 'end', values=(
                process.pid,
                process.arrival_time,
                process.priority,
                profile_str,
                process.period,
                process.relative_deadline
            ))
    
    def test_schedulability(self):
        """Test schedulability for real-time algorithms"""
        if not self.processes:
            messagebox.showwarning("Warning", "No processes to test")
            return
        
        rt_processes = [p for p in self.processes if p.is_realtime]
        if not rt_processes:
            messagebox.showinfo("Info", "No real-time processes found")
            return
        
        # Test RM
        rm_schedulable, rm_util, rm_bound = SchedulabilityTester.test_rm_schedulability(self.processes)
        
        # Test EDF
        edf_schedulable, edf_util, edf_bound = SchedulabilityTester.test_edf_schedulability(self.processes)
        
        message = f"Schedulability Test Results:\n\n"
        message += f"Rate Monotonic (RM):\n"
        message += f"  Utilization: {rm_util:.3f}\n"
        message += f"  Bound: {rm_bound:.3f}\n"
        message += f"  Result: {'SCHEDULABLE' if rm_schedulable else 'NOT SCHEDULABLE'}\n\n"
        message += f"Earliest Deadline First (EDF):\n"
        message += f"  Utilization: {edf_util:.3f}\n"
        message += f"  Bound: {edf_bound:.3f}\n"
        message += f"  Result: {'SCHEDULABLE' if edf_schedulable else 'NOT SCHEDULABLE'}\n"
        
        messagebox.showinfo("Schedulability Test", message)
        self.log("Performed schedulability test")
    
    def run_simulation(self):
        """Run the simulation"""
        if not self.processes:
            messagebox.showwarning("Warning", "No processes to simulate")
            return
        
        # Get selected algorithms
        selected_algorithms = [alg for alg, var in self.algorithm_vars.items() if var.get()]
        
        if not selected_algorithms:
            messagebox.showwarning("Warning", "Please select at least one algorithm")
            return
        
        # Start simulation in separate thread
        self.progress_bar.start()
        thread = threading.Thread(target=self._run_simulation_thread, args=(selected_algorithms,))
        thread.daemon = True
        thread.start()
    
    def _run_simulation_thread(self, algorithms):
        """Run simulation in separate thread"""
        try:
            self.results = {}
            
            for algorithm in algorithms:
                self.log(f"Running {algorithm}...")
                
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
                
                # Run simulation
                max_time = int(self.max_time_var.get())
                simulator = CPUSchedulingSimulator(scheduler, max_time)
                simulator.add_processes(process_copies)
                
                results = simulator.run_simulation()
                self.results[algorithm] = results
                
                self.log(f"Completed {algorithm}: "
                        f"Avg Wait: {results['avg_waiting_time']:.2f}, "
                        f"CPU Util: {results['cpu_utilization']:.1f}%")
            
            # Update GUI in main thread
            self.root.after(0, self._update_results_display)
            
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Error", f"Simulation failed: {e}"))
        finally:
            self.root.after(0, self.progress_bar.stop)
    
    def create_scheduler(self, algorithm):
        """Create scheduler instance"""
        if algorithm == "FCFS":
            return FCFSScheduler()
        elif algorithm == "SRTF":
            return SRTFScheduler()
        elif algorithm == "RR":
            quantum = int(self.quantum_var.get())
            return RoundRobinScheduler(quantum)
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
    
    def _update_results_display(self):
        """Update results display"""
        # Clear existing results
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
        
        # Add results
        for algorithm, results in self.results.items():
            self.results_tree.insert('', 'end', values=(
                algorithm,
                f"{results['avg_waiting_time']:.2f}",
                f"{results['avg_turnaround_time']:.2f}",
                f"{results['cpu_utilization']:.1f}",
                results['context_switches']
            ))
        
        self.log("Simulation completed successfully")
    
    def on_result_select(self, event):
        """Handle result selection"""
        selection = self.results_tree.selection()
        if selection and self.results:
            item = selection[0]
            algorithm = self.results_tree.item(item)['values'][0]
            
            if algorithm in self.results:
                results = self.results[algorithm]
                
                # Display detailed results
                self.detail_text.delete(1.0, tk.END)
                
                detail = f"Algorithm: {results['algorithm']}\n"
                detail += "=" * 50 + "\n\n"
                detail += f"Performance Metrics:\n"
                detail += f"  Average Waiting Time: {results['avg_waiting_time']:.2f}\n"
                detail += f"  Average Turnaround Time: {results['avg_turnaround_time']:.2f}\n"
                detail += f"  Average Response Time: {results['avg_response_time']:.2f}\n"
                detail += f"  CPU Utilization: {results['cpu_utilization']:.2f}%\n"
                detail += f"  Context Switches: {results['context_switches']}\n"
                detail += f"  Completed Processes: {results['completed_processes']}/{results['total_processes']}\n"
                detail += f"  Simulation Time: {results['simulation_time']}\n\n"
                
                detail += "Event Log (last 20 events):\n"
                detail += "-" * 30 + "\n"
                for event in results['events'][-20:]:
                    detail += str(event) + "\n"
                
                self.detail_text.insert(1.0, detail)
    
    def show_gantt_charts(self):
        """Show Gantt charts for all algorithms"""
        if not self.results:
            messagebox.showwarning("Warning", "No results to display")
            return
        
        try:
            # Create individual Gantt charts
            for algorithm, results in self.results.items():
                filename = f"gantt_{algorithm.lower()}.png"
                GanttChartGenerator.generate_chart(
                    results['gantt_chart'],
                    f"Gantt Chart - {algorithm}",
                    filename
                )
            
            # Create comparison chart
            if len(self.results) > 1:
                GanttChartGenerator.generate_multi_algorithm_chart(
                    self.results,
                    "CPU Scheduling Algorithms Comparison",
                    "gantt_comparison.png"
                )
            
            self.log("Gantt charts generated")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate Gantt charts: {e}")
    
    def show_performance_charts(self):
        """Show performance comparison charts"""
        if not self.results:
            messagebox.showwarning("Warning", "No results to display")
            return
        
        try:
            ComparisonChartGenerator.generate_performance_comparison(
                self.results,
                "performance_comparison.png"
            )
            
            if len(self.results) > 1:
                ComparisonChartGenerator.generate_radar_chart(
                    self.results,
                    "performance_radar.png"
                )
            
            self.log("Performance charts generated")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate performance charts: {e}")
    
    def export_results(self):
        """Export results to files"""
        if not self.results:
            messagebox.showwarning("Warning", "No results to export")
            return
        
        directory = filedialog.askdirectory(title="Select Export Directory")
        if directory:
            try:
                from simulation.batch_runner import BatchRunner
                
                # Create a temporary batch runner for export functionality
                batch_runner = BatchRunner("", [], directory)
                batch_runner.results = self.results
                
                # Generate reports
                for algorithm, results in self.results.items():
                    batch_runner.save_algorithm_results(algorithm, results)
                
                batch_runner.generate_comparison_report()
                
                self.log(f"Results exported to {directory}")
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export results: {e}")
    
    def log(self, message):
        """Add message to log"""
        self.log_text.insert(tk.END, f"{message}\n")
        self.log_text.see(tk.END)
        self.root.update_idletasks()
    
    def run(self):
        """Start the GUI"""
        self.root.mainloop()


class RandomProcessDialog:
    """Dialog for generating random processes"""
    
    def __init__(self, parent):
        self.result = None
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Generate Random Processes")
        self.dialog.geometry("400x300")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.setup_dialog()
        
        # Center the dialog
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (self.dialog.winfo_width() // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (self.dialog.winfo_height() // 2)
        self.dialog.geometry(f"+{x}+{y}")
        
        self.dialog.wait_window()
    
    def setup_dialog(self):
        """Setup dialog components"""
        main_frame = ttk.Frame(self.dialog, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Number of processes
        ttk.Label(main_frame, text="Number of processes:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.num_processes_var = tk.StringVar(value="5")
        ttk.Entry(main_frame, textvariable=self.num_processes_var, width=10).grid(row=0, column=1, sticky=tk.W)
        
        # Max arrival time
        ttk.Label(main_frame, text="Max arrival time:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.max_arrival_var = tk.StringVar(value="10")
        ttk.Entry(main_frame, textvariable=self.max_arrival_var, width=10).grid(row=1, column=1, sticky=tk.W)
        
        # RT probability
        ttk.Label(main_frame, text="RT process probability:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.rt_prob_var = tk.StringVar(value="0.2")
        ttk.Entry(main_frame, textvariable=self.rt_prob_var, width=10).grid(row=2, column=1, sticky=tk.W)
        
        # Process type selection
        ttk.Label(main_frame, text="Process type:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.process_type_var = tk.StringVar(value="mixed")
        type_frame = ttk.Frame(main_frame)
        type_frame.grid(row=3, column=1, sticky=tk.W)
        
        ttk.Radiobutton(type_frame, text="Mixed", variable=self.process_type_var, value="mixed").pack(anchor=tk.W)
        ttk.Radiobutton(type_frame, text="CPU Intensive", variable=self.process_type_var, value="cpu").pack(anchor=tk.W)
        ttk.Radiobutton(type_frame, text="I/O Intensive", variable=self.process_type_var, value="io").pack(anchor=tk.W)
        ttk.Radiobutton(type_frame, text="Real-time", variable=self.process_type_var, value="rt").pack(anchor=tk.W)
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=4, column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="Generate", command=self.generate).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="Cancel", command=self.cancel).pack(side=tk.LEFT)
    
    def generate(self):
        """Generate random processes"""
        try:
            num_processes = int(self.num_processes_var.get())
            max_arrival = int(self.max_arrival_var.get())
            rt_prob = float(self.rt_prob_var.get())
            process_type = self.process_type_var.get()
            
            if process_type == "mixed":
                self.result = ProcessGenerator.generate_random_processes(
                    num_processes=num_processes,
                    max_arrival_time=max_arrival,
                    rt_probability=rt_prob
                )
            elif process_type == "cpu":
                self.result = ProcessGenerator.generate_cpu_intensive_processes(num_processes)
            elif process_type == "io":
                self.result = ProcessGenerator.generate_io_intensive_processes(num_processes)
            elif process_type == "rt":
                self.result = ProcessGenerator.generate_realtime_processes(num_processes)
            
            self.dialog.destroy()
            
        except ValueError as e:
            messagebox.showerror("Error", f"Invalid input: {e}")
    
    def cancel(self):
        """Cancel dialog"""
        self.dialog.destroy()