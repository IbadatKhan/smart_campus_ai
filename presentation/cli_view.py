"""
Module: presentation.cli_view
Description: Presentation Layer (CLI Form & Interactive Terminal UI).
Provides clean prompts, formatted ASCII tables, and pre-set test scenarios.
Contains ZERO mathematical algorithms or graph representations.
"""

from typing import Optional
from core.core_facade import CoreFacade
from core.models import UniversalRequest, FinalResponse


class InteractiveCampusCLI:
    """
    Presentation Layer Controller:
    Communicates ONLY with CoreFacade (Master Facade 1).
    Collects user inputs into UniversalRequest DTOs and renders FinalResponse.
    """

    def __init__(self, core_facade: CoreFacade) -> None:
        """
        Initializes the CLI controller with the core system facade.
        """
        self.facade = core_facade

    def start(self) -> None:
        """
        Main interactive loop for the campus command-line interface.
        Displays menus, accepts user inputs, and delegates actions.
        """
        while True:
            self._print_header()
            print("  1. Submit Custom Campus Request")
            print("  2. Run Pre-Set Test Scenarios (Canonical SRS Test Suite)")
            print("  3. Run 9-Algorithm Pathfinding Benchmark Suite")
            print("  4. Launch Graphical Campus Map Window (Tkinter GUI)")
            print("  5. Exit")
            print("=" * 65)

            choice = input("\nSelect an option [1-5]: ").strip()
            if choice == "1":
                self._handle_custom_request()
            elif choice == "2":
                self._handle_preset_scenarios()
            elif choice == "3":
                self._handle_benchmark()
            elif choice == "4":
                self._handle_gui_launch()
            elif choice == "5":
                print("\nExiting Smart Campus AI System. Goodbye!")
                break
            else:
                print("\n[!] Invalid choice. Please select an option between 1 and 5.")
            input("\nPress Enter to return to main menu...")

    def _print_header(self) -> None:
        """
        Prints the ASCII header banner for the Smart Campus AI application.
        """
        print("\n" + "=" * 65)
        print("     SMART CAMPUS AI DECISION SUPPORT & AUTOMATION SYSTEM")
        print("          FAST-NUCES Fall 2026 - AI Lab Capstone")
        print("=" * 65)

    def _prompt_int(self, prompt_text: str, default: int, min_val: int = 1, max_val: int = 10) -> int:
        """
        Prompts user for integer input with bounds validation to avoid accepting incorrect data.
        Complies with Handout Page 2 (add exceptions where required to avoid accepting incorrect data).
        """
        while True:
            raw = input(f"{prompt_text} [{min_val}-{max_val}, default {default}]: ").strip()
            if not raw:
                return default
            try:
                val = int(raw)
                if min_val <= val <= max_val:
                    return val
                print(f"[!] Error: Value must be between {min_val} and {max_val}. Please re-enter.")
            except ValueError:
                print(f"[!] Error: Non-numeric input '{raw}'. Please enter an integer between {min_val} and {max_val}.")

    def _handle_custom_request(self) -> None:
        """
        Collects structured form input fields tailored to the chosen request type.
        Builds a UniversalRequest DTO and dispatches it through CoreFacade.
        Complies with Handout Section 1 (CLI-Based Structured Form) and Section 2.
        """
        print("\n--- Submit Custom Campus Request (Structured Form) ---")
        name = input("Enter Name [default: Ali]: ").strip() or "Ali"

        print("Roles: [1] student  [2] instructor  [3] staff")
        r_choice = input("Select Role [1-3, default 1]: ").strip()
        role = {"1": "student", "2": "instructor", "3": "staff"}.get(r_choice, "student")

        print("\nRequest Types:")
        print("  [1] Navigation_Only")
        print("  [2] Eligibility_Check")
        print("  [3] Booking_or_Scheduling")
        print("  [4] Urgent_Service_Request")
        print("  [5] Full_Service_Request")
        t_choice = input("Select Request Type [1-5, default 5]: ").strip()
        req_types = {
            "1": "Navigation_Only",
            "2": "Eligibility_Check",
            "3": "Booking_or_Scheduling",
            "4": "Urgent_Service_Request",
            "5": "Full_Service_Request"
        }
        req_type = req_types.get(t_choice, "Full_Service_Request")

        curr_loc = "Hostel"
        dest = "AI_Lab"
        category = "AI_Lab_Support"
        query_str = ""
        preferred_slot = 2
        group_id = ""
        sev = 5
        time_sens = 5
        crowd = 5
        desc = ""

        if req_type == "Navigation_Only":
            curr_loc = input("Current Location [default: Hostel]: ").strip() or "Hostel"
            dest = input("Destination Landmark [default: AI_Lab]: ").strip() or "AI_Lab"

        elif req_type == "Eligibility_Check":
            print("\nEnter FOL query predicate:")
            print("Examples: UsesLab(DrKhan, Lab1), Eligible(Ali, AI), UsesLab(Ali, Lab1)")
            query_str = input("Query [default: UsesLab(DrKhan, Lab1)]: ").strip() or "UsesLab(DrKhan, Lab1)"

        elif req_type == "Booking_or_Scheduling":
            print("\nCategories: [1] AI_Lab_Support  [2] Viva_Scheduling  [3] Access_Request")
            c_choice = input("Select Category [1-3, default 1]: ").strip()
            category = {"1": "AI_Lab_Support", "2": "Viva_Scheduling", "3": "Access_Request"}.get(c_choice, "AI_Lab_Support")
            curr_loc = input("Current Location [default: Hostel]: ").strip() or "Hostel"
            preferred_slot = self._prompt_int("Preferred Slot", default=2, min_val=1, max_val=4)
            if category == "Viva_Scheduling":
                group_id = input("Group ID for Viva (e.g. G1 to G6, default G4): ").strip().upper() or "G4"

        elif req_type in ["Urgent_Service_Request", "Full_Service_Request"]:
            print("\nCategories: [1] AI_Lab_Support  [2] Maintenance  [3] Emergency_Help")
            c_choice = input("Select Category [1-3, default 1]: ").strip()
            category = {"1": "AI_Lab_Support", "2": "Maintenance", "3": "Emergency_Help"}.get(c_choice, "AI_Lab_Support")
            curr_loc = input("Current Location [default: Hostel]: ").strip() or "Hostel"
            dest = input("Destination Landmark [default: AI_Lab]: ").strip() or "AI_Lab"
            preferred_slot = self._prompt_int("Preferred Slot", default=2, min_val=1, max_val=4)

            sev = self._prompt_int("Severity", default=8 if req_type == "Full_Service_Request" else 9, min_val=1, max_val=10)
            time_sens = self._prompt_int("Time Sensitivity", default=9 if req_type == "Full_Service_Request" else 10, min_val=1, max_val=10)
            crowd = self._prompt_int("Crowd Level", default=5, min_val=1, max_val=10)
            desc = input("Description Note (optional): ").strip()

        # Build UniversalRequest with dynamic ID
        import time
        req_id = f"REQ-{int(time.time()) % 10000:04d}"
        req = UniversalRequest(
            request_id=req_id,
            name=name,
            role=role,
            request_type=req_type,
            category=category,
            current_location=curr_loc,
            destination=dest,
            preferred_slot=preferred_slot,
            group_id=group_id,
            severity=sev,
            time_sensitivity=time_sens,
            crowd_level=crowd,
            query=query_str,
            description_note=desc
        )

        print("\n[+] Dispatching request through CoreFacade...")
        response = self.facade.execute(req)
        self.render_response(response)

    def _handle_preset_scenarios(self) -> None:
        """
        Executes pre-configured canonical test scenarios demonstrating each pipeline.
        Complies with Handout Sections 9, 10, 11 (Pages 44-51).
        """
        print("\n--- Canonical Pre-Set Test Scenarios (from Handouts & SRS) ---")
        print("  [1] Ali: Full Service Request (AI Lab Support, Slot Conflict -> Slot 3, Route)")
        print("  [2] Dr. Khan: Instructor Lab Access Verification (FOL Query -> Entailed)")
        print("  [3] Sara: Prerequisite Missing (Security Gatekeeper Rejection Test)")
        print("  [4] Group G4: 6-Group Viva Timetable CSP Solver (MRV, Degree, LCV, FC)")
        print("  [5] Guest: Navigation Only (Main Gate to Cafeteria)")
        print("  [6] Unregistered User: Input Validation Rejection Test")

        s_choice = input("\nSelect scenario [1-6]: ").strip()
        scenarios = {
            "1": UniversalRequest(
                request_id="REQ-101",
                name="Ali",
                role="student",
                request_type="Full_Service_Request",
                category="AI_Lab_Support",
                current_location="Hostel",
                destination="AI_Lab",
                preferred_slot=2,
                severity=8,
                time_sensitivity=9,
                crowd_level=5,
                eligibility_claim=True,
                description_note="Need urgent help before practical evaluation."
            ),
            "2": UniversalRequest(
                request_id="REQ-102",
                name="DrKhan",
                role="instructor",
                request_type="Eligibility_Check",
                category="Access_Request",
                current_location="Admin_Block",
                destination="AI_Lab",
                preferred_slot=1,
                severity=3,
                time_sensitivity=2,
                crowd_level=2,
                query="UsesLab(DrKhan, Lab1)"
            ),
            "3": UniversalRequest(
                request_id="REQ-103",
                name="Sara",
                role="student",
                request_type="Booking_or_Scheduling",
                category="AI_Lab_Support",
                current_location="Library",
                destination="AI_Lab",
                preferred_slot=1,
                severity=4,
                time_sensitivity=4,
                crowd_level=3,
                eligibility_claim=False
            ),
            "4": UniversalRequest(
                request_id="REQ-104",
                name="DrKhan",
                role="instructor",
                request_type="Booking_or_Scheduling",
                category="Viva_Scheduling",
                current_location="Admin_Block",
                destination="Exam_Hall",
                preferred_slot=2,
                group_id="G4",
                severity=4,
                time_sensitivity=5,
                crowd_level=3
            ),
            "5": UniversalRequest(
                request_id="REQ-105",
                name="Guest",
                role="student",
                request_type="Navigation_Only",
                category="Access_Request",
                current_location="Main_Gate",
                destination="Cafeteria",
                preferred_slot=1,
                severity=1,
                time_sensitivity=1,
                crowd_level=2
            ),
            "6": UniversalRequest(
                request_id="REQ-106",
                name="Intruder",
                role="unregistered",
                request_type="Full_Service_Request",
                category="Access_Request",
                current_location="Hostel",
                destination="Admin_Block",
                preferred_slot=9,
                severity=5,
                time_sensitivity=5,
                crowd_level=5
            )
        }

        req = scenarios.get(s_choice)
        if not req:
            print("[!] Invalid scenario choice.")
            return

        print(f"\n[+] Executing Scenario '{req.request_id}' ({req.request_type})...")
        response = self.facade.execute(req)
        self.render_response(response)

    def _handle_benchmark(self) -> None:
        """
        Runs the 9-algorithm pathfinding benchmark between two landmarks.
        Displays comparative cost, hop count (steps), expanded nodes, and runtime in ms.
        """
        print("\n--- 9-Algorithm Pathfinding Benchmark Suite ---")
        start = input("Start Landmark [default: Main_Gate]: ").strip() or "Main_Gate"
        goal = input("Goal Landmark [default: AI_Lab]: ").strip() or "AI_Lab"

        print(f"\n[+] Running benchmark comparison from '{start}' to '{goal}'...")
        results = self.facade.run_navigation_benchmark(start, goal)

        print("\n" + "-" * 80)
        print(f"{'Algorithm':<36} | {'Cost':<6} | {'Hops':<6} | {'Expanded':<10} | {'Time (ms)':<10}")
        print("-" * 80)
        for algo, res in results.items():
            hops_count = max(0, len(res.path) - 1) if res.path else 0
            print(f"{algo:<36} | {res.total_cost:<6.1f} | {hops_count:<6} | {res.nodes_expanded:<10} | {res.execution_time_ms:<10.3f}")
        print("-" * 80)

    def _handle_gui_launch(self) -> None:
        """
        Launches the advanced Tkinter graphical canvas window for visual navigation.
        """
        try:
            from presentation.gui_advanced import launch_gui
            print("\n[+] Opening Graphical Campus Map Window...")
            launch_gui(self.facade)
        except Exception as e:
            print(f"\n[!] Error launching GUI: {str(e)}")

    def render_response(self, response: FinalResponse) -> None:
        """
        Renders a standardized ASCII Decision Card summarizing the multi-module output.
        Complies with Handout Section 6 response templates (Pages 13-15).
        """
        banner_map = {
            "accepted": " [ACCEPTED] ",
            "completed": " [COMPLETED] ",
            "answered": " [ANSWERED] ",
            "rejected": " [REJECTED] "
        }
        status_banner = banner_map.get(response.decision, f" [{response.decision.upper()}] ")
        print("\n" + "=" * 65)
        print(f" DECISION RESULT: {status_banner}")
        print(f" Request ID: {response.request_id}")
        print("=" * 65)

        if response.router_output:
            ro = response.router_output
            print(f" • Router Pipeline      : {' -> '.join(ro.selected_pipeline)}")

        if response.priority:
            p = response.priority
            print(f" • Urgency (Perceptron) : {p.binary_priority.upper()}")
            print(f" • Priority (MLP Model) : {p.final_priority.upper()} (Confidence: {p.confidence * 100:.1f}%)")

        if response.eligibility:
            e = response.eligibility
            status = "AUTHORIZED" if e.allowed else "ACCESS DENIED"
            print(f" • Gatekeeper Logic     : {status} (Entailed: {e.entailed})")
            print(f"   Reason               : {e.explanation}")
            if e.deduction_trace:
                print("   Deduction Trace      :")
                for idx, step in enumerate(e.deduction_trace, 1):
                    print(f"     {idx}. {step}")

        if response.assignment:
            a = response.assignment
            slot_text = f"Slot {a.assigned_slot}" if a.assigned_slot is not None else "None"
            print(f" • CSP Room Allocated   : {a.assigned_room} ({slot_text})")
            if a.notes:
                print(f"   Notes                : {a.notes}")
            if a.timetable and len(a.timetable) > 1:
                tt_summary = ", ".join(f"{k}:Slot {v}" for k, v in sorted(a.timetable.items()))
                print(f"   Full Timetable       : {tt_summary}")

        if response.route and response.route.path:
            r = response.route
            print(f" • Navigation Engine    : {r.algorithm_used}")
            print(f"   Optimal Route        : {' -> '.join(r.path)}")
            hops_val = max(0, len(r.path) - 1)
            print(f"   Walking Cost         : {r.total_cost:.1f} km ({hops_val} hops, {r.steps} steps)")

        print("-" * 65)
        print(f" Summary: {response.message}")
        print("=" * 65)
