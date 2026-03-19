"""
주제 선택 스크립트

사용법:
  python setup.py           → 주제 목록 보기
  python setup.py 1         → 1번 주제(품질관리 봇) 세팅
  python setup.py 2         → 2번 주제(SaaS 요금 상담봇) 세팅
"""

import sys
import shutil
from pathlib import Path

TOPICS = {
    "1": ("1_qc", "품질관리(QC) 봇"),
    "2": ("2_saas", "SaaS 요금 상담봇"),
    "3": ("3_marketing", "마케팅 성과 분석봇"),
    "4": ("4_estimate", "견적 산출봇"),
    "5": ("5_material", "건축 자재 계산봇"),
}

FILES = ["agent.py", "tools.py", "knowledge.py"]

ROOT = Path(__file__).parent
TOPICS_DIR = ROOT / "topics"


def show_menu():
    print()
    print("  사용 가능한 주제:")
    print("  " + "-" * 35)
    for num, (_, name) in TOPICS.items():
        print(f"    {num}. {name}")
    print("  " + "-" * 35)
    print("  사용법: python setup.py [번호]")
    print()


def setup_topic(choice: str):
    if choice not in TOPICS:
        print(f"\n  '{choice}'은(는) 없는 번호입니다.")
        show_menu()
        return

    folder, name = TOPICS[choice]
    src_dir = TOPICS_DIR / folder

    print()
    print(f"  주제 {choice}: {name}")
    print("  " + "-" * 35)

    for f in FILES:
        src = src_dir / f
        dst = ROOT / f
        shutil.copy2(src, dst)
        print(f"    {src.relative_to(ROOT)}  →  {f}")

    print("  " + "-" * 35)
    print("  세팅 완료! 이제 agent.py 와 tools.py 의 TODO를 채우세요.")
    print("  실행: python run.py")
    print()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        show_menu()
    else:
        setup_topic(sys.argv[1])
