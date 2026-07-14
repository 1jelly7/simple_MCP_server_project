"""
간단 MCP (Model Context Protocol) Server 예제

구현 내용:
1. FastMCP Server 객체 생성
2. Tool 등록
3. Resource 등록
4. Prompt 등록
5. MCP Server 실행
"""

# Python 버전의 타입 힌트 평가 방식을 사용하도록 설정한다.
from __future__ import annotations

# 현재 날자와 시간을 생성하기 위해 datetime 클래스를 가져온다.
from datetime import datetime

# 파일과 디렉토리 경로를 운영체제와 관계없이 처리하기 위해 Path 클래스를 가져온다.
from pathlib import Path

# MCP Python SDK에서 간단한 서버를 만들 수 있는 FastMCP 클래스를 가져온다.
from mcp.server.fastmcp import FastMCP

# 전역 변수 선언 (프로그램 실행 시 메모리에 딱 한 번 기록한다.)
# 현재 server.py 파일이 저장된 프로젝트 루트 디렉토리 경로이다.
BASE_DIR = Path(__file__).resolve().parent

# Resource에서 읽어서 반환할 예제 문서 파일의 전체 경로를 만든다.
MANUAL_FILE = BASE_DIR / "data" / "manual.txt"

# MCP Server 객체를 만든다.
mcp = FastMCP("Simple MCP Server")

# Tool 등록
@mcp.tool()
def hello(name: str) -> str:
    """
    이름을 전달받아 인사말을 반환한다.
    :param name: 인사말에 포함할 사용자 이름이다.
    :return: 사용자 이름이 포함된 인사말이다.
    """

    return f"안녕하세요. {name}님! MCP Tool 호출에 성공했습니다."


@mcp.tool()
def add(a:int, b:int) -> int:
    """
    숫자 2개를 전달받아 더한 결과를 반환합니다.
    :param a: 첫번째 숫자이다.
    :param b: 두번째 숫자이다.
    :return: a와 b를 더한 숫자이다.
    """

    return a + b


@mcp.tool()
def get_current_time() -> str:
    """
    MCP 서버가 실행 중인 컴퓨터의 현재 날짜와 시간을 반환합니다.
    :return: YYYY-mm-dd HH:MM:SS 형식의 문자열이다.
    """

    # 서버 컴퓨터의 현재 날짜와 시간을 구한다.
    current_time = datetime.now()

    # 현재 날짜와 시간 정보를 읽기 쉬운 문자열로 바꿔 반환한다.
    return current_time.strftime("%Y-%m-%d %H:%M:%S")


# Resource 등록
# manual://guide URL로 접근할 수 있는 Resource로 등록한다.
@mcp.resource("manual://guide")
def read_manual() -> str:
    """
    data/manual.txt 파일의 내용을 읽고 MCP Resource로 제공한다.
    :return: 사용 설명서 파일의 전체 내용 문자열이다.
    """

    # 사용 설명서 파일이 존재하지 않으면, 오류 메시지를 반환한다.
    if not MANUAL_FILE.exists():
        return "manual.txt 파일을 찾을 수 없습니다."

    # UTF-8 encoding으로 파일 전체를 읽고 반환한다.
    return MANUAL_FILE.read_text(encoding="utf-8")


# URI의 이름 부분을 변수로 전달받는 동적 Resource로 등록한다.
@mcp.resource("profile://{name}")
def get_profile(name: str) -> str:
    """
    URL에 포함된 이름으로 간단한 사용자 프로필을 생성한다.
    :param name: profile:// URL에 포함된 사용자 이름이다.
    :return: 이름이 포함된 간단한 사용자 프로필 문자열이다.
    """

    return (
        f"사용자 이름: {name}\n"
        f"학습 주제: MCP Server\n"
        f"현재 단계: Tool, Resource, Prompt 등록 실습"
    )


# Prompt 등록
# 재사용 가능한 prompt를 등록한다.
@mcp.prompt()
def summarize_document(topic:str, style: str = "쉽게") -> str:
    """
    특정 주제(topic)를 요약하도록 LLM에 전달할 prompt를 만든다.

    Args:
        topic: 요약할 주제이다.
        style: 요약 문체이다. (예: 짧게, 간단하게)

    Returns: LLM에 전달할 최종 prompt 문자열이다.

    """

    return (
        f"다음 주제를 {style} 설명하세요."
        f"핵심 개념, 동작 과정, 간단한 예제를 포함하세요.\n\n"
        f"주제: {topic}"
    )


if __name__ == "__main__":
    # stdio 전송 방식으로 MCP server를 실행한다.
    # MCP client는 이 프로세스(실행중인 프로그램)의 표준 입력(키보드)과 표준 출력(모니터)으로 통신한다.
    mcp.run(transport="stdio")