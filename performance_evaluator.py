import subprocess
import time
import argparse
import sys
import statistics
import json
from datetime import datetime

class PerformanceEvaluator:
    def __init__(self, server_host, server_port):
        """Initialize performance evaluator"""
        self.server_host = server_host
        self.server_port = server_port
        self.results = []
        
    def run_test(self, num_clients, packet_rate, duration=30, packet_loss=0):
        """Run a single performance test"""
        test_config = {
            'timestamp': datetime.now().isoformat(),
            'num_clients': num_clients,
            'packet_rate': packet_rate,
            'duration': duration,
            'packet_loss': packet_loss,
            'total_expected_packets': num_clients * packet_rate * duration
        }

        server_proc = None
        client_procs = []
        
        print(f"\n{'='*70}")
        print(f"Performance Test")
        print(f"{'='*70}")
        print(f"Clients: {num_clients}")
        print(f"Rate: {packet_rate} pps/client")
        print(f"Total Expected Rate: {num_clients * packet_rate} pps")
        print(f"Duration: {duration}s")
        print(f"Expected Packets: {test_config['total_expected_packets']}")
        
        # Start server
        print("\nStarting server...")
        server_proc = subprocess.Popen(
            [sys.executable, 'telemetry_server.py'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        time.sleep(2)
        
        # Start clients
        print("Starting clients...")
        for i in range(num_clients):
            cmd = [
                sys.executable, 'telemetry_client.py',
                '--server', self.server_host,
                '--port', str(self.server_port),
                '--id', f'test_client_{i+1}',
                '--rate', str(packet_rate),
                '--loss', str(packet_loss)
            ]
            proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            client_procs.append(proc)
            time.sleep(0.01)
        
        try:
            # Run test
            print(f"Running test for {duration} seconds...")
            end_time = time.time() + duration
            while time.time() < end_time:
                remaining = end_time - time.time()
                time.sleep(min(1, max(0, remaining)))

            test_config['status'] = 'completed'
        except KeyboardInterrupt:
            print("\nTest interrupted by user.")
            test_config['status'] = 'interrupted'
        finally:
            # Cleanup
            print("Stopping clients...")
            for proc in client_procs:
                try:
                    proc.terminate()
                    proc.wait(timeout=2)
                except Exception:
                    try:
                        proc.kill()
                    except Exception:
                        pass

            print("Stopping server...")
            if server_proc is not None:
                try:
                    server_proc.terminate()
                    server_proc.wait(timeout=2)
                except Exception:
                    try:
                        server_proc.kill()
                    except Exception:
                        pass

        self.results.append(test_config)
        
        return test_config
    
    def run_stress_test(self, max_clients=100, increment=10, duration=20):
        """Run increasing load stress test"""
        print(f"\n{'='*70}")
        print("Stress Test - Incrementally increasing client load")
        print(f"{'='*70}\n")
        
        stress_results = []
        
        for num_clients in range(increment, max_clients + 1, increment):
            result = self.run_test(
                num_clients=num_clients,
                packet_rate=100,
                duration=duration
            )
            stress_results.append(result)
        
        return stress_results
    
    def run_throughput_test(self, num_clients=10, duration=30):
        """Test different throughput levels"""
        print(f"\n{'='*70}")
        print("Throughput Test - Different packet rates")
        print(f"{'='*70}\n")
        
        throughput_results = []
        rates = [10, 50, 100, 500, 1000]
        
        for rate in rates:
            result = self.run_test(
                num_clients=num_clients,
                packet_rate=rate,
                duration=duration
            )
            throughput_results.append(result)
        
        return throughput_results
    
    def run_loss_tolerance_test(self, num_clients=10, duration=20):
        """Test system behavior under packet loss"""
        print(f"\n{'='*70}")
        print("Loss Tolerance Test - Packet loss scenarios")
        print(f"{'='*70}\n")
        
        loss_results = []
        loss_rates = [0, 1, 5, 10, 25]
        
        for loss_rate in loss_rates:
            result = self.run_test(
                num_clients=num_clients,
                packet_rate=100,
                duration=duration,
                packet_loss=loss_rate
            )
            loss_results.append(result)
        
        return loss_results
    
    def print_summary(self):
        """Print test summary"""
        print(f"\n{'='*70}")
        print("Test Summary")
        print(f"{'='*70}")
        
        for result in self.results:
            print(f"\nTest: {result['num_clients']} clients @ {result['packet_rate']} pps")
            print(f"  Expected Packets: {result['total_expected_packets']}")
            print(f"  Status: {result['status']}")
    
    def save_results(self, filename='performance_results.json'):
        """Save results to JSON file"""
        with open(filename, 'w') as f:
            json.dump(self.results, f, indent=2)
        print(f"\nResults saved to {filename}")

def main():
    parser = argparse.ArgumentParser(description='Telemetry System Performance Evaluator')
    parser.add_argument('--server', default='127.0.0.1', help='Server host')
    parser.add_argument('--port', type=int, default=5000, help='Server port')
    parser.add_argument('--test', choices=['single', 'stress', 'throughput', 'loss', 'all'], 
                       default='single', help='Test type to run')
    parser.add_argument('--clients', type=int, default=10, help='Number of clients')
    parser.add_argument('--rate', type=int, default=100, help='Packets per second')
    parser.add_argument('--duration', type=int, default=30, help='Test duration')
    
    args = parser.parse_args()
    
    evaluator = PerformanceEvaluator(args.server, args.port)
    
    try:
        if args.test == 'single':
            evaluator.run_test(args.clients, args.rate, args.duration)
        elif args.test == 'stress':
            evaluator.run_stress_test(max_clients=50)
        elif args.test == 'throughput':
            evaluator.run_throughput_test(num_clients=args.clients)
        elif args.test == 'loss':
            evaluator.run_loss_tolerance_test(num_clients=args.clients)
        elif args.test == 'all':
            evaluator.run_throughput_test(num_clients=5)
            evaluator.run_stress_test(max_clients=50)
            evaluator.run_loss_tolerance_test(num_clients=10)
    except KeyboardInterrupt:
        print("\nEvaluation interrupted by user. Saving collected results so far...")
    finally:
        evaluator.print_summary()
        evaluator.save_results()

if __name__ == '__main__':
    main()
