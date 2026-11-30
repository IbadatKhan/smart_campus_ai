"""
Module: core.router
Description: Request Preprocessing, Schema Validation, 7-D Vector Extraction,
and Canonical Pipeline Routing for the 5 request types.
Complies with Handout Section 4 (Preprocessing) and Section 7 (Router).
"""

import math
from typing import List, Dict, Tuple, Optional
from core.models import UniversalRequest, PreprocessedRequest, RouterOutput


class RequestPreprocessor:
    """
    Validates fields, normalizes casing/synonyms, and extracts
    the invariant 7-Dimensional numeric feature vector for the ANN.
    """

    ROLE_MAP: Dict[str, float] = {
        "student": 0.0,
        "instructor": 1.0,
        "staff": 2.0
    }

    CATEGORY_MAP: Dict[str, float] = {
        "ai_lab_support": 0.0,
        "viva_scheduling": 1.0,
        "access_request": 2.0,
        "maintenance": 3.0,
        "emergency_help": 4.0
    }

    CATEGORY_CANONICAL: Dict[str, str] = {
        "ai_lab_support": "AI_Lab_Support",
        "ai_lab": "AI_Lab_Support",
        "ailab": "AI_Lab_Support",
        "viva_scheduling": "Viva_Scheduling",
        "viva": "Viva_Scheduling",
        "vivascheduling": "Viva_Scheduling",
        "access_request": "Access_Request",
        "access": "Access_Request",
        "accessrequest": "Access_Request",
        "maintenance": "Maintenance",
        "emergency_help": "Emergency_Help",
        "emergency": "Emergency_Help"
    }

    VALID_REQUEST_TYPES: List[str] = [
        "Navigation_Only",
        "Eligibility_Check",
        "Booking_or_Scheduling",
        "Urgent_Service_Request",
        "Full_Service_Request"
    ]

    REQUEST_TYPE_CANONICAL: Dict[str, str] = {
        "navigation_only": "Navigation_Only",
        "navigation": "Navigation_Only",
        "eligibility_check": "Eligibility_Check",
        "eligibility": "Eligibility_Check",
        "booking_or_scheduling": "Booking_or_Scheduling",
        "booking": "Booking_or_Scheduling",
        "scheduling": "Booking_or_Scheduling",
        "urgent_service_request": "Urgent_Service_Request",
        "urgent": "Urgent_Service_Request",
        "full_service_request": "Full_Service_Request",
        "full_service": "Full_Service_Request",
        "full": "Full_Service_Request"
    }

    KNOWN_LANDMARKS: List[str] = [
        "Main_Gate", "Bus_Stop", "Medical_Center", "Hostel", "Parking",
        "Admin_Block", "Cafeteria", "Student_Services", "Library",
        "Science_Block", "Exam_Hall", "AI_Lab", "Seminar_Room"
    ]

    LANDMARK_COORDINATES: Dict[str, Tuple[float, float]] = {
        "Main_Gate": (0.0, 4.0),
        "Bus_Stop": (0.0, 1.0),
        "Medical_Center": (1.0, 1.0),
        "Hostel": (2.0, 0.0),
        "Parking": (2.0, 4.0),
        "Admin_Block": (3.0, 5.0),
        "Cafeteria": (4.0, 1.0),
        "Student_Services": (6.0, 5.0),
        "Library": (6.0, 2.0),
        "Science_Block": (7.0, 1.0),
        "Exam_Hall": (8.0, 5.0),
        "AI_Lab": (9.0, 2.0),
        "Seminar_Room": (10.0, 4.0)
    }

    def _canonical_landmark(self, name: str) -> Optional[str]:
        """Maps loose input string (e.g. 'ai lab', 'main gate') to canonical landmark name."""
        if not name:
            return None
        cleaned = name.strip().lower().replace(" ", "_")
        for lm in self.KNOWN_LANDMARKS:
            if lm.lower() == cleaned:
                return lm
        return None

    def validate(self, raw: UniversalRequest) -> Tuple[bool, Optional[str]]:
        """
        Validates all required fields and domain constraints.
        Complies with Handout Section 4.2 (Validation checks).
        """
        if not raw.name or not raw.name.strip():
            return False, "Validation Error: User name cannot be empty."

        # Validate role
        normalized_role = (raw.role or "").strip().lower()
        if normalized_role not in self.ROLE_MAP:
            return False, f"Validation Error: Unknown role '{raw.role}'. Must be one of {list(self.ROLE_MAP.keys())}."

        # Validate request_type
        req_type_clean = (raw.request_type or "").strip().lower().replace(" ", "_")
        if req_type_clean not in self.REQUEST_TYPE_CANONICAL:
            return False, f"Validation Error: Unsupported request_type '{raw.request_type}'. Must be one of {self.VALID_REQUEST_TYPES}."

        # Validate category if provided
        if raw.category and raw.category.strip():
            cat_clean = raw.category.strip().lower().replace(" ", "_")
            if cat_clean not in self.CATEGORY_CANONICAL:
                return False, f"Validation Error: Unknown category '{raw.category}'."

        # Validate preferred_slot (Handout Section 4.2: preferred_slot must be in {1,2,3,4})
        if raw.preferred_slot is not None:
            if not isinstance(raw.preferred_slot, int) or raw.preferred_slot not in {1, 2, 3, 4}:
                return False, f"Validation Error: preferred_slot '{raw.preferred_slot}' must be in {{1, 2, 3, 4}}."

        # Validate numeric ranges for priority telemetry
        if not (1 <= raw.severity <= 10):
            return False, f"Validation Error: Severity '{raw.severity}' must be an integer between 1 and 10."

        if not (1 <= raw.time_sensitivity <= 10):
            return False, f"Validation Error: TimeSensitivity '{raw.time_sensitivity}' must be between 1 and 10."

        if not (1 <= raw.crowd_level <= 10):
            return False, f"Validation Error: CrowdLevel '{raw.crowd_level}' must be between 1 and 10."

        # Validate landmarks if provided
        if raw.current_location and raw.current_location.strip():
            if not self._canonical_landmark(raw.current_location):
                return False, f"Validation Error: Unknown current_location '{raw.current_location}'."

        if raw.destination and raw.destination.strip():
            if not self._canonical_landmark(raw.destination):
                return False, f"Validation Error: Unknown destination '{raw.destination}'."

        return True, None

    def normalize(self, raw: UniversalRequest) -> UniversalRequest:
        """
        Normalizes casing, converts spaces to underscores, and canonicalizes landmarks.
        Complies with Handout Section 4.3 (Normalization).
        """
        raw.name = raw.name.strip()
        raw.role = raw.role.strip().lower()

        # Canonicalize request_type
        req_type_clean = raw.request_type.strip().lower().replace(" ", "_")
        raw.request_type = self.REQUEST_TYPE_CANONICAL.get(req_type_clean, raw.request_type)

        # Canonicalize category
        if raw.category and raw.category.strip():
            cat_clean = raw.category.strip().lower().replace(" ", "_")
            raw.category = self.CATEGORY_CANONICAL.get(cat_clean, raw.category.strip())

        # Canonicalize landmarks
        canon_curr = self._canonical_landmark(raw.current_location)
        if canon_curr:
            raw.current_location = canon_curr

        canon_dest = self._canonical_landmark(raw.destination)
        if canon_dest:
            raw.destination = canon_dest

        return raw

    def extract_7d_vector(self, req: UniversalRequest) -> List[float]:
        """
        Extracts the fixed 7-Dimensional numerical feature vector:
        Complies strictly with Handout Section 1.2 (Page 19) and Section 12.8 (Page 54):
        1. Role: student=0.0, instructor=1.0, staff=2.0
        2. RequestType/Category: AI_Lab_Support=0.0, Viva_Scheduling=1.0, Access_Request=2.0, Maintenance=3.0, Emergency_Help=4.0
        3. Severity: 1.0 .. 10.0
        4. TimeSensitivity: 1.0 .. 10.0
        5. CrowdLevel: 1.0 .. 10.0
        6. Distance: calculated or estimated physical distance (float)
        7. Eligibility: 1.0 if True else 0.0
        """
        role_val = self.ROLE_MAP.get(req.role.strip().lower(), 0.0)
        cat_key = req.category.strip().lower().replace(" ", "_")
        cat_val = self.CATEGORY_MAP.get(cat_key, 0.0)

        # Compute physical distance from coordinates if both landmarks known
        dist_val = 4.0  # Canonical default (Handout Page 21: distance = 4)
        if req.current_location in self.LANDMARK_COORDINATES and req.destination in self.LANDMARK_COORDINATES:
            x1, y1 = self.LANDMARK_COORDINATES[req.current_location]
            x2, y2 = self.LANDMARK_COORDINATES[req.destination]
            dist_val = round(math.hypot(x2 - x1, y2 - y1) / 2.0, 1)

        elig_val = 1.0 if req.eligibility_claim else 0.0

        return [
            float(role_val),
            float(cat_val),
            float(req.severity),
            float(req.time_sensitivity),
            float(req.crowd_level),
            float(dist_val),
            float(elig_val)
        ]

    def process(self, raw: UniversalRequest) -> PreprocessedRequest:
        """Executes full validation, normalization, and vectorization."""
        valid, err = self.validate(raw)
        if not valid:
            return PreprocessedRequest(
                raw=raw,
                request_type=raw.request_type,
                feature_vector=[],
                is_valid=False,
                error_message=err
            )

        norm = self.normalize(raw)
        vector = self.extract_7d_vector(norm)
        return PreprocessedRequest(
            raw=norm,
            request_type=norm.request_type,
            feature_vector=vector,
            is_valid=True,
            error_message=None
        )


class RequestRouter:
    """
    Determines active computational filters and produces the Router Output Control Object.
    Complies with Handout Section 7.2 (Decision logic) and Section 7.3 (Router output format).
    """

    # Canonical filter lists mapping to AI modules
    PIPELINE_FILTERS: Dict[str, List[str]] = {
        "Navigation_Only": ["SEARCH"],
        "Eligibility_Check": ["LOGIC"],
        "Booking_or_Scheduling": ["LOGIC", "CSP"],
        "Urgent_Service_Request": ["ANN", "LOGIC", "CSP"],
        "Full_Service_Request": ["ANN", "LOGIC", "CSP", "SEARCH"]
    }

    # Module pipeline names matching Handout Section 7.3
    PIPELINE_MODULE_NAMES: Dict[str, List[str]] = {
        "Navigation_Only": ["Search"],
        "Eligibility_Check": ["Logic_KB"],
        "Booking_or_Scheduling": ["Logic_KB", "CSP"],
        "Urgent_Service_Request": ["ANN", "Logic_KB", "CSP"],
        "Full_Service_Request": ["ANN", "Logic_KB", "CSP", "Search"]
    }

    def __init__(self, preprocessor: Optional[RequestPreprocessor] = None) -> None:
        self.preprocessor = preprocessor or RequestPreprocessor()

    def process(self, raw_req: UniversalRequest) -> PreprocessedRequest:
        """Delegates to preprocessor for validation and vectorization."""
        return self.preprocessor.process(raw_req)

    def get_active_filters(self, request_type: str) -> List[str]:
        """Returns list of active subsystem tags for the specified request type."""
        return self.PIPELINE_FILTERS.get(request_type, ["ANN", "LOGIC", "CSP", "SEARCH"])

    def get_router_output(self, req: UniversalRequest) -> RouterOutput:
        """
        Constructs the formal Router Output object defined in Handout Section 7.3 & 12.2.
        """
        pipeline = self.PIPELINE_MODULE_NAMES.get(req.request_type, ["ANN", "Logic_KB", "CSP", "Search"])
        return RouterOutput(
            request_id=req.request_id,
            selected_pipeline=list(pipeline),
            needs_ann="ANN" in pipeline,
            needs_logic="Logic_KB" in pipeline,
            needs_csp="CSP" in pipeline,
            needs_search="Search" in pipeline
        )
