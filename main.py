#!/usr/bin/env python3
"""
CPU Scheduling Simulator
Main entry point for the CPU scheduling simulation program.

This program simulates various CPU scheduling algorithms including:
- FCFS (First-Come, First-Served)
- SRTF (Shortest Remaining Time First)
- Round Robin (RR)
- Priority Scheduling (Static and Dynamic with Aging)
- Multi-Level Queue (MLQ)
- Rate Monotonic (RM)
- Earliest Deadline First (EDF)
"""

import sys
import argparse
from simulation.batch_runner import BatchRunner

# Try to import GUI components
try:
    from gui.main_window import MainWindow
    GUI_AVAILABLE = True
except ImportError:
    GUI_AVAILABLE = False
    print("Warning: GUI components not available (tkinter not found). Running in batch mode only.")

def main():
    parser = argparse.ArgumentParser(description='CPU Scheduling Simulator')
    parser.add_argument('--batch', action='store_true', 
                       help='Run in batch mode without GUI')
    parser.add_argument('--input', type=str, 
                       help='Input file containing process data')
    parser.add_argument('--algorithms', type=str, 
                       help='Comma-separated list of algorithms to run')
    parser.add_argument('--output', type=str, default='results',
                       help='Output directory for results')
    
    args = parser.parse_args()
    
    if args.batch:
        if not args.input:
            print("Error: --input is required for batch mode")
            sys.exit(1)
        
        algorithms = args.algorithms.split(',') if args.algorithms else ['FCFS', 'SRTF', 'RR', 'PRIORITY', 'MLQ', 'RM', 'EDF']
        batch_runner = BatchRunner(args.input, algorithms, args.output)
        batch_runner.run()
    else:
        # Start GUI mode
        app = MainWindow()
        app.run()

if __name__ == "__main__":
    main()