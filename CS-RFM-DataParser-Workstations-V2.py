import os
import csv
import re
from datetime import datetime
from collections import defaultdict

def extract_date(filename):
    """
    Extracts a datetime object from filename using MM-DD-YYYY pattern.
    """
    match = re.search(r'(\d{2})-(\d{2})-(\d{4})', filename)
    if match:
        month, day, year = match.groups()
        return datetime(int(year), int(month), int(day))
    return datetime.min  # fallback if no date found


def find_frequent_machines(directory_path, threshold=5):
    """
    Scans CSV files in the given directory and counts the number of times each hostname appears,
    while keeping the most recent row (based on file date) for each machine.
    """
    machine_data = defaultdict(lambda: {
        'count': 0,
        'latest_seen_date': datetime.min,
        'info': {}
    })

    # Get and sort filenames by date extracted from them
    files = [f for f in os.listdir(directory_path) if f.endswith(".csv")]
    files.sort(key=extract_date)

    for filename in files:
        file_date = extract_date(filename)
        file_path = os.path.join(directory_path, filename)
        seen_this_file = set()

        with open(file_path, newline='') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                hostname = row.get("Hostname")
                if hostname and hostname not in seen_this_file:
                    seen_this_file.add(hostname)

                    machine = machine_data[hostname]
                    machine['count'] += 1

                    if file_date > machine['latest_seen_date']:
                        machine['latest_seen_date'] = file_date
                        machine['info'] = row

    # Build list of rows to output
    result_rows = []
    for host, data in machine_data.items():
        if data['count'] >= threshold:
            row = {
                'Seen Count': data['count'],
                'Last Seen In Crowdstrike Report': data['latest_seen_date'].strftime('%Y-%m-%d')
            }
            row.update(data['info'])  # merge most recent info
            result_rows.append(row)

    print('')
    print(f"Processed {len(files)} files. Most recent: {files[-1] if files else 'None'}")
    return result_rows


def write_results_to_csv(results, output_path):
    """
    Writes the machine data to a CSV file.
    """
    if not results:
        print("No machines met the threshold.")
        return

    # Get all fieldnames from the first row
    fieldnames = results[0].keys()

    with open(output_path, mode='w', newline='') as outfile:
        writer = csv.DictWriter(outfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)

    print(f"✅ Output written to: {output_path}", '\n')


# Example usage
if __name__ == "__main__":
    folder_path = r"C:\Users\Alden\Desktop\Temp-Work\CS-RFM\Workstations"
    output_csv = r"C:\Users\Alden\Desktop\Temp-Work\CS-RFM\Program-Reports\frequent_machines.csv"
    threshold = 5

    results = find_frequent_machines(folder_path, threshold)
    print(f"{len(results)} machines appeared {threshold} or more times.")
    write_results_to_csv(results, output_csv)
