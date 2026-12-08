#!/usr/bin/env python3
import os
import socket
import json
import threading
import queue
import time

class HandTrackerClient:
    def __init__(self, socket_path="/tmp/hand_tracker.sock", debug=False):
        """
        Initializes the background Unix Domain Socket listener for the hand tracker.

        Args:
            socket_path (str): Path to the IPC Unix socket file.
            debug (bool): Print every received JSON payload.
        """
        self.socket_path = socket_path
        self.debug = bool(debug)
        self.data_queue = queue.Queue()
        self._state_lock = threading.Lock()
        self._latest_state = None
        self.running = True

        # Start the background listener daemon thread
        self.thread = threading.Thread(target=self._listen_loop, daemon=True)
        self.thread.start()

    def _listen_loop(self):
        """Internal background loop that accepts connections and reads streaming JSON payloads."""
        while self.running:
            # Clean up any stale socket file before binding
            if os.path.exists(self.socket_path):
                try:
                    os.remove(self.socket_path)
                except OSError:
                    pass

            server_sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            try:
                server_sock.bind(self.socket_path)
                # Set permissions so the systemd service user can write to the socket
                os.chmod(self.socket_path, 0o777)
                server_sock.listen(1)

                while self.running:
                    server_sock.settimeout(0.5)
                    try:
                        conn, _ = server_sock.accept()
                    except socket.timeout:
                        continue

                    with conn:
                        conn.settimeout(1.0)
                        buffer = b""
                        while self.running:
                            try:
                                data = conn.recv(4096)
                            except socket.timeout:
                                continue
                            if not data:
                                break

                            buffer += data
                            while b"\n" in buffer:
                                line, buffer = buffer.split(b"\n", 1)
                                if line.strip():
                                    try:
                                        parsed = json.loads(line.decode("utf-8"))
                                        with self._state_lock:
                                            self._latest_state = parsed
                                        self.data_queue.put(parsed)
                                        if self.debug:
                                            print(f"[HAND] Received: {json.dumps(parsed, ensure_ascii=False)}")
                                    except (UnicodeDecodeError, json.JSONDecodeError):
                                        if self.debug:
                                            print("[HAND] Ignored malformed payload")
            except (OSError, ConnectionError) as exc:
                if self.debug:
                    print(f"[HAND] IPC listener error: {exc}")
                time.sleep(0.5)
            finally:
                server_sock.close()
                if os.path.exists(self.socket_path):
                    try:
                        os.remove(self.socket_path)
                    except OSError:
                        pass

    def get_latest_state(self):
        """
        Non-blocking call to fetch the absolute newest hand tracking payload.
        Empties the queue so the game loop always consumes the most recent frame state.

        Returns:
            dict or None: The parsed JSON payload containing hands, gestures, and coordinates.
        """
        latest = None
        drained = 0
        while not self.data_queue.empty():
            try:
                latest = self.data_queue.get_nowait()
                drained += 1
            except queue.Empty:
                break

        if latest is None:
            with self._state_lock:
                latest = self._latest_state

        if self.debug and drained:
            print(f"[HAND] Polled {drained} queued payload(s); newest={latest!r}")
        return latest

    def stop(self):
        """Safely shuts down the background listener thread and cleans up the socket file."""
        self.running = False
        if os.path.exists(self.socket_path):
            try:
                os.remove(self.socket_path)
            except OSError:
                pass
