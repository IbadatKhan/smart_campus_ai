"""
Module: core.core_facade
Description: MASTER FACADE 1 (CoreFacade).
Central orchestrator sitting at Layer 1 <-> Layer 2 boundary.
Coordinates the 5 Canonical Pipelines with fail-fast early exit rejections.
"""

from typing import Dict, List, Tuple, Optional
from core.contracts import IAIEngineFacade
from core.router import RequestRouter
from core.models import (
    UniversalRequest,
    FinalResponse,
    PriorityResult,
    LogicResult,
    CSPResult,
    RouteResult
)


class CoreFacade:
    """
    Master Facade 1:
    Single point of contact for the Presentation Layer (CLI & GUI).
    Coordinates preprocessing, pipeline filtering, and delegates to IAIEngineFacade (Facade 2).
    """

    def __init__(self, router: RequestRouter, ai_facade: IAIEngineFacade) -> None:
        """
        Initializes CoreFacade with the request router and AI engine facade.
        """
        self._router = router
        self._ai = ai_facade

    def execute(self, raw_req: UniversalRequest) -> FinalResponse:
        """
        Executes a user request through active filter chains with fail-fast gatekeeper logic.
        Validates input, runs required AI modules, and returns an aggregated FinalResponse.
        """
        # Stage 1: Preprocessing & Validation
        preprocessed = self._router.process(raw_req)
        if not preprocessed.is_valid:
            return FinalResponse(
                request_id=raw_req.request_id,
                decision="rejected",
                message=preprocessed.error_message or "Validation failed."
            )

        filters = self._router.get_active_filters(preprocessed.request_type)
        priority_res: Optional[PriorityResult] = None
        logic_res: Optional[LogicResult] = None
        csp_res: Optional[CSPResult] = None
        route_res: Optional[RouteResult] = None

        # Stage 2: ANN Priority Estimation (if active)
        if "ANN" in filters:
            priority_res = self._ai.classify_multiclass_priority(preprocessed.feature_vector)

        # Stage 3: Symbolic Logic Gatekeeper (if active)
        if "LOGIC" in filters:
            # If request is an Eligibility_Check with a formal logic query string
            if preprocessed.request_type == "Eligibility_Check" and raw_req.query and raw_req.query.strip():
                logic_res = self._ai.query_fact(raw_req.query.strip())
            else:
                logic_res = self._ai.verify_request_eligibility(
                    user_name=raw_req.name,
                    role=raw_req.role,
                    category=raw_req.category
                )

            # Circuit Breaker: Fail-fast if gatekeeper rejects
            if not logic_res.allowed:
                msg = logic_res.explanation
                if not msg.lower().startswith("access denied"):
                    msg = f"Access Denied: {msg}"
                return FinalResponse(
                    request_id=raw_req.request_id,
                    decision="rejected",
                    priority=priority_res,
                    eligibility=logic_res,
                    message=msg
                )

        # Stage 4: CSP Resource & Timetable Scheduling (if active)
        if "CSP" in filters:
            prio_level = priority_res.final_priority if priority_res else "normal"
            csp_res = self._ai.schedule_service(
                request_id=raw_req.request_id,
                preferred_slot=raw_req.preferred_slot,
                priority_level=prio_level,
                category=raw_req.category,
                group_id=raw_req.group_id
            )
            # Fail-fast if no conflict-free slot exists
            if not csp_res.success:
                return FinalResponse(
                    request_id=raw_req.request_id,
                    decision="rejected",
                    priority=priority_res,
                    eligibility=logic_res,
                    assignment=csp_res,
                    message=f"Scheduling Conflict: {csp_res.notes}"
                )

        # Stage 5: Spatial Graph Navigation (if active)
        if "SEARCH" in filters:
            start_point = raw_req.current_location or "Main_Gate"
            # Target room from CSP assignment, or user destination
            target_point = (csp_res.assigned_room if csp_res and csp_res.assigned_room
                            else raw_req.destination or "AI_Lab")

            route_res = self._ai.compute_route(start_point, target_point)
            if not route_res.path:
                return FinalResponse(
                    request_id=raw_req.request_id,
                    decision="rejected",
                    priority=priority_res,
                    eligibility=logic_res,
                    assignment=csp_res,
                    route=route_res,
                    message=f"Navigation Error: No viable path from '{start_point}' to '{target_point}'."
                )

        # Canonical decision label matching Handout Section 6 (Pages 13-15)
        decision_label = "accepted"
        if preprocessed.request_type == "Navigation_Only":
            decision_label = "completed"
        elif preprocessed.request_type == "Eligibility_Check":
            decision_label = "answered"

        # Build Accepted Unified Response
        success_msg = self._build_success_message(raw_req, csp_res, route_res, logic_res)
        router_out = self._router.get_router_output(raw_req)

        return FinalResponse(
            request_id=raw_req.request_id,
            decision=decision_label,
            priority=priority_res,
            eligibility=logic_res,
            assignment=csp_res,
            route=route_res,
            router_output=router_out,
            message=success_msg
        )

    def compute_route(self, start: str, goal: str, graph_type: str = "weighted") -> RouteResult:
        """
        Directly computes the optimal navigation route between two landmarks.
        """
        return self._ai.compute_route(start, goal, graph_type)

    def run_navigation_benchmark(self, start: str, goal: str):
        """
        Runs the 9-algorithm benchmark suite through the AI facade.
        Returns comparative performance metrics for curriculum search algorithms.
        """
        return self._ai.run_benchmark(start, goal)

    def get_landmark_coordinates(self) -> Dict[str, Tuple[float, float]]:
        """Returns 2D Cartesian coordinates for campus landmarks through the facade."""
        if hasattr(self._ai, 'get_landmark_coordinates'):
            return self._ai.get_landmark_coordinates()
        return {}

    def get_map_edges(self) -> List[Tuple[str, str, float]]:
        """Returns campus walking pathway edges through the facade."""
        if hasattr(self._ai, 'get_map_edges'):
            return self._ai.get_map_edges()
        return []

    def _build_success_message(
        self,
        req: UniversalRequest,
        csp: Optional[CSPResult],
        route: Optional[RouteResult],
        logic: Optional[LogicResult] = None
    ) -> str:
        """
        Builds user-facing response message matching Handout Section 6 formats.
        """
        if req.request_type == "Navigation_Only":
            return "Best route generated successfully."
        if req.request_type == "Eligibility_Check":
            return "Eligibility query answered successfully."
        if req.request_type == "Booking_or_Scheduling":
            return "Booking assigned successfully."
        if req.request_type == "Full_Service_Request":
            if csp and route:
                return (
                    f"Your request has been accepted. You are assigned {csp.assigned_room} "
                    f"in slot {csp.assigned_slot}. Please follow the recommended route."
                )
        if csp:
            return f"Your request has been accepted. Assigned {csp.assigned_room} in slot {csp.assigned_slot}."
        return f"Request '{req.request_id}' successfully processed."
