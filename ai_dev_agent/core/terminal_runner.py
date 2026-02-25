import subprocess
import os
import threading
import sys
import webbrowser
import re
from typing import Optional, Callable

class TerminalRunner:
    def __init__(self):
        self.processes = {}

    def run_command(self, command: str, cwd: str, on_output: Optional[Callable[[str], None]] = None, timeout: Optional[int] = 300) -> dict:
        """Executes a command synchronously and returns output."""
        try:
            process = subprocess.Popen(
                command,
                cwd=cwd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                shell=True,
                text=True,
                bufsize=1,
                universal_newlines=True
            )
            
            stdout_lines = []
            stderr_lines = []
            
            # Start threads to read stdout and stderr to prevent deadlocks
            def read_stream(stream, callback, lines_list, prefix=""):
                for line in iter(stream.readline, ""):
                    lines_list.append(line)
                    if callback:
                        callback(f"{prefix}{line.strip()}")
            
            t1 = threading.Thread(target=read_stream, args=(process.stdout, on_output, stdout_lines))
            t2 = threading.Thread(target=read_stream, args=(process.stderr, on_output, stderr_lines, "ERROR: "))
            
            t1.start()
            t2.start()
            
            try:
                process.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                process.kill()
                stderr_lines.append(f"\nERROR: Command timed out after {timeout} seconds.")
                if on_output:
                    on_output(f"ERROR: Command timed out after {timeout} seconds.")
            
            t1.join(timeout=5)
            t2.join(timeout=5)
            
            return {
                "success": process.returncode == 0,
                "stdout": "".join(stdout_lines),
                "stderr": "".join(stderr_lines),
                "returncode": process.returncode
            }
        except Exception as e:
            return {"success": False, "stdout": "", "stderr": str(e), "returncode": -1}

    def start_process(self, process_id: str, command: str, cwd: str, on_output: Optional[Callable[[str], None]] = None):
        """Starts a long-running process (like a dev server) in a separate thread."""
        if process_id in self.processes:
            self.stop_process(process_id)

        def run():
            proc = subprocess.Popen(
                command,
                cwd=cwd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                shell=True,
                text=True
            )
            self.processes[process_id] = proc
            
            url_opened = False
            # URL regex for localhost/127.0.0.1
            url_pattern = re.compile(r"http://(?:localhost|127\.0\.0\.1):\d+")

            # Non-blocking stream reader
            for line in iter(proc.stdout.readline, ""):
                if on_output:
                    on_output(line)
                
                # Try to detect URL and open browser once
                if not url_opened:
                    match = url_pattern.search(line)
                    if match:
                        url = match.group(0)
                        webbrowser.open(url)
                        url_opened = True
            
            for line in iter(proc.stderr.readline, ""):
                if on_output:
                    on_output(f"ERROR: {line}")
            
            proc.stdout.close()
            proc.stderr.close()

        thread = threading.Thread(target=run, daemon=True)
        thread.start()

    def stop_process(self, process_id: str):
        """Stops a running process."""
        if process_id in self.processes:
            proc = self.processes[process_id]
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
            del self.processes[process_id]

    def stop_all(self):
        """Stops all tracked processes."""
        ids = list(self.processes.keys())
        for pid in ids:
            self.stop_process(pid)
