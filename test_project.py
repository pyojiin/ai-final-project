# -*- coding: utf-8 -*-
"""main.py 의 정제() 와 읽기() 가 고친 대로 동작하는지 지키는 테스트.

실행
    pytest -v
"""
import pytest

import config
from main import 읽기, 정제

설정 = config.DOMAINS["공부시간"]


def 행(과목, 시간):
    """테스트용 한 행을 만든다. CSV 한 줄을 읽은 것과 같은 모양."""
    return {"날짜": "2026-03-02", "과목": 과목, "시간": 시간}


# ① 정상 — 멀쩡한 행은 그대로 남는다
def test_정상_행은_남는다():
    남김, 버림 = 정제([행("수학", "67")], 설정)
    assert 남김 == [("2026-03-02", "수학", 67)]
    assert sum(버림.values()) == 0


# ② 예외 — 시간이 빈 칸인 행은 버린다
def test_빈_칸은_버린다():
    남김, 버림 = 정제([행("물리", "")], 설정)
    assert 남김 == []
    assert 버림["수치가 비어 있음"] == 1


# ③ 경계값 — 최댓값 600분까지는 유효, 601분부터 범위 밖 (fix ①)
@pytest.mark.parametrize("시간, 남는가", [
    ("0", True), ("1", True), ("599", True), ("600", True), ("601", False),
])
def test_경계값_600분까지는_유효하다(시간, 남는가):
    남김, 버림 = 정제([행("영어", 시간)], 설정)
    assert (len(남김) == 1) == 남는가


# ④ 분류 정규화 — 과목 이름의 공백을 지운다 (fix ②)
@pytest.mark.parametrize("원래, 바뀐", [
    ("영 어", "영어"), ("물 리", "물리"), ("수학 ", "수학"),
])
def test_과목_이름의_공백을_지운다(원래, 바뀐):
    남김, 버림 = 정제([행(원래, "60")], 설정)
    assert 남김[0][1] == 바뀐


# ⑤ 분류 정규화 — 영어로 적힌 과목을 한글로 바꾼다 (fix ②)
@pytest.mark.parametrize("원래, 바뀐", [
    ("English", "영어"), ("Math", "수학"), ("Programming", "프로그래밍"),
])
def test_영어_과목명을_한글로_바꾼다(원래, 바뀐):
    남김, 버림 = 정제([행(원래, "60")], 설정)
    assert 남김[0][1] == 바뀐


# ⑥ 예외 — 없는 파일은 조용히 넘어가지 않고 오류를 낸다 (fix ①)
def test_없는_파일은_오류를_낸다():
    with pytest.raises(FileNotFoundError):
        읽기("data/없는파일.csv")
