import socket
import time
import random
import struct
import argparse
import importlib


def create_client_socket(server_host, server_port, use_dtls=False, cafile=None, insecure=False):
    """Create UDP or DTLS client socket."""
    udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    if not use_dtls:
        return udp_socket

    try:
        dtls_module = importlib.import_module('dtls')
        do_patch = dtls_module.do_patch
        do_patch()
        import ssl
    except Exception as exc:
        udp_socket.close()
        raise RuntimeError(
            "DTLS backend failed to load. Install a Python-3-compatible DTLS package for your environment."
        ) from exc

    protocol = getattr(ssl, 'PROTOCOL_DTLSv1_2', getattr(ssl, 'PROTOCOL_DTLS', None))
    if protocol is None:
        udp_socket.close()
        raise RuntimeError("This Python/DTLS setup does not expose a DTLS protocol constant.")

    cert_reqs = ssl.CERT_NONE if insecure else (ssl.CERT_REQUIRED if cafile else ssl.CERT_NONE)
    secure_socket = ssl.wrap_socket(
        udp_socket,
        server_side=False,
        cert_reqs=cert_reqs,
        ca_certs=cafile,
        ssl_version=protocol,
    )
    secure_socket.connect((server_host, server_port))
    return secure_socket

class TelemetryClient:
    def __init__(
        self,
        server_host,
        server_port,
        client_id,
        packet_rate=100,
        packet_loss=0,
        use_dtls=False,
        cafile=None,
        insecure=False,
    ):
        self.server_host = server_host
        self.server_port = server_port
        self.client_id = client_id
        self.packet_rate = packet_rate
        self.packet_loss = packet_loss
        self.use_dtls = use_dtls

        self.socket = create_client_socket(
            server_host,
            server_port,
            use_dtls=use_dtls,
            cafile=cafile,
            insecure=insecure,
        )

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

            if self.use_dtls:
                self.socket.send(data)
            else:
                self.socket.sendto(data, (self.server_host, self.server_port))

            self.packets_sent += 1
            self.sequence += 1

        except Exception as e:
            print(f"Error sending packet: {e}")

    def start(self):
        self.running = True
        interval = 1.0 / self.packet_rate

        mode = "DTLS" if self.use_dtls else "UDP"
        print(f"Client {self.client_id} sending to {self.server_host}:{self.server_port} via {mode}")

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
    parser.add_argument('--dtls', action='store_true', help='Use DTLS instead of plain UDP')
    parser.add_argument('--cafile', default=None, help='CA certificate file for DTLS server verification')
    parser.add_argument('--insecure', action='store_true', help='Disable DTLS certificate validation')

    args = parser.parse_args()

    try:
        client = TelemetryClient(
            args.server,
            args.port,
            args.id,
            args.rate,
            args.loss,
            use_dtls=args.dtls,
            cafile=args.cafile,
            insecure=args.insecure,
        )
    except RuntimeError as exc:
        print(f"Startup error: {exc}")
        return

    client.start()


if __name__ == "__main__":
    main()