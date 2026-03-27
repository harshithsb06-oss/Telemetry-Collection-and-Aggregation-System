import socket
import struct
import threading
import time

class TelemetryServer:
    def __init__(self, host='0.0.0.0', port=5000):
        self.host = host
        self.port = port
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

        self.client_stats = {}
        self.lock = threading.Lock()
        self.running = False

    def process_packet(self, data, addr):
        # ✅ Validate packet size (IMPORTANT FIX)
        if len(data) != 28:
            print(f"Invalid packet size from {addr}")
            return

        try:
            # Unpack packet
            sequence = struct.unpack('!I', data[0:4])[0]
            timestamp = struct.unpack('!d', data[4:12])[0]
            cpu = struct.unpack('!d', data[12:20])[0]
            memory = struct.unpack('!d', data[20:28])[0]

            client_id = f"{addr[0]}:{addr[1]}"

            with self.lock:
                if client_id not in self.client_stats:
                    self.client_stats[client_id] = {
                        'last_seq': -1,
                        'total': 0,
                        'lost': 0
                    }

                stats = self.client_stats[client_id]

                # Packet loss calculation
                if stats['last_seq'] != -1:
                    expected = stats['last_seq'] + 1
                    if sequence > expected:
                        stats['lost'] += (sequence - expected)

                stats['last_seq'] = sequence
                stats['total'] += 1

        except Exception as e:
            print(f"Error processing packet from {addr}: {e}")

    def start(self):
        # ✅ Bind to all interfaces (IMPORTANT FOR MULTI-DEVICE)
        self.socket.bind((self.host, self.port))
        self.running = True

        print(f"Server running on {self.host}:{self.port}")

        threading.Thread(target=self.print_stats, daemon=True).start()

        while self.running:
            try:
                data, addr = self.socket.recvfrom(1024)
                self.process_packet(data, addr)
            except Exception as e:
                print(f"Error receiving data: {e}")

    def print_stats(self):
        while self.running:
            time.sleep(5)
            with self.lock:
                print("\n===== SERVER STATS =====")
                print(f"Active Clients: {len(self.client_stats)}")

                for client, stats in self.client_stats.items():
                    total = stats['total']
                    lost = stats['lost']
                    loss_rate = (lost / total * 100) if total > 0 else 0

                    print(f"{client} → Total: {total}, Lost: {lost}, Loss%: {loss_rate:.2f}")

                print("========================\n")


if __name__ == "__main__":
    server = TelemetryServer()
    server.start()