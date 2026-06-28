"""인력현황 Agent - Anthropic Tool Use 기반 CLI 에이전트"""

import json
import os
import sys
from typing import Any

import anthropic

import workforce_data as db

CLIENT = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY", ""))
MODEL = "claude-haiku-4-5-20251001"

TOOLS: list[dict] = [
    {
        "name": "get_all_employees",
        "description": "전체 직원 목록과 현황을 조회합니다.",
        "input_schema": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "get_employees_by_department",
        "description": "특정 부서의 인력현황을 조회합니다.",
        "input_schema": {
            "type": "object",
            "properties": {
                "department": {
                    "type": "string",
                    "description": "조회할 부서명 (예: 개발팀, 기획팀, 디자인팀, 영업팀, 인사팀)",
                }
            },
            "required": ["department"],
        },
    },
    {
        "name": "get_employees_by_status",
        "description": "특정 상태인 직원 목록을 조회합니다.",
        "input_schema": {
            "type": "object",
            "properties": {
                "status": {
                    "type": "string",
                    "description": "조회할 상태 (재직중 | 출장중 | 휴가중 | 외근 | 교육중)",
                    "enum": ["재직중", "출장중", "휴가중", "외근", "교육중"],
                }
            },
            "required": ["status"],
        },
    },
    {
        "name": "get_employee_by_id",
        "description": "직원 ID로 개별 직원 정보를 조회합니다.",
        "input_schema": {
            "type": "object",
            "properties": {
                "employee_id": {
                    "type": "string",
                    "description": "직원 ID (예: E001, E002)",
                }
            },
            "required": ["employee_id"],
        },
    },
    {
        "name": "get_workforce_summary",
        "description": "전체 인력현황 요약 통계를 조회합니다. 부서별·상태별 인원수를 확인할 수 있습니다.",
        "input_schema": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "update_employee_status",
        "description": "직원의 현재 상태를 변경합니다.",
        "input_schema": {
            "type": "object",
            "properties": {
                "employee_id": {
                    "type": "string",
                    "description": "직원 ID",
                },
                "new_status": {
                    "type": "string",
                    "description": "변경할 상태",
                    "enum": ["재직중", "출장중", "휴가중", "외근", "교육중"],
                },
                "location": {
                    "type": "string",
                    "description": "위치 정보 (출장지, 외근지 등)",
                },
                "note": {
                    "type": "string",
                    "description": "비고 (사유 등)",
                },
                "return_date": {
                    "type": "string",
                    "description": "복귀 예정일 (YYYY-MM-DD 형식)",
                },
            },
            "required": ["employee_id", "new_status"],
        },
    },
]

TOOL_HANDLERS: dict[str, Any] = {
    "get_all_employees": lambda inp: db.get_all_employees(),
    "get_employees_by_department": lambda inp: db.get_employees_by_department(inp["department"]),
    "get_employees_by_status": lambda inp: db.get_employees_by_status(inp["status"]),
    "get_employee_by_id": lambda inp: db.get_employee_by_id(inp["employee_id"]),
    "get_workforce_summary": lambda inp: db.get_workforce_summary(),
    "update_employee_status": lambda inp: db.update_employee_status(
        inp["employee_id"],
        inp["new_status"],
        inp.get("location"),
        inp.get("note"),
        inp.get("return_date"),
    ),
}

SYSTEM_PROMPT = """당신은 회사 인력현황을 관리하는 HR 어시스턴트 에이전트입니다.
직원들의 재직상태(재직중/출장중/휴가중/외근/교육중), 부서별 인원현황, 개인별 정보를 조회하고 업데이트할 수 있습니다.
사용자의 질문에 정확하고 친절하게 한국어로 답변하세요.
데이터를 조회할 때는 반드시 제공된 도구(tool)를 사용하세요.
"""


def run_agent(user_message: str, conversation_history: list[dict]) -> str:
    conversation_history.append({"role": "user", "content": user_message})

    while True:
        response = CLIENT.messages.create(
            model=MODEL,
            max_tokens=2048,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=conversation_history,
        )

        if response.stop_reason == "end_turn":
            assistant_text = ""
            for block in response.content:
                if hasattr(block, "text"):
                    assistant_text = block.text
            conversation_history.append({"role": "assistant", "content": response.content})
            return assistant_text

        if response.stop_reason == "tool_use":
            conversation_history.append({"role": "assistant", "content": response.content})

            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    handler = TOOL_HANDLERS.get(block.name)
                    if handler:
                        result = handler(block.input)
                    else:
                        result = {"error": f"알 수 없는 도구: {block.name}"}
                    tool_results.append(
                        {
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": json.dumps(result, ensure_ascii=False),
                        }
                    )

            conversation_history.append({"role": "user", "content": tool_results})
        else:
            break

    return "처리 중 오류가 발생했습니다."


def main() -> None:
    print("=" * 55)
    print("     인력현황 Agent (Workforce Status Agent)")
    print("=" * 55)
    print("직원 현황 조회 및 업데이트 도우미입니다.")
    print("종료하려면 'exit' 또는 'quit'을 입력하세요.\n")

    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("[오류] ANTHROPIC_API_KEY 환경변수를 설정해주세요.")
        sys.exit(1)

    conversation_history: list[dict] = []

    while True:
        try:
            user_input = input("질문: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n종료합니다.")
            break

        if not user_input:
            continue
        if user_input.lower() in ("exit", "quit", "종료"):
            print("종료합니다.")
            break

        print("처리 중...", end="\r")
        answer = run_agent(user_input, conversation_history)
        print(" " * 20, end="\r")
        print(f"에이전트: {answer}\n")


if __name__ == "__main__":
    main()
