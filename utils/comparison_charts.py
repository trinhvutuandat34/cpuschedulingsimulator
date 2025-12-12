"""
Performance comparison chart utilities.
"""

import matplotlib.pyplot as plt
import numpy as np
from typing import Dict, Any, List

class ComparisonChartGenerator:
    """
    Generates performance comparison charts for different scheduling algorithms.
    """
    
    @staticmethod
    def generate_performance_comparison(
        results_dict: Dict[str, Dict[str, Any]],
        filename: str = None,
        figsize: tuple = (15, 10)
    ):
        """
        Generate a comprehensive performance comparison chart.
        
        Args:
            results_dict: Dictionary with algorithm names as keys and results as values
            filename: Optional filename to save the chart
            figsize: Figure size (width, height)
        """
        if not results_dict:
            print("No data to plot")
            return
        
        # Create subplots
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=figsize)
        
        algorithms = list(results_dict.keys())
        
        # Extract metrics
        waiting_times = [results_dict[alg]['avg_waiting_time'] for alg in algorithms]
        turnaround_times = [results_dict[alg]['avg_turnaround_time'] for alg in algorithms]
        cpu_utilizations = [results_dict[alg]['cpu_utilization'] for alg in algorithms]
        context_switches = [results_dict[alg]['context_switches'] for alg in algorithms]
        
        # Color scheme
        colors = plt.cm.Set3(np.linspace(0, 1, len(algorithms)))
        
        # 1. Average Waiting Time
        bars1 = ax1.bar(algorithms, waiting_times, color=colors, alpha=0.8, edgecolor='black')
        ax1.set_title('Average Waiting Time', fontsize=14, fontweight='bold')
        ax1.set_ylabel('Time Units', fontsize=12)
        ax1.tick_params(axis='x', rotation=45)
        
        # Add value labels on bars
        for bar, value in zip(bars1, waiting_times):
            ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
                    f'{value:.2f}', ha='center', va='bottom', fontweight='bold')
        
        # 2. Average Turnaround Time
        bars2 = ax2.bar(algorithms, turnaround_times, color=colors, alpha=0.8, edgecolor='black')
        ax2.set_title('Average Turnaround Time', fontsize=14, fontweight='bold')
        ax2.set_ylabel('Time Units', fontsize=12)
        ax2.tick_params(axis='x', rotation=45)
        
        for bar, value in zip(bars2, turnaround_times):
            ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
                    f'{value:.2f}', ha='center', va='bottom', fontweight='bold')
        
        # 3. CPU Utilization
        bars3 = ax3.bar(algorithms, cpu_utilizations, color=colors, alpha=0.8, edgecolor='black')
        ax3.set_title('CPU Utilization', fontsize=14, fontweight='bold')
        ax3.set_ylabel('Percentage (%)', fontsize=12)
        ax3.tick_params(axis='x', rotation=45)
        ax3.set_ylim(0, 100)
        
        for bar, value in zip(bars3, cpu_utilizations):
            ax3.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
                    f'{value:.1f}%', ha='center', va='bottom', fontweight='bold')
        
        # 4. Context Switches
        bars4 = ax4.bar(algorithms, context_switches, color=colors, alpha=0.8, edgecolor='black')
        ax4.set_title('Total Context Switches', fontsize=14, fontweight='bold')
        ax4.set_ylabel('Number of Switches', fontsize=12)
        ax4.tick_params(axis='x', rotation=45)
        
        for bar, value in zip(bars4, context_switches):
            ax4.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
                    f'{value}', ha='center', va='bottom', fontweight='bold')
        
        # Overall title
        fig.suptitle('CPU Scheduling Algorithms Performance Comparison', 
                    fontsize=16, fontweight='bold')
        
        # Adjust layout
        plt.tight_layout()
        plt.subplots_adjust(top=0.93)
        
        # Save or show
        if filename:
            plt.savefig(filename, dpi=300, bbox_inches='tight')
            print(f"Performance comparison chart saved to {filename}")
        else:
            plt.show()
        
        plt.close()
    
    @staticmethod
    def generate_radar_chart(
        results_dict: Dict[str, Dict[str, Any]],
        filename: str = None,
        figsize: tuple = (10, 10)
    ):
        """
        Generate a radar chart for algorithm comparison.
        
        Args:
            results_dict: Dictionary with algorithm names as keys and results as values
            filename: Optional filename to save the chart
            figsize: Figure size (width, height)
        """
        if not results_dict:
            print("No data to plot")
            return
        
        algorithms = list(results_dict.keys())
        
        # Normalize metrics (lower is better for waiting time, turnaround time, context switches)
        # Higher is better for CPU utilization
        metrics = ['Waiting Time', 'Turnaround Time', 'CPU Utilization', 'Context Switches']
        
        # Get raw values
        waiting_times = [results_dict[alg]['avg_waiting_time'] for alg in algorithms]
        turnaround_times = [results_dict[alg]['avg_turnaround_time'] for alg in algorithms]
        cpu_utilizations = [results_dict[alg]['cpu_utilization'] for alg in algorithms]
        context_switches = [results_dict[alg]['context_switches'] for alg in algorithms]
        
        # Normalize to 0-100 scale (100 is best)
        def normalize_inverse(values):
            """Normalize where lower values get higher scores"""
            max_val = max(values)
            return [100 - (val / max_val * 100) for val in values]
        
        def normalize_direct(values):
            """Normalize where higher values get higher scores"""
            max_val = max(values)
            return [(val / max_val * 100) for val in values]
        
        normalized_waiting = normalize_inverse(waiting_times)
        normalized_turnaround = normalize_inverse(turnaround_times)
        normalized_cpu = normalize_direct(cpu_utilizations)
        normalized_context = normalize_inverse(context_switches)
        
        # Set up radar chart
        angles = np.linspace(0, 2 * np.pi, len(metrics), endpoint=False).tolist()
        angles += angles[:1]  # Complete the circle
        
        fig, ax = plt.subplots(figsize=figsize, subplot_kw=dict(projection='polar'))
        
        # Plot each algorithm
        colors = plt.cm.Set1(np.linspace(0, 1, len(algorithms)))
        
        for i, algorithm in enumerate(algorithms):
            values = [
                normalized_waiting[i],
                normalized_turnaround[i],
                normalized_cpu[i],
                normalized_context[i]
            ]
            values += values[:1]  # Complete the circle
            
            ax.plot(angles, values, 'o-', linewidth=2, label=algorithm, color=colors[i])
            ax.fill(angles, values, alpha=0.25, color=colors[i])
        
        # Customize the chart
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(metrics)
        ax.set_ylim(0, 100)
        ax.set_yticks([20, 40, 60, 80, 100])
        ax.set_yticklabels(['20', '40', '60', '80', '100'])
        ax.grid(True)
        
        plt.title('Algorithm Performance Radar Chart\n(Higher values = Better performance)', 
                 size=16, fontweight='bold', pad=20)
        plt.legend(loc='upper right', bbox_to_anchor=(1.3, 1.0))
        
        # Save or show
        if filename:
            plt.savefig(filename, dpi=300, bbox_inches='tight')
            print(f"Radar chart saved to {filename}")
        else:
            plt.show()
        
        plt.close()
    
    @staticmethod
    def generate_timeline_comparison(
        results_dict: Dict[str, Dict[str, Any]],
        filename: str = None,
        figsize: tuple = (15, 8)
    ):
        """
        Generate a timeline showing when each process completes in different algorithms.
        
        Args:
            results_dict: Dictionary with algorithm names as keys and results as values
            filename: Optional filename to save the chart
            figsize: Figure size (width, height)
        """
        if not results_dict:
            print("No data to plot")
            return
        
        fig, ax = plt.subplots(figsize=figsize)
        
        algorithms = list(results_dict.keys())
        y_positions = {alg: i for i, alg in enumerate(algorithms)}
        
        # Get all process completion times
        colors = plt.cm.Set3(np.linspace(0, 1, 10))  # Assume max 10 processes
        
        for algorithm, results in results_dict.items():
            y_pos = y_positions[algorithm]
            processes = results.get('processes', [])
            
            for i, process in enumerate(processes):
                if hasattr(process, 'completion_time') and process.completion_time:
                    ax.scatter(process.completion_time, y_pos, 
                             color=colors[process.pid % len(colors)], 
                             s=100, alpha=0.8, edgecolors='black')
                    ax.text(process.completion_time, y_pos + 0.1, 
                           f'P{process.pid}', ha='center', va='bottom', fontsize=9)
        
        # Customize chart
        ax.set_yticks(range(len(algorithms)))
        ax.set_yticklabels(algorithms)
        ax.set_xlabel('Completion Time', fontsize=12)
        ax.set_ylabel('Algorithms', fontsize=12)
        ax.set_title('Process Completion Timeline Comparison', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        
        # Save or show
        if filename:
            plt.savefig(filename, dpi=300, bbox_inches='tight')
            print(f"Timeline comparison chart saved to {filename}")
        else:
            plt.show()
        
        plt.close()