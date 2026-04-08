import socket
import struct
import threading
import time
import argparse
import importlib


def create_server_socket(host, port, use_dtls=False, certfile=None, keyfile=None, cafile=None):
    """Create UDP or DTLS server socket and bind it."""
    udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    if not use_dtls:
        udp_socket.bind((host, port))
        return udp_socket

    if not certfile or not keyfile:
        udp_socket.close()
        raise RuntimeError("DTLS server mode requires --certfile and --keyfile.")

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

    cert_reqs = ssl.CERT_REQUIRED if cafile else ssl.CERT_NONE
    secure_socket = ssl.wrap_socket(
        udp_socket,
        server_side=True,
        certfile=certfile,
        keyfile=keyfile,
        ca_certs=cafile,
        cert_reqs=cert_reqs,
        ssl_version=protocol,
    )
    secure_socket.bind((host, port))
    return secure_socket

class TelemetryServer:
    def __init__(self, host='0.0.0.0', port=5000, use_dtls=False, certfile=None, keyfile=None, cafile=None):
        self.host = host
        self.port = port
        self.use_dtls = use_dtls
        self.socket = create_server_socket(
            host,
            port,
            use_dtls=use_dtls,
            certfile=certfile,
            keyfile=keyfile,
            cafile=cafile,
        )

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
                        'lost': 0,
                        'cpu_sum': 0.0,
                        'cpu_min': None,
                        'cpu_max': None,
                        'memory_sum': 0.0,
                        'memory_min': None,
                        'memory_max': None,
                    }

                stats = self.client_stats[client_id]

                # Packet loss calculation
                if stats['last_seq'] != -1:
                    expected = stats['last_seq'] + 1
                    if sequence > expected:
                        stats['lost'] += (sequence - expected)

                stats['last_seq'] = sequence
                stats['total'] += 1
                stats['cpu_sum'] += cpu
                stats['memory_sum'] += memory
                stats['cpu_min'] = cpu if stats['cpu_min'] is None else min(stats['cpu_min'], cpu)
                stats['cpu_max'] = cpu if stats['cpu_max'] is None else max(stats['cpu_max'], cpu)
                stats['memory_min'] = memory if stats['memory_min'] is None else min(stats['memory_min'], memory)
                stats['memory_max'] = memory if stats['memory_max'] is None else max(stats['memory_max'], memory)

        except Exception as e:
            print(f"Error processing packet from {addr}: {e}")

    def start(self):
        self.running = True

        mode = "DTLS" if self.use_dtls else "UDP"
        print(f"Server running on {self.host}:{self.port} via {mode}")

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
                    cpu_avg = (stats['cpu_sum'] / total) if total > 0 else 0.0
                    memory_avg = (stats['memory_sum'] / total) if total > 0 else 0.0
                    cpu_min = stats['cpu_min'] if stats['cpu_min'] is not None else 0.0
                    cpu_max = stats['cpu_max'] if stats['cpu_max'] is not None else 0.0
                    memory_min = stats['memory_min'] if stats['memory_min'] is not None else 0.0
                    memory_max = stats['memory_max'] if stats['memory_max'] is not None else 0.0

                    print(
                        f"{client} -> Total: {total}, Lost: {lost}, Loss%: {loss_rate:.2f}, "
                        f"CPU[min/max/avg]: {cpu_min:.2f}/{cpu_max:.2f}/{cpu_avg:.2f}, "
                        f"Memory[min/max/avg]: {memory_min:.2f}/{memory_max:.2f}/{memory_avg:.2f}"
                    )

                print("========================\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Telemetry UDP/DTLS Server')
    parser.add_argument('--host', default='0.0.0.0', help='Bind address')
    parser.add_argument('--port', type=int, default=5000, help='UDP/DTLS port')
    parser.add_argument('--dtls', action='store_true', help='Enable DTLS listener')
    parser.add_argument('--certfile', default=None, help='Server certificate PEM file (required for DTLS)')
    parser.add_argument('--keyfile', default=None, help='Server private key PEM file (required for DTLS)')
    parser.add_argument('--cafile', default=None, help='CA certificate file to verify client certificates')
    args = parser.parse_args()

    try:
        server = TelemetryServer(
            host=args.host,
            port=args.port,
            use_dtls=args.dtls,
            certfile=args.certfile,
            keyfile=args.keyfile,
            cafile=args.cafile,
        )
    except RuntimeError as exc:
        print(f"Startup error: {exc}")
    else:
        server.start()