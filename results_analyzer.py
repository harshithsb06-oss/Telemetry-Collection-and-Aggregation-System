import json
import argparse
from datetime import datetime
from pathlib import Path

class ResultsAnalyzer:
    """Analyze telemetry system performance results"""
    
    def __init__(self, results_file):
        self.results_file = results_file
        self.results = []
        self.load_results()
    
    def load_results(self):
        """Load results from JSON file"""
        if not Path(self.results_file).exists():
            print(f"Results file not found: {self.results_file}")
            return
        
        with open(self.results_file, 'r') as f:
            self.results = json.load(f)
        
        print(f"Loaded {len(self.results)} test results from {self.results_file}")
    
    def print_summary(self):
        """Print summary of all test results"""
        if not self.results:
            print("No results to display")
            return
        
        print(f"\n{'='*80}")
        print("Performance Test Results Summary")
        print(f"{'='*80}\n")
        
        for i, result in enumerate(self.results, 1):
            print(f"Test {i}: {result.get('timestamp', 'N/A')}")
            print(f"  Clients: {result.get('num_clients', 'N/A')}")
            print(f"  Rate: {result.get('packet_rate', 'N/A')} pps/client")
            print(f"  Total Expected Rate: {result.get('num_clients', 0) * result.get('packet_rate', 0)} pps")
            print(f"  Duration: {result.get('duration', 'N/A')}s")
            print(f"  Expected Packets: {result.get('total_expected_packets', 'N/A')}")
            print(f"  Packet Loss: {result.get('packet_loss', 0)}%")
            print(f"  Status: {result.get('status', 'N/A')}")
            print()
    
    def analyze_scalability(self):
        """Analyze scalability trends"""
        if not self.results:
            print("No results to analyze")
            return
        
        print(f"\n{'='*80}")
        print("Scalability Analysis")
        print(f"{'='*80}\n")
        
        # Group by packet rate
        by_rate = {}
        for result in self.results:
            rate = result.get('packet_rate')
            if rate not in by_rate:
                by_rate[rate] = []
            by_rate[rate].append(result)
        
        for rate in sorted(by_rate.keys()):
            results_at_rate = by_rate[rate]
            clients_list = [r.get('num_clients', 0) for r in results_at_rate]
            
            print(f"\nPacket Rate: {rate} pps/client")
            print(f"  Total Clients Tested: {clients_list}")
            print(f"  Total Expected Throughput Range: {min(clients_list) * rate} - {max(clients_list) * rate} pps")
    
    def analyze_throughput(self):
        """Analyze throughput performance"""
        if not self.results:
            print("No results to analyze")
            return
        
        print(f"\n{'='*80}")
        print("Throughput Analysis")
        print(f"{'='*80}\n")
        
        # Group by number of clients
        by_clients = {}
        for result in self.results:
            clients = result.get('num_clients', 0)
            if clients not in by_clients:
                by_clients[clients] = []
            by_clients[clients].append(result)
        
        for clients in sorted(by_clients.keys()):
            results_for_clients = by_clients[clients]
            rates = [r.get('packet_rate', 0) for r in results_for_clients]
            expected_packets = [r.get('total_expected_packets', 0) for r in results_for_clients]
            
            print(f"\nClients: {clients}")
            print(f"  Tested Rates: {rates} pps/client")
            print(f"  Max Total Throughput: {max(expected_packets) / max([r.get('duration', 1) for r in results_for_clients]):.0f} pps")
    
    def analyze_loss(self):
        """Analyze packet loss trends"""
        if not self.results:
            print("No results to analyze")
            return
        
        print(f"\n{'='*80}")
        print("Packet Loss Analysis")
        print(f"{'='*80}\n")
        
        # Find results with different loss rates
        loss_rates = set(r.get('packet_loss', 0) for r in self.results)
        
        if len(loss_rates) == 1:
            print("No packet loss variation in results")
            return
        
        print(f"Packet Loss Rates Tested: {sorted(loss_rates)}%\n")
        
        for loss_rate in sorted(loss_rates):
            matching = [r for r in self.results if r.get('packet_loss', 0) == loss_rate]
            total_expected = sum(r.get('total_expected_packets', 0) for r in matching)
            
            print(f"Loss Rate: {loss_rate}%")
            print(f"  Test Results: {len(matching)}")
            print(f"  Total Expected Packets: {total_expected}")
    
    def export_csv(self, csv_file):
        """Export results to CSV format"""
        if not self.results:
            print("No results to export")
            return
        
        import csv
        
        with open(csv_file, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=[
                'timestamp', 'num_clients', 'packet_rate', 'total_expected_rate',
                'duration', 'total_expected_packets', 'packet_loss', 'status'
            ])
            
            writer.writeheader()
            for result in self.results:
                row = {
                    'timestamp': result.get('timestamp', ''),
                    'num_clients': result.get('num_clients', ''),
                    'packet_rate': result.get('packet_rate', ''),
                    'total_expected_rate': result.get('num_clients', 0) * result.get('packet_rate', 0),
                    'duration': result.get('duration', ''),
                    'total_expected_packets': result.get('total_expected_packets', ''),
                    'packet_loss': result.get('packet_loss', ''),
                    'status': result.get('status', '')
                }
                writer.writerow(row)
        
        print(f"Results exported to {csv_file}")

def main():
    parser = argparse.ArgumentParser(description='Analyze Telemetry Performance Results')
    parser.add_argument('--file', default='performance_results.json', 
                       help='Results file to analyze (default: performance_results.json)')
    parser.add_argument('--summary', action='store_true', help='Print summary of results')
    parser.add_argument('--scalability', action='store_true', help='Analyze scalability')
    parser.add_argument('--throughput', action='store_true', help='Analyze throughput')
    parser.add_argument('--loss', action='store_true', help='Analyze packet loss')
    parser.add_argument('--export-csv', help='Export results to CSV file')
    parser.add_argument('--all', action='store_true', help='Run all analyses')
    
    args = parser.parse_args()
    
    analyzer = ResultsAnalyzer(args.file)
    
    if args.all:
        analyzer.print_summary()
        analyzer.analyze_scalability()
        analyzer.analyze_throughput()
        analyzer.analyze_loss()
    else:
        if args.summary:
            analyzer.print_summary()
        if args.scalability:
            analyzer.analyze_scalability()
        if args.throughput:
            analyzer.analyze_throughput()
        if args.loss:
            analyzer.analyze_loss()
    
    if args.export_csv:
        analyzer.export_csv(args.export_csv)

if __name__ == '__main__':
    main()
