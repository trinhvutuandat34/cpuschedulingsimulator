"""
File I/O utilities for loading and saving process data.
"""

import csv
import os
from typing import List, Dict, Any
from process import Process

class ProcessFileIO:
    """
    Handles loading and saving process data from/to files.
    
    File format: PID,ArrivalTime,Priority,"CPU1,IO1,CPU2,...",Period,Deadline
    Example: 1,0,3,"15",0,0
    """
    
    @staticmethod
    def load_from_file(filename: str) -> List[Process]:
        """
        Load processes from a CSV file.
        
        Args:
            filename: Path to the input file
            
        Returns:
            List of Process objects
        """
        processes = []
        
        try:
            with open(filename, 'r') as file:
                # Try to detect if it's CSV or custom format
                content = file.read().strip()
                file.seek(0)
                
                if ',' in content:
                    # CSV format
                    reader = csv.reader(file)
                    for line_num, row in enumerate(reader, 1):
                        try:
                            if len(row) < 4:
                                continue
                            
                            # Skip header row
                            if row[0].lower() == 'pid' or not row[0].isdigit():
                                continue
                                
                            pid = int(row[0])
                            arrival_time = int(row[1])
                            priority = int(row[2])
                            
                            # Parse execution profile
                            profile_str = row[3].strip('"')
                            execution_profile = [int(x.strip()) for x in profile_str.split(',')]
                            
                            # Parse RT parameters
                            period = int(row[4]) if len(row) > 4 and row[4] else 0
                            deadline = int(row[5]) if len(row) > 5 and row[5] else 0
                            
                            process = Process(pid, arrival_time, priority, execution_profile, period, deadline)
                            processes.append(process)
                            
                        except (ValueError, IndexError) as e:
                            print(f"Warning: Skipping invalid line {line_num}: {row} ({e})")
                            continue
                else:
                    # Simple space-separated format
                    for line_num, line in enumerate(file, 1):
                        line = line.strip()
                        if not line or line.startswith('#'):
                            continue
                            
                        try:
                            parts = line.split()
                            if len(parts) < 4:
                                continue
                                
                            pid = int(parts[0])
                            arrival_time = int(parts[1])
                            priority = int(parts[2])
                            execution_profile = [int(x) for x in parts[3].split(',')]
                            period = int(parts[4]) if len(parts) > 4 else 0
                            deadline = int(parts[5]) if len(parts) > 5 else 0
                            
                            process = Process(pid, arrival_time, priority, execution_profile, period, deadline)
                            processes.append(process)
                            
                        except (ValueError, IndexError) as e:
                            print(f"Warning: Skipping invalid line {line_num}: {line} ({e})")
                            continue
                            
        except FileNotFoundError:
            raise FileNotFoundError(f"Input file not found: {filename}")
        except Exception as e:
            raise Exception(f"Error reading file {filename}: {e}")
        
        if not processes:
            raise ValueError(f"No valid processes found in {filename}")
            
        return processes
    
    @staticmethod
    def save_to_file(processes: List[Process], filename: str):
        """
        Save processes to a CSV file.
        
        Args:
            processes: List of Process objects to save
            filename: Output file path
        """
        try:
            with open(filename, 'w', newline='') as file:
                writer = csv.writer(file)
                
                # Write header
                writer.writerow(['PID', 'ArrivalTime', 'Priority', 'ExecutionProfile', 'Period', 'Deadline'])
                
                # Write process data
                for process in processes:
                    profile_str = ','.join(map(str, process.execution_profile))
                    writer.writerow([
                        process.pid,
                        process.arrival_time,
                        process.priority,
                        f'"{profile_str}"',
                        process.period,
                        process.relative_deadline
                    ])
                    
        except Exception as e:
            raise Exception(f"Error writing to file {filename}: {e}")
    
    @staticmethod
    def create_sample_file(filename: str = "sample_processes.csv"):
        """
        Create a sample process file for testing.
        
        Args:
            filename: Output filename
        """
        sample_processes = [
            Process(1, 0, 3, [15], 0, 0),                    # P1: CPU-bound
            Process(2, 2, 2, [3, 10, 4, 12, 5], 0, 0),       # P2: I/O intensive
            Process(3, 5, 1, [8], 0, 0),                     # P3: High priority, short
            Process(4, 1, 5, [25], 0, 0),                    # P4: Low priority, long
            Process(5, 0, 0, [4], 10, 10),                   # P5: Real-time periodic
        ]
        
        ProcessFileIO.save_to_file(sample_processes, filename)
        print(f"Sample process file created: {filename}")


class ResultsFileIO:
    """
    Handles saving simulation results to files.
    """
    
    @staticmethod
    def save_statistics(results: Dict[str, Any], filename: str):
        """
        Save simulation statistics to a file.
        
        Args:
            results: Simulation results dictionary
            filename: Output filename
        """
        try:
            with open(filename, 'w') as file:
                file.write(f"Algorithm: {results['algorithm']}\n")
                file.write("=" * 50 + "\n")
                file.write(f"Average Waiting Time: {results['avg_waiting_time']:.2f}\n")
                file.write(f"Average Turnaround Time: {results['avg_turnaround_time']:.2f}\n")
                file.write(f"Average Response Time: {results['avg_response_time']:.2f}\n")
                file.write(f"CPU Utilization: {results['cpu_utilization']:.2f}%\n")
                file.write(f"Context Switches: {results['context_switches']}\n")
                file.write(f"Completed Processes: {results['completed_processes']}\n")
                file.write(f"Total Processes: {results['total_processes']}\n")
                file.write(f"Simulation Time: {results['simulation_time']}\n")
                
        except Exception as e:
            raise Exception(f"Error writing statistics to {filename}: {e}")
    
    @staticmethod
    def save_gantt_data(gantt_chart: List[Dict], filename: str):
        """
        Save Gantt chart data to CSV file.
        
        Args:
            gantt_chart: List of Gantt chart entries
            filename: Output filename
        """
        try:
            with open(filename, 'w', newline='') as file:
                writer = csv.writer(file)
                writer.writerow(['StartTime', 'EndTime', 'ProcessID'])
                
                for entry in gantt_chart:
                    writer.writerow([
                        entry['start_time'],
                        entry['end_time'],
                        entry['process_id']
                    ])
                    
        except Exception as e:
            raise Exception(f"Error writing Gantt data to {filename}: {e}")
    
    @staticmethod
    def save_event_log(events: List, filename: str):
        """
        Save event log to file.
        
        Args:
            events: List of simulation events
            filename: Output filename
        """
        try:
            with open(filename, 'w') as file:
                file.write("SIMULATION EVENT LOG\n")
                file.write("=" * 50 + "\n\n")
                
                for event in events:
                    file.write(str(event) + "\n")
                    
        except Exception as e:
            raise Exception(f"Error writing event log to {filename}: {e}")