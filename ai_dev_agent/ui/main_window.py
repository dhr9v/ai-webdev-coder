import customtkinter as ctk
import threading
import sys
import os
from core.gemini_client import GeminiClient
from core.file_manager import FileManager
from core.terminal_runner import TerminalRunner
from core.memory import MemoryManager
from agent.planner import Planner
from agent.executor import Executor
from agent.debugger import Debugger
from agent.editor import Editor

class AIApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Autonomous AI Web Dev Agent")
        self.geometry("1000x700")

        # Initialize core components
        try:
            self.gemini = GeminiClient()
        except ValueError as e:
            print(f"Error: {e}")
            sys.exit(1)
            
        self.file_manager = FileManager()
        self.terminal_runner = TerminalRunner()
        self.memory = MemoryManager()
        
        # Initialize agents
        self.planner = Planner(self.gemini)
        self.executor = Executor(self.gemini, self.file_manager, self.terminal_runner)
        self.debugger = Debugger(self.gemini, self.file_manager, self.terminal_runner)
        self.editor = Editor(self.gemini, self.file_manager)

        self._setup_ui()

    def _setup_ui(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Sidebar
        self.sidebar = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar_label = ctk.CTkLabel(self.sidebar, text="Projects", font=ctk.CTkFont(size=20, weight="bold"))
        self.sidebar_label.grid(row=0, column=0, padx=20, pady=(20, 10))

        # Main Area
        self.main_frame = ctk.CTkFrame(self)
        self.main_frame.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(1, weight=1)

        # Prompt Input
        self.entry = ctk.CTkEntry(self.main_frame, placeholder_text="Describe your project (e.g., 'Create a modern React dashboard')")
        self.entry.grid(row=0, column=0, padx=20, pady=20, sticky="ew")
        self.run_button = ctk.CTkButton(self.main_frame, text="Generate Project", command=self._start_task)
        self.run_button.grid(row=0, column=1, padx=20, pady=20)

        # Log Output
        self.log_output = ctk.CTkTextbox(self.main_frame, font=("Consolas", 12))
        self.log_output.grid(row=1, column=0, columnspan=2, padx=20, pady=20, sticky="nsew")

    def log(self, message: str):
        self.log_output.insert("end", message + "\n")
        self.log_output.see("end")

    def _start_task(self):
        prompt = self.entry.get()
        if not prompt: return
        
        self.run_button.configure(state="disabled")
        self.log(f"Starting Project: {prompt}")
        
        thread = threading.Thread(target=self._run_agent_loop, args=(prompt,))
        thread.start()

    def _run_agent_loop(self, prompt: str):
        try:
            # Step 1: Planning
            self.log("Planning project structure...")
            plan = self.planner.plan_project(prompt)
            if "error" in plan:
                self.log(f"Planning Error: {plan['error']}")
                return

            project_name = plan["project_name"]
            self.log(f"Project Name: {project_name}")
            
            # Step 2: Generation & Execution
            self.log("Generating files and running setup...")
            self.executor.execute_plan(plan, on_progress=self.log)
            
            # Step 3: Launch
            start_cmd = plan.get("start_command")
            if start_cmd:
                self.log(f"Launching project with: {start_cmd}")
                project_path = str(self.file_manager.base_dir / project_name)
                
                # Start dev server and monitor output
                self.terminal_runner.start_process(project_name, start_cmd, project_path, on_output=self.log)
            
            self.log("Success! Project is running.")
            
        except Exception as e:
            self.log(f"Critical Error: {str(e)}")
        finally:
            self.run_button.configure(state="normal")

if __name__ == "__main__":
    app = AIApp()
    app.mainloop()
