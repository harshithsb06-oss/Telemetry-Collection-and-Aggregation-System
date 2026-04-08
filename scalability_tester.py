import subprocess
import time
import argparse
import sys
import psutil
import os

class ScalabilityTester:
    def __init__(
        self,
        server_host,
        server_port,
        num_clients,
        packet_rate,
        packet_loss,
        use_dtls=False,
        certfile=None,
        keyfile=None,
        cafile=None,
        insecure=False,
    ):
        """Initialize scalability tester"""
        self.server_host = server_host
        self.server_port = server_port
        self.num_clients = 2
        self.packet_rate = packet_rate
        self.packet_loss = packet_loss
        self.use_dtls = use_dtls
        self.certfile = certfile
        self.keyfile = keyfile
        self.cafile = cafile
        self.insecure = insecure
        self.client_processes = []
        self.start_time = None

        if num_clients != 2:
            print(f"Requested {num_clients} clients, but this test is fixed to 2 clients.")

        if self.use_dtls and (not self.certfile or not self.keyfile):
            raise ValueError("DTLS mode requires --certfile and --keyfile.")
        
    def start_server(self):
        """Start the telemetry server"""
        print(f"Starting telemetry server on {self.server_host}:{self.server_port}...")
        server_cmd = [
            sys.executable,
            'telemetry_server.py',
            '--host', self.server_host,
            '--port', str(self.server_port),
        ]
        if self.use_dtls:
            server_cmd.extend(['--dtls', '--certfile', self.certfile, '--keyfile', self.keyfile])
            if self.cafile:
                server_cmd.extend(['--cafile', self.cafile])

        self.server_process = subprocess.Popen(
            server_cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        time.sleep(2)  # Wait for server to start
        print("Server started.")
    
    def start_clients(self):
        """Start multiple telemetry clients"""
        print(f"Starting {self.num_clients} clients...")
        
        for i in range(self.num_clients):
            client_id = f"client_{i+1}"
            cmd = [
                sys.executable, 'telemetry_client.py',
                '--server', self.server_host,
                '--port', str(self.server_port),
                '--id', client_id,
                '--rate', str(self.packet_rate),
                '--loss', str(self.packet_loss)
            ]

            if self.use_dtls:
                cmd.append('--dtls')
                if self.cafile:
                    cmd.extend(['--cafile', self.cafile])
                if self.insecure:
                    cmd.append('--insecure')
            
            process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            self.client_processes.append(process)
            
            if (i + 1) % 10 == 0:
                print(f"  Started {i+1} clients...")
            
            # Stagger client starts slightly
            time.sleep(0.05)
        
        print(f"All {self.num_clients} clients started.")
        self.start_time = time.time()
    
    def monitor_system(self):
        """Monitor system resource usage"""
        print(f"\n{'='*70}")
        print("System Resource Monitoring")
        print(f"{'='*70}")
        
        try:
            process = psutil.Process(self.server_process.pid)
            while True:
                time.sleep(5)
                
                # Server stats
                try:
                    cpu_percent = process.cpu_percent(interval=1)
                    memory_info = process.memory_info()
                    memory_mb = memory_info.rss / 1024 / 1024
                    
                    print(f"\nServer - CPU: {cpu_percent:.1f}%, Memory: {memory_mb:.1f} MB")
                except:
                    pass
                
                # System stats
                system_cpu = psutil.cpu_percent(interval=1)
                system_memory = psutil.virtual_memory()
                
                print(f"System - CPU: {system_cpu:.1f}%, Memory: {system_memory.percent:.1f}%")
                
        except KeyboardInterrupt:
            pass
    
    def run(self, duration=60):
        """Run the scalability test"""
        print(f"\nScalability Test Configuration:")
        print(f"  Clients: {self.num_clients}")
        print(f"  Packet Rate: {self.packet_rate} pps per client")
        print(f"  Total Rate: ~{self.num_clients * self.packet_rate} pps")
        print(f"  Packet Loss: {self.packet_loss}%")
        print(f"  Protocol: {'DTLS' if self.use_dtls else 'UDP'}")
        print(f"  Duration: {duration}s")
        print()
        
        self.start_server()
        self.start_clients()
        
        # Run monitoring in background
        import threading
        monitor_thread = threading.Thread(target=self.monitor_system, daemon=True)
        monitor_thread.start()
        
        try:
            print(f"Test running for {duration} seconds...\n")
            time.sleep(duration)
        except KeyboardInterrupt:
            print("\n\nTest interrupted by user.")
        
        self.stop()
    
    def stop(self):
        """Stop all processes"""
        print("\nStopping clients...")
        for process in self.client_processes:
            try:
                process.terminate()
                process.wait(timeout=2)
            except:
                process.kill()
        
        print("Stopping server...")
        try:
            self.server_process.terminate()
            self.server_process.wait(timeout=2)
        except:
            self.server_process.kill()
        
        if self.start_time:
            duration = time.time() - self.start_time
            total_rate = self.num_clients * self.packet_rate
            print(f"\nTest Results:")
            print(f"  Duration: {duration:.1f}s")
            print(f"  Expected Packets: {int(total_rate * duration)}")
            print(f"  Clients: {self.num_clients}")
        
        print("All processes stopped.")

def main():
    parser = argparse.ArgumentParser(description='Telemetry System Scalability Tester')
    parser.add_argument('--server', default='127.0.0.1', help='Server host (default: 127.0.0.1)')
    parser.add_argument('--port', type=int, default=5000, help='Server port (default: 5000)')
    parser.add_argument('--clients', type=int, default=2, help='Number of clients (fixed to 2 for this scenario)')
    parser.add_argument('--rate', type=int, default=100, help='Packets per second per client (default: 100)')
    parser.add_argument('--loss', type=float, default=0, help='Packet loss % (default: 0)')
    parser.add_argument('--duration', type=int, default=60, help='Test duration in seconds (default: 60)')
    parser.add_argument('--dtls', action='store_true', help='Use DTLS for secure client/server communication')
    parser.add_argument('--certfile', default=None, help='Server certificate PEM file (required for DTLS)')
    parser.add_argument('--keyfile', default=None, help='Server private key PEM file (required for DTLS)')
    parser.add_argument('--cafile', default=None, help='CA certificate file for DTLS server validation')
    parser.add_argument('--insecure', action='store_true', help='Disable DTLS certificate validation in clients')
    
    args = parser.parse_args()
    
    tester = ScalabilityTester(
        server_host=args.server,
        server_port=args.port,
        num_clients=args.clients,
        packet_rate=args.rate,
        packet_loss=args.loss,
        use_dtls=args.dtls,
        certfile=args.certfile,
        keyfile=args.keyfile,
        cafile=args.cafile,
        insecure=args.insecure,
    )
    
    tester.run(duration=args.duration)

if __name__ == '__main__':
    main()
