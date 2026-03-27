import socket
import time
import random
import struct
import argparse

class TelemetryClient:
    def __init__(self, server_host, server_port, client_id, packet_rate=100, packet_loss=0):
        self.server_host = server_host
        self.server_port = server_port
        self.client_id = client_id
        self.packet_rate = packet_rate
        self.packet_loss = packet_loss

        self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

        self.sequence = 0
        self.packets_sent = 0
        self.packets_dropped = 0
        self.running = False

    def should_drop_packet(self):
        return random.random() < (self.packet_loss / 100.0)

    def generate_telemetry_data(self):
        cpu = 20 + random.random() * 60
        memory = 40 + random.random() * 40
        return cpu, memory

    def send_packet(self):
        if self.should_drop_packet():
            self.packets_dropped += 1
            self.sequence += 1
            return

        try:
            cpu, memory = self.generate_telemetry_data()
            timestamp = time.time()

            # Packet structure (28 bytes total)
            data = struct.pack('!I d d d', self.sequence, timestamp, cpu, memory)

            self.socket.sendto(data, (self.server_host, self.server_port))

            self.packets_sent += 1
            self.sequence += 1

        except Exception as e:
            print(f"Error sending packet: {e}")

    def start(self):
        self.running = True
        interval = 1.0 / self.packet_rate

        print(f"Client {self.client_id} sending to {self.server_host}:{self.server_port}")

        last_report = time.time()

        try:
            while self.running:
                self.send_packet()
                time.sleep(interval)

                # Print stats every 10 seconds
                if time.time() - last_report >= 10:
                    print(f"[{self.client_id}] Sent: {self.packets_sent}, Dropped: {self.packets_dropped}")
                    self.packets_sent = 0
                    last_report = time.time()

        except KeyboardInterrupt:
            self.stop()

    def stop(self):
        self.running = False
        self.socket.close()
        print(f"Client {self.client_id} stopped.")


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument('--server', default='localhost')
    parser.add_argument('--port', type=int, default=5000)
    parser.add_argument('--id', default='client_1')
    parser.add_argument('--rate', type=int, default=100)
    parser.add_argument('--loss', type=float, default=0)

    args = parser.parse_args()

    client = TelemetryClient(
        args.server,
        args.port,
        args.id,
        args.rate,
        args.loss
    )

    client.start()


if __name__ == "__main__":
    main()