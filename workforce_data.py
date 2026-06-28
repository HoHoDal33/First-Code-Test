"""인력현황 데이터 관리 모듈"""

from dataclasses import dataclass, field
from datetime import date
from typing import Optional


@dataclass
class Employee:
    id: str
    name: str
    department: str
    position: str
    status: str  # 재직중 | 출장중 | 휴가중 | 외근 | 교육중
    location: Optional[str] = None
    note: Optional[str] = None
    return_date: Optional[str] = None


# 샘플 인력 데이터
EMPLOYEES: list[Employee] = [
    Employee("E001", "김민준", "개발팀", "팀장",    "재직중"),
    Employee("E002", "이서연", "개발팀", "선임개발자", "출장중", "부산", "클라이언트 현장 지원", "2026-07-02"),
    Employee("E003", "박지호", "개발팀", "개발자",   "재직중"),
    Employee("E004", "최유나", "개발팀", "개발자",   "휴가중", note="연차", return_date="2026-06-30"),
    Employee("E005", "정도윤", "개발팀", "인턴",     "재직중"),
    Employee("E006", "강하은", "기획팀", "팀장",    "재직중"),
    Employee("E007", "윤서준", "기획팀", "PM",      "외근", "강남 거래처"),
    Employee("E008", "임소희", "기획팀", "기획자",   "재직중"),
    Employee("E009", "한지민", "기획팀", "기획자",   "교육중", "사내 교육장", return_date="2026-06-28"),
    Employee("E010", "오태양", "디자인팀", "팀장",   "재직중"),
    Employee("E011", "신예린", "디자인팀", "디자이너", "재직중"),
    Employee("E012", "조현우", "디자인팀", "디자이너", "출장중", "서울 본사", return_date="2026-07-01"),
    Employee("E013", "류미래", "영업팀", "팀장",    "재직중"),
    Employee("E014", "문성민", "영업팀", "영업담당",  "외근", "수원 거래처"),
    Employee("E015", "백지수", "영업팀", "영업담당",  "재직중"),
    Employee("E016", "서동현", "인사팀", "팀장",    "재직중"),
    Employee("E017", "노아름", "인사팀", "인사담당",  "재직중"),
    Employee("E018", "권유진", "인사팀", "인사담당",  "휴가중", note="병가", return_date="2026-07-05"),
]

STATUS_KO = {
    "재직중": "🟢",
    "출장중": "🟡",
    "휴가중": "🔵",
    "외근":   "🟠",
    "교육중": "🟣",
}


def get_all_employees() -> list[dict]:
    return [_to_dict(e) for e in EMPLOYEES]


def get_employees_by_department(department: str) -> list[dict]:
    return [_to_dict(e) for e in EMPLOYEES if department in e.department]


def get_employees_by_status(status: str) -> list[dict]:
    return [_to_dict(e) for e in EMPLOYEES if e.status == status]


def get_employee_by_id(employee_id: str) -> Optional[dict]:
    for e in EMPLOYEES:
        if e.id == employee_id:
            return _to_dict(e)
    return None


def get_workforce_summary() -> dict:
    departments: dict[str, dict] = {}
    status_counts: dict[str, int] = {}

    for e in EMPLOYEES:
        departments.setdefault(e.department, {"total": 0, "statuses": {}})
        departments[e.department]["total"] += 1
        departments[e.department]["statuses"][e.status] = (
            departments[e.department]["statuses"].get(e.status, 0) + 1
        )
        status_counts[e.status] = status_counts.get(e.status, 0) + 1

    return {
        "total_employees": len(EMPLOYEES),
        "by_department": departments,
        "by_status": status_counts,
    }


def update_employee_status(
    employee_id: str,
    new_status: str,
    location: Optional[str] = None,
    note: Optional[str] = None,
    return_date: Optional[str] = None,
) -> dict:
    valid_statuses = list(STATUS_KO.keys())
    if new_status not in valid_statuses:
        return {"success": False, "error": f"유효하지 않은 상태입니다. 가능한 상태: {', '.join(valid_statuses)}"}

    for e in EMPLOYEES:
        if e.id == employee_id:
            e.status = new_status
            e.location = location
            e.note = note
            e.return_date = return_date
            return {"success": True, "employee": _to_dict(e)}

    return {"success": False, "error": f"직원 ID '{employee_id}'를 찾을 수 없습니다."}


def _to_dict(e: Employee) -> dict:
    d = {
        "id": e.id,
        "name": e.name,
        "department": e.department,
        "position": e.position,
        "status": e.status,
        "status_icon": STATUS_KO.get(e.status, "⚪"),
    }
    if e.location:
        d["location"] = e.location
    if e.note:
        d["note"] = e.note
    if e.return_date:
        d["return_date"] = e.return_date
    return d
