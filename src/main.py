import argparse
import os
import sys
from dataset_scaler import scale_dataset

def parse_arguments():
    parser = argparse.ArgumentParser(
        description="Scale IMDB dataset with different options",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
    Examples:
      python main.py --scale 5                    # Scale by factor of 5
      python main.py --autoscale-gb 10            # Scale to ~10GB
      python main.py --autoscale-tuples 1000000   # Scale to ~1M total rows
      python main.py --interactive                # Interactive mode
            """
    )

    scale_group = parser.add_mutually_exclusive_group()
    scale_group.add_argument(
        '--scale',
        type = int,
        help = 'Scale factor (e.g., 3 = make dataset 3x faster)'
    )
    scale_group.add_argument(
        '--autoscale-gb',
        type = float,
        help = 'Target size in GB'
    )
    scale_group.add_argument(
        '--autoscale-tuples',
        type=int,
        help='Target total number of tuples'
    )
    scale_group.add_argument(
        '--interactive',
        action='store_true',
        help='Interactive mode - prompt for scaling options'
    )

    # Optional parameters
    parser.add_argument(
        '--dataset-name',
        default='imdb',
        help='Name of the dataset (default: imdb)'
    )
    parser.add_argument(
        '--original-dir',
        help='Path to original CSV files (default: data/original)'
    )
    parser.add_argument(
        '--output-dir',
        help='Path for scaled CSV files (default: data/scaled)'
    )
    parser.add_argument(
        '--config-dir',
        help='Path to config files (default: config)'
    )
    parser.add_argument(
        '--no-schema-correction',
        action='store_true',
        help='Don\'t update postgres schema file'
    )

    return parser.parse_args()


def interactive_mode():
    """Interactive mode for selecting scaling options"""
    print("\n=== Interactive Dataset Scaling ===")
    print("Choose your scaling method:")
    print("1. Scale by factor (e.g., 3x larger)")
    print("2. Scale to target size in GB")
    print("3. Scale to target number of total rows")

    while True:
        try:
            choice = input("\nEnter your choice (1-3): ").strip()

            if choice == '1':
                scale_factor = int(input("Enter scale factor (e.g., 3 for 3x larger): "))
                return {'scale': scale_factor}

            elif choice == '2':
                target_gb = float(input("Enter target size in GB (e.g., 5.0): "))
                return {'autoscale_gb': target_gb}

            elif choice == '3':
                target_tuples = int(input("Enter target total rows (e.g., 1000000): "))
                return {'autoscale_tuples': target_tuples}

            else:
                print("Invalid choice. Please enter 1, 2, or 3.")

        except ValueError:
            print("Invalid input. Please enter a valid number.")
        except KeyboardInterrupt:
            print("\nOperation cancelled.")
            sys.exit(0)

def main():
    args = parse_arguments()

    dataset_name = "imdb"

    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    #original_data_dir = os.path.join(project_root, "data", "original")
    original_data_dir = "/home/michalis/Documents/UofT/MSRG/CloudDB_discussion/benchmarks/Job/data"
    scaled_data_dir = os.path.join(project_root, "data", "scaled")
    config_dir = os.path.join(project_root, "config")

    if not os.path.exists(original_data_dir):
        print(f"Error: original data directory not found: {original_data_dir}")
        print("Please place your IMDB CSV files in the data/original/ directory")
        return

    csv_files = [f for f in os.listdir(original_data_dir) if f.endswith('.csv')]
    if not csv_files:
        print(f"Error: No CSV files found in {original_data_dir}")
        return

    print(f"Found {len(csv_files)} CSV files")
    for f in csv_files:
        print(f" - {f}")

    os.makedirs(scaled_data_dir, exist_ok=True)
    os.makedirs(config_dir,exist_ok=True)

    print(f"\nScaling dataset...")
    print(f"Original data: {original_data_dir}")
    print(f"Scaled data will be saved to: {scaled_data_dir}")

    scaling_params = {}

    if args.interactive:
        scaling_params = interactive_mode()
    elif args.scale:
        scaling_params = {'scale': args.scale}
    elif args.autoscale_gb:
        scaling_params = {'autoscale_gb': args.autoscale_gb}
    elif args.autoscale_tuples:
        scaling_params = {'autoscale_tuples': args.autoscale_tuples}
    else:
        # Default behavior - ask user what they want
        print("\nNo scaling method specified. Choose an option:")
        scaling_params = interactive_mode()

    print(f"\nScaling dataset...")
    print(f"Original data: {original_data_dir}")
    print(f"Scaled data will be saved to: {scaled_data_dir}")

    try:
        # Scale the dataset with chosen parameters
        #scale_up_dataset(
         #   source_dataset=args.dataset_name,
         #   data_dir=original_data_dir,
        #    target_dir=scaled_data_dir,
        #    config_dir=config_dir,
        #    correct_pg_schema=not args.no_schema_correction,
        #    **scaling_params  # Unpack the scaling parameters
       # )

        scale_dataset(source_dataset=args.dataset_name,data_dir=original_data_dir,target_dir=scaled_data_dir)

        print("\n✅ Dataset scaling completed successfully!")
        print(f"Scaled data available in: {scaled_data_dir}")

        # Show size comparison
        original_size = sum(
            os.path.getsize(os.path.join(original_data_dir, f))
            for f in os.listdir(original_data_dir)
            if f.endswith('.csv')
        ) / (1024 ** 2)  # MB

        scaled_size = sum(
            os.path.getsize(os.path.join(scaled_data_dir, f))
            for f in os.listdir(scaled_data_dir)
            if f.endswith('.csv')
        ) / (1024 ** 2)  # MB

        print(f"\nSize comparison:")
        print(f"  Original: {original_size:.1f} MB")
        print(f"  Scaled:   {scaled_size:.1f} MB")
        print(f"  Factor:   {scaled_size / original_size:.1f}x")

        # Show what scaling method was used
        if 'scale' in scaling_params:
            print(f"  Method:   Manual scale factor ({scaling_params['scale']}x)")
        elif 'autoscale_gb' in scaling_params:
            print(f"  Method:   Auto-scale to {scaling_params['autoscale_gb']} GB")
        elif 'autoscale_tuples' in scaling_params:
            print(f"  Method:   Auto-scale to {scaling_params['autoscale_tuples']:,} total rows")

    except Exception as e:
        print(f"\n❌ Error during scaling: {e}")
        print("\nTroubleshooting tips:")
        print("1. Make sure all CSV files are in data/original/")
        print("2. Check that CSV files are properly formatted")
        print("3. Verify the schema.json and column_stats.json files in config/")
        print("4. Run 'python setup_config.py' first if config files don't exist")


if __name__ == "__main__":
    main()