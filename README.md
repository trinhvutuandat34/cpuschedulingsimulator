# CPU Scheduling Simulator

A comprehensive Python-based CPU scheduling simulator with graphical interface that demonstrates various CPU scheduling algorithms including real-time scheduling.

## Features

### Supported Scheduling Algorithms

- **FCFS (First-Come, First-Served)** - Non-preemptive FIFO scheduling
- **SRTF (Shortest Remaining Time First)** - Preemptive shortest job first
- **Round Robin (RR)** - Time-sliced scheduling with configurable quantum
- **Priority Scheduling** - Both static and dynamic priority with aging
- **Multi-Level Queue (MLQ)** - Three-level feedback queue system
- **Rate Monotonic (RM)** - Real-time scheduling based on period
- **Earliest Deadline First (EDF)** - Real-time scheduling based on deadlines

### Key Capabilities

- **Discrete-time simulation** with detailed event logging
- **Process management** with CPU/I/O burst sequences
- **Real-time process support** with periodic tasks
- **Schedulability testing** for RT algorithms (Liu & Layland bounds)
- **Interactive GUI** for process input and simulation control
- **Gantt chart visualization** using matplotlib
- **Performance metrics** calculation and comparison
- **Batch processing** for automated testing
- **File I/O** for process data and results export

## Installation

### Requirements

- Python 3.7 or higher
- Required packages:

  ```bash
  
  pip install matplotlib tkinter
  ```

### Setup

1. Clone or download the project files
2. Ensure all Python files are in the correct directory structure:

   ```cpu-scheduler/
   ├── main.py
   ├── process.py
   ├── scheduler/
   │   ├── __init__.py
   │   ├── base_scheduler.py
   │   ├── fcfs.py
   │   ├── srtf.py
   │   ├── round_robin.py
   │   ├── priority.py
   │   ├── mlq.py
   │   └── realtime.py
   ├── simulation/
   │   ├── __init__.py
   │   ├── simulator.py
   │   └── batch_runner.py
   ├── gui/
   │   ├── __init__.py
   │   └── main_window.py
   ├── utils/
   │   ├── __init__.py
   │   ├── file_io.py
   │   ├── process_generator.py
   │   ├── gantt_chart.py
   │   └── comparison_charts.py
   └── data/
   ```

## Usage

### GUI Mode (Recommended)

Start the graphical interface:

```bash
python main.py
```

#### Process Input Tab

1. **Manual Entry**: Add processes individually using the input form
2. **File Loading**: Load process data from CSV files
3. **Random Generation**: Generate test processes with configurable parameters
4. **Sample Data**: Create predefined sample processes for testing

#### Simulation Tab

1. **Algorithm Selection**: Choose one or more scheduling algorithms
2. **Parameter Configuration**: Set quantum for RR, maximum simulation time
3. **Schedulability Testing**: Test RT process sets before simulation
4. **Run Simulation**: Execute selected algorithms and view real-time logs

#### Results Tab

1. **Performance Metrics**: View comparison table of all algorithms
2. **Detailed Results**: Examine event logs and statistics for each algorithm
3. **Gantt Charts**: Generate and view scheduling timelines
4. **Export Results**: Save results, charts, and reports to files

### Batch Mode

Run simulations from command line:

```bash
# Run all algorithms on a process file
python main.py --batch --input data/sample_processes.csv

# Run specific algorithms
python main.py --batch --input data/test.csv --algorithms FCFS,SRTF,RR

# Specify output directory
python main.py --batch --input data/test.csv --output results/experiment1
```

### Process File Format

CSV format with the following columns:

```PID,ArrivalTime,Priority,ExecutionProfile,Period,Deadline
```

Example:

```csv
1,0,3,"15",0,0
2,2,2,"3,10,4,12,5",0,0
3,5,1,"8",0,0
4,1,5,"25",0,0
5,0,0,"4",10,10
6,0,0,"7",25,25
7,8,4,"6,8,6",0,0
```

Where:

- **PID**: Unique process identifier
- **ArrivalTime**: When process enters the system
- **Priority**: Process priority (lower number = higher priority)
- **ExecutionProfile**: Comma-separated CPU and I/O bursts (CPU1,IO1,CPU2,...)
- **Period**: For real-time processes (0 for non-RT)
- **Deadline**: Relative deadline for real-time processes (0 for non-RT)

## Algorithm Details

### FCFS (First-Come, First-Served)

- **Type**: Non-preemptive
- **Policy**: Processes served in arrival order
- **Pros**: Simple, fair ordering
- **Cons**: Convoy effect with long processes

### SRTF (Shortest Remaining Time First)

- **Type**: Preemptive
- **Policy**: Always run process with shortest remaining CPU time
- **Pros**: Optimal average waiting time
- **Cons**: Starvation of long processes, high context switching

### Round Robin (RR)

- **Type**: Preemptive with time quantum
- **Policy**: Each process gets fixed time slice, then moves to end of queue
- **Pros**: Good response time, fair sharing
- **Cons**: Performance depends on quantum size

### Priority Scheduling

- **Type**: Preemptive or non-preemptive
- **Policy**: Higher priority processes run first
- **Aging**: Optional priority boost for waiting processes
- **Pros**: Important processes get preference
- **Cons**: Starvation without aging

### Multi-Level Queue (MLQ)

- **Structure**: Three queues with different policies:
  - Queue 0: Round Robin (quantum = 8)
  - Queue 1: Round Robin (quantum = 16)
  - Queue 2: FCFS
- **Policy**: New processes start at top queue, demoted on quantum expiry
- **Pros**: Adaptive to process behavior
- **Cons**: Complex implementation

### Rate Monotonic (RM)

- **Type**: Real-time, preemptive
- **Policy**: Static priority based on period (shorter period = higher priority)
- **Schedulability**: Liu & Layland bound: U ≤ n(2^(1/n) - 1)
- **Pros**: Optimal among fixed-priority algorithms
- **Cons**: May not achieve 100% utilization

### Earliest Deadline First (EDF)

- **Type**: Real-time, preemptive
- **Policy**: Dynamic priority based on absolute deadline
- **Schedulability**: U ≤ 1.0 (100% utilization possible)
- **Pros**: Optimal dynamic scheduling
- **Cons**: Complex priority management

## Performance Metrics

The simulator calculates and displays:

- **Average Waiting Time**: Time processes spend in ready queue
- **Average Turnaround Time**: Total time from arrival to completion
- **Average Response Time**: Time from arrival to first CPU allocation
- **CPU Utilization**: Percentage of time CPU is busy
- **Context Switches**: Number of process switches
- **Throughput**: Processes completed per time unit

## Real-Time Features

### Schedulability Testing

Before running RM or EDF simulations, the system can test if the process set is schedulable:

- **RM Test**: Uses Liu & Layland utilization bound
- **EDF Test**: Checks if total utilization ≤ 100%

### Periodic Processes

Real-time processes automatically generate new instances based on their period:

- Each instance has its own deadline
- System tracks multiple instances of the same process
- Simulation continues until hyperperiod or specified time limit

## Output Files

When running simulations, the following files are generated:

### Individual Algorithm Results

- `log_[algorithm].txt`: Detailed event log
- `gantt_[algorithm].png`: Gantt chart visualization
- `results_[algorithm].json`: Performance metrics in JSON format

### Comparison Reports

- `comparison_report.txt`: Tabular comparison of all algorithms
- `performance_comparison.png`: Bar charts comparing metrics
- `gantt_comparison.png`: Side-by-side Gantt charts
- `performance_radar.png`: Radar chart for multi-metric comparison

## Examples

### Example 1: Basic Comparison

```python
# Create sample processes
processes = [
    Process(1, 0, 3, [15], 0, 0),      # CPU-bound
    Process(2, 2, 2, [3, 10, 4], 0, 0), # I/O-bound
    Process(3, 5, 1, [8], 0, 0),       # High priority
]

# Run FCFS vs SRTF comparison
python main.py --batch --input sample.csv --algorithms FCFS,SRTF
```

### Example 2: Real-Time System

```python
# Real-time processes
processes = [
    Process(1, 0, 1, [3], 10, 10),    # Period=10, Deadline=10
    Process(2, 0, 2, [2], 15, 15),    # Period=15, Deadline=15
    Process(3, 0, 3, [1], 20, 20),    # Period=20, Deadline=20
]

# Test schedulability and run RM vs EDF
python main.py --batch --input rt_tasks.csv --algorithms RM,EDF
```

## Troubleshooting

### Common Issues

1. **Import Errors**: Ensure all files are in correct directory structure
2. **Matplotlib Issues**: Install with `pip install matplotlib`
3. **GUI Not Showing**: Check tkinter installation: `python -m tkinter`
4. **File Format Errors**: Verify CSV format matches specification
5. **Simulation Hangs**: Check for infinite loops in process definitions

### Performance Tips

1. **Large Process Sets**: Use batch mode instead of GUI
2. **Long Simulations**: Increase max_time parameter gradually
3. **Memory Usage**: Clear results between runs for large datasets
4. **Chart Generation**: Disable chart generation for batch processing

## Contributing

To extend the simulator:

1. **New Algorithms**: Inherit from `SchedulerBase` class
2. **Additional Metrics**: Modify `calculate_statistics()` in simulator
3. **GUI Enhancements**: Extend `MainWindow` class
4. **File Formats**: Add parsers in `utils/file_io.py`

## License

This project is provided for educational purposes. Feel free to modify and distribute for academic use.

## References

1. Silberschatz, A., Galvin, P. B., & Gagne, G. (2018). Operating System Concepts (10th ed.)
2. Liu, C. L., & Layland, J. W. (1973). Scheduling algorithms for multiprogramming in a hard-real-time environment
3. Tanenbaum, A. S., & Bos, H. (2014). Modern Operating Systems (4th ed.)

---

For questions or issues, please refer to the code documentation or create sample test cases to verify behavior.
