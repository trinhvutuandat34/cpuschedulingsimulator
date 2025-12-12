"""
Gantt chart visualization utilities using matplotlib.
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from typing import List, Dict, Any
import numpy as np

class GanttChartGenerator:
    """
    Generates Gantt charts for CPU scheduling visualization.
    """
    
    # Color palette for different processes
    COLORS = [
        '#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7',
        '#DDA0DD', '#98D8C8', '#F7DC6F', '#BB8FCE', '#85C1E9'
    ]
    
    @staticmethod
    def generate_chart(
        gantt_data: List[Dict[str, Any]], 
        title: str = "CPU Scheduling Gantt Chart",
        filename: str = None,
        figsize: tuple = (12, 6)
    ):
        """
        Generate a Gantt chart from scheduling data.
        
        Args:
            gantt_data: List of scheduling entries with start_time, end_time, process_id
            title: Chart title
            filename: Optional filename to save the chart
            figsize: Figure size (width, height)
        """
        if not gantt_data:
            print("No data to plot")
            return
        
        # Create figure and axis
        fig, ax = plt.subplots(figsize=figsize)
        
        # Get unique process IDs and assign colors
        process_ids = sorted(set(entry['process_id'] for entry in gantt_data))
        color_map = {pid: GanttChartGenerator.COLORS[i % len(GanttChartGenerator.COLORS)] 
                    for i, pid in enumerate(process_ids)}
        
        # Plot each scheduling segment
        y_pos = 0.5  # Single row for CPU
        bar_height = 0.6
        
        for entry in gantt_data:
            if entry['end_time'] is None:
                continue
                
            start_time = entry['start_time']
            duration = entry['end_time'] - entry['start_time']
            process_id = entry['process_id']
            
            if duration <= 0:
                continue
            
            # Create rectangle for this time slice
            rect = patches.Rectangle(
                (start_time, y_pos - bar_height/2),
                duration,
                bar_height,
                linewidth=1,
                edgecolor='black',
                facecolor=color_map[process_id],
                alpha=0.8
            )
            ax.add_patch(rect)
            
            # Add process label if segment is wide enough
            if duration >= 2:
                ax.text(
                    start_time + duration/2,
                    y_pos,
                    f'P{process_id}',
                    ha='center',
                    va='center',
                    fontweight='bold',
                    fontsize=10
                )
        
        # Set up the chart
        max_time = max(entry['end_time'] for entry in gantt_data if entry['end_time'] is not None)
        
        ax.set_xlim(0, max_time + 1)
        ax.set_ylim(0, 1)
        ax.set_xlabel('Time', fontsize=12)
        ax.set_ylabel('CPU', fontsize=12)
        ax.set_title(title, fontsize=14, fontweight='bold')
        
        # Set y-axis
        ax.set_yticks([0.5])
        ax.set_yticklabels(['CPU'])
        
        # Set x-axis ticks
        ax.set_xticks(range(0, max_time + 1, max(1, max_time // 20)))
        
        # Add grid
        ax.grid(True, axis='x', alpha=0.3)
        
        # Create legend
        legend_elements = [patches.Patch(color=color_map[pid], label=f'Process P{pid}') 
                          for pid in process_ids]
        ax.legend(handles=legend_elements, loc='upper right', bbox_to_anchor=(1.15, 1))
        
        # Adjust layout
        plt.tight_layout()
        
        # Save or show
        if filename:
            plt.savefig(filename, dpi=300, bbox_inches='tight')
            print(f"Gantt chart saved to {filename}")
        else:
            plt.show()
        
        plt.close()
    
    @staticmethod
    def generate_multi_algorithm_chart(
        results_dict: Dict[str, Dict[str, Any]],
        title: str = "CPU Scheduling Comparison",
        filename: str = None,
        figsize: tuple = (15, 10)
    ):
        """
        Generate a multi-row Gantt chart comparing different algorithms.
        
        Args:
            results_dict: Dictionary with algorithm names as keys and results as values
            title: Chart title
            filename: Optional filename to save the chart
            figsize: Figure size (width, height)
        """
        if not results_dict:
            print("No data to plot")
            return
        
        algorithms = list(results_dict.keys())
        num_algorithms = len(algorithms)
        
        # Create subplots
        fig, axes = plt.subplots(num_algorithms, 1, figsize=figsize, sharex=True)
        if num_algorithms == 1:
            axes = [axes]
        
        # Get overall time range
        max_time = 0
        for results in results_dict.values():
            gantt_data = results.get('gantt_chart', [])
            if gantt_data:
                algo_max = max(entry['end_time'] for entry in gantt_data if entry['end_time'] is not None)
                max_time = max(max_time, algo_max)
        
        # Get unique process IDs across all algorithms
        all_process_ids = set()
        for results in results_dict.values():
            gantt_data = results.get('gantt_chart', [])
            all_process_ids.update(entry['process_id'] for entry in gantt_data)
        
        process_ids = sorted(all_process_ids)
        color_map = {pid: GanttChartGenerator.COLORS[i % len(GanttChartGenerator.COLORS)] 
                    for i, pid in enumerate(process_ids)}
        
        # Plot each algorithm
        for i, (algorithm, results) in enumerate(results_dict.items()):
            ax = axes[i]
            gantt_data = results.get('gantt_chart', [])
            
            # Plot scheduling segments
            y_pos = 0.5
            bar_height = 0.6
            
            for entry in gantt_data:
                if entry['end_time'] is None:
                    continue
                    
                start_time = entry['start_time']
                duration = entry['end_time'] - entry['start_time']
                process_id = entry['process_id']
                
                if duration <= 0:
                    continue
                
                # Create rectangle
                rect = patches.Rectangle(
                    (start_time, y_pos - bar_height/2),
                    duration,
                    bar_height,
                    linewidth=1,
                    edgecolor='black',
                    facecolor=color_map[process_id],
                    alpha=0.8
                )
                ax.add_patch(rect)
                
                # Add process label if segment is wide enough
                if duration >= 2:
                    ax.text(
                        start_time + duration/2,
                        y_pos,
                        f'P{process_id}',
                        ha='center',
                        va='center',
                        fontweight='bold',
                        fontsize=9
                    )
            
            # Set up individual subplot
            ax.set_xlim(0, max_time + 1)
            ax.set_ylim(0, 1)
            ax.set_ylabel(algorithm, fontsize=11, fontweight='bold')
            ax.set_yticks([0.5])
            ax.set_yticklabels(['CPU'])
            ax.grid(True, axis='x', alpha=0.3)
        
        # Set up the overall chart
        axes[-1].set_xlabel('Time', fontsize=12)
        fig.suptitle(title, fontsize=16, fontweight='bold')
        
        # Create shared legend
        legend_elements = [patches.Patch(color=color_map[pid], label=f'Process P{pid}') 
                          for pid in process_ids]
        fig.legend(handles=legend_elements, loc='center right', bbox_to_anchor=(0.98, 0.5))
        
        # Adjust layout
        plt.tight_layout()
        plt.subplots_adjust(right=0.85)
        
        # Save or show
        if filename:
            plt.savefig(filename, dpi=300, bbox_inches='tight')
            print(f"Multi-algorithm Gantt chart saved to {filename}")
        else:
            plt.show()
        
        plt.close()
    
    @staticmethod
    def generate_process_timeline_chart(
        gantt_data: List[Dict[str, Any]],
        title: str = "Process Timeline Chart",
        filename: str = None,
        figsize: tuple = (12, 8)
    ):
        """
        Generate a timeline chart showing each process on a separate row.
        
        Args:
            gantt_data: List of scheduling entries
            title: Chart title
            filename: Optional filename to save the chart
            figsize: Figure size (width, height)
        """
        if not gantt_data:
            print("No data to plot")
            return
        
        # Create figure and axis
        fig, ax = plt.subplots(figsize=figsize)
        
        # Get unique process IDs
        process_ids = sorted(set(entry['process_id'] for entry in gantt_data))
        num_processes = len(process_ids)
        
        # Assign colors and y-positions
        color_map = {pid: GanttChartGenerator.COLORS[i % len(GanttChartGenerator.COLORS)] 
                    for i, pid in enumerate(process_ids)}
        y_positions = {pid: i + 1 for i, pid in enumerate(process_ids)}
        
        # Plot each scheduling segment
        bar_height = 0.6
        
        for entry in gantt_data:
            if entry['end_time'] is None:
                continue
                
            start_time = entry['start_time']
            duration = entry['end_time'] - entry['start_time']
            process_id = entry['process_id']
            
            if duration <= 0:
                continue
            
            y_pos = y_positions[process_id]
            
            # Create rectangle
            rect = patches.Rectangle(
                (start_time, y_pos - bar_height/2),
                duration,
                bar_height,
                linewidth=1,
                edgecolor='black',
                facecolor=color_map[process_id],
                alpha=0.8
            )
            ax.add_patch(rect)
            
            # Add time labels if segment is wide enough
            if duration >= 3:
                ax.text(
                    start_time + duration/2,
                    y_pos,
                    f'{start_time}-{entry["end_time"]}',
                    ha='center',
                    va='center',
                    fontweight='bold',
                    fontsize=8
                )
        
        # Set up the chart
        max_time = max(entry['end_time'] for entry in gantt_data if entry['end_time'] is not None)
        
        ax.set_xlim(0, max_time + 1)
        ax.set_ylim(0.5, num_processes + 0.5)
        ax.set_xlabel('Time', fontsize=12)
        ax.set_ylabel('Processes', fontsize=12)
        ax.set_title(title, fontsize=14, fontweight='bold')
        
        # Set y-axis
        ax.set_yticks(range(1, num_processes + 1))
        ax.set_yticklabels([f'P{pid}' for pid in process_ids])
        
        # Set x-axis ticks
        ax.set_xticks(range(0, max_time + 1, max(1, max_time // 20)))
        
        # Add grid
        ax.grid(True, alpha=0.3)
        
        # Adjust layout
        plt.tight_layout()
        
        # Save or show
        if filename:
            plt.savefig(filename, dpi=300, bbox_inches='tight')
            print(f"Process timeline chart saved to {filename}")
        else:
            plt.show()
        
        plt.close()