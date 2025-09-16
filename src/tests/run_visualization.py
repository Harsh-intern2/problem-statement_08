# Script entry point for visualization and error reporting
import pandas as pd
from src.tests.visualize_and_report import plot_emitters_on_map, generate_error_report

def main():
    df = pd.read_csv("outputs/train_clustered.csv")
    # Plot map (using first observation's Lat/Lon for each emitter)
    plot_emitters_on_map(df, lat_col='Lat', lon_col='Lon', label_col='emitter_label', true_lat_col=None, true_lon_col=None, output_path='outputs/emitter_map.html')
    # Generate error report
    generate_error_report(df, output_path='outputs/error_report.txt')

if __name__ == "__main__":
    main()
