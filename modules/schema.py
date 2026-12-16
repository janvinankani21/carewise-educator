"""Shared lists and column definitions for CAREWISE Educators."""

COLUMNS = [
    "challenge_id", "logged_date", "educator_id", "institution_type", "area",
    "state", "district", "role", "subject_area", "years_experience", "age_group",
    "category", "sub_issue", "severity", "description", "reported_to", "anonymous",
    "status", "action_taken", "resolution_date", "days_to_resolve",
    "resolution_notes", "satisfaction", "stress_level", "weekly_work_hours",
    "sdg_goal", "last_updated",
]

# Category -> list of sub-issues
CATEGORIES = {
    "Workload & Non-teaching Duties": [
        "Excess teaching hours", "Election / census / survey duty", "Paperwork and data entry",
        "Exam and evaluation overload", "Extra admin roles without relief",
    ],
    "Pay & Benefits": [
        "Delayed salary", "Unequal pay for same role", "Contract / guest pay too low",
        "Maternity benefits denied or cut", "Pending arrears or allowances",
    ],
    "Safety & Harassment": [
        "Verbal harassment by colleague or senior", "Sexual harassment (POSH)",
        "Unsafe campus or lab after hours", "Harassment by students or parents",
        "Online / cyber harassment",
    ],
    "Career Growth": [
        "Promotion delayed", "No access to training / FDP", "Research support denied",
        "Overlooked for leadership roles", "PhD / higher study leave refused",
    ],
    "Wellbeing & Mental Health": [
        "Burnout and exhaustion", "Anxiety or stress", "Sleep problems",
        "No counselling support", "Health issue ignored at work",
    ],
    "Work-life & Caregiving": [
        "No creche / childcare", "Inflexible timings", "Leave for family care refused",
        "Late meetings after hours", "Elder care pressure",
    ],
    "Infrastructure & Facilities": [
        "No clean women's washroom", "No staff room / rest room",
        "No sanitary pad vending or disposal", "Poor classroom or lab equipment",
        "No internet / digital tools",
    ],
    "Discrimination & Bias": [
        "Gender bias in duties", "Caste or community bias", "Bias against married women / mothers",
        "Age bias", "Language or regional bias",
    ],
    "Commute & Travel": [
        "Long unsafe commute", "Remote posting far from home", "No transport for late duty",
        "Transfer request pending",
    ],
    "Recognition & Voice": [
        "Work credited to others", "Not heard in staff meetings", "No feedback on appraisal",
        "Excluded from committees",
    ],
}

SDG_FOR_CATEGORY = {
    "Workload & Non-teaching Duties": "SDG 8 Decent Work",
    "Pay & Benefits": "SDG 8 Decent Work",
    "Safety & Harassment": "SDG 5 Gender Equality",
    "Career Growth": "SDG 5 Gender Equality",
    "Wellbeing & Mental Health": "SDG 3 Good Health",
    "Work-life & Caregiving": "SDG 5 Gender Equality",
    "Infrastructure & Facilities": "SDG 4 Quality Education",
    "Discrimination & Bias": "SDG 10 Reduced Inequalities",
    "Commute & Travel": "SDG 11 Safe Communities",
    "Recognition & Voice": "SDG 5 Gender Equality",
}

INSTITUTION_TYPES = [
    "Government School", "Private School", "Aided School", "Junior College",
    "Degree College", "University", "Polytechnic / ITI",
]
AREAS = ["Urban", "Semi-urban", "Rural"]
ROLES = [
    "Primary Teacher", "Secondary Teacher", "Higher Secondary Teacher",
    "Assistant Professor", "Associate Professor", "Professor", "Guest / Contract Lecturer",
    "Head of Department", "Principal / Headmistress", "Lab / Library Staff",
]
SUBJECTS = [
    "Languages", "Mathematics", "Science", "Social Science", "Commerce",
    "Engineering", "Computer Science", "Arts & Humanities", "Physical Education", "Not applicable",
]
EXPERIENCE_BANDS = ["0-2 years", "3-5 years", "6-10 years", "11-20 years", "20+ years"]
AGE_GROUPS = ["21-30", "31-40", "41-50", "51-60"]
SEVERITIES = ["Low", "Medium", "High", "Critical"]
REPORTED_TO = [
    "Not reported yet", "Head of Department", "Principal / Director", "Management / Trust",
    "Internal Committee (ICC / POSH)", "Grievance Cell", "Education Department / DEO",
    "Teachers' Union / Association", "Women's Cell",
]
STATUSES = ["Open", "In Progress", "Escalated", "Resolved", "Closed - Unresolved"]
ACTIVE_STATUSES = ["Open", "In Progress", "Escalated"]
DONE_STATUSES = ["Resolved", "Closed - Unresolved"]

STATES = {
    "Maharashtra": ["Pune", "Mumbai", "Nashik", "Nagpur", "Aurangabad", "Kolhapur", "Satara", "Solapur"],
    "Karnataka": ["Bengaluru", "Mysuru", "Belagavi"],
    "Gujarat": ["Ahmedabad", "Surat", "Vadodara"],
    "Madhya Pradesh": ["Indore", "Bhopal", "Jabalpur"],
    "Telangana": ["Hyderabad", "Warangal"],
    "Delhi": ["New Delhi", "North Delhi"],
    "Uttar Pradesh": ["Lucknow", "Varanasi", "Kanpur"],
    "Tamil Nadu": ["Chennai", "Coimbatore", "Madurai"],
}
