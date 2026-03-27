#!/usr/bin/env python3
"""
Quick start script to run common telemetry system scenarios
"""

import subprocess
import sys
import argparse
import time
import os

def run_command(cmd, description):
    """Run a command and print output"""
    print(f"\n{'='*70}")
    print(f"Running: {description}")
    print(f"{'='*70}")
    print(f"Command: {' '.join(cmd)}\n")
    
    subprocess.run(cmd)

def demo_basic():
    """Basic demo: 1 server + 3 clients"""
    print(f"\n{'='*70}")
    print("BASIC DEMO: 1 Server + 3 Clients")
    print(f"{'='*70}")
    
    # Start server
    print("\n1. Starting telemetry server on port 5000...")
    server = subprocess.Popen([sys.executable, 'telemetry_server.py'])
    time.sleep(2)
    
    # Start clients
    clients = []
    configs = [
        ('client_1', 100, 0),
        ('client_2', 150, 0),
        ('client_3', 50, 0),
    ]
    
    print("2. Starting 3 telemetry clients...")
    for client_id, rate, loss in configs:
        cmd = [
            sys.executable, 'telemetry_client.py',
            '--id', client_id,
            '--rate', str(rate),
            '--loss', str(loss)
        ]
        client = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        clients.append(client)
        print(f"   - {client_id}: {rate} pps")
        time.sleep(0.5)
    
    print("\n3. Running for 30 seconds. Watch server output for statistics.")
    print("   Press Ctrl+C to stop.\n")
    
    try:
        time.sleep(30)
    except KeyboardInterrupt:
        print("\n\nDemo interrupted.")
    
    # Cleanup
    print("\n4. Stopping clients and server...")
    for client in clients:
        client.terminate()
    server.terminate()
    
    print("Demo completed.")

def demo_load_test():
    """Load test: 10 clients at high rate"""
    print(f"\n{'='*70}")
    print("LOAD TEST: 10 Clients @ 500 pps each (5000 pps total)")
    print(f"{'='*70}")
    
    run_command(
        [sys.executable, 'scalability_tester.py', 
         '--clients', '10', 
         '--rate', '500', 
         '--duration', '30'],
        "Scalability Tester"
    )

def demo_stress_test():
    """Stress test: Incrementally increasing load"""
    print(f"\n{'='*70}")
    print("STRESS TEST: Progressive load increase")
    print(f"{'='*70}")
    
    run_command(
        [sys.executable, 'performance_evaluator.py',
         '--test', 'stress'],
        "Stress Test (10->20->30->40->50 clients)"
    )

def demo_loss_test():
    """Test packet loss scenarios"""
    print(f"\n{'='*70}")
    print("LOSS TEST: Network reliability scenarios")
    print(f"{'='*70}")
    
    run_command(
        [sys.executable, 'performance_evaluator.py',
         '--test', 'loss',
         '--clients', '5'],
        "Packet Loss Tolerance Test"
    )

def main():
    parser = argparse.ArgumentParser(
        description='Telemetry System Quick Start',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python quickstart.py -demo basic      Run basic demo with 3 clients
  python quickstart.py --demo load      Run load test with 10 clients
  python quickstart.py --demo stress    Run stress test with increasing load
  python quickstart.py --demo loss      Run packet loss scenario test
        """
    )
    
    parser.add_argument('--demo', 
                       choices=['basic', 'load', 'stress', 'loss'],
                       default='basic',
                       help='Demo scenario to run (default: basic)')
    
    args = parser.parse_args()
    
    if args.demo == 'basic':
        demo_basic()
    elif args.demo == 'load':
        demo_load_test()
    elif args.demo == 'stress':
        demo_stress_test()
    elif args.demo == 'loss':
        demo_loss_test()

if __name__ == '__main__':
    main()
