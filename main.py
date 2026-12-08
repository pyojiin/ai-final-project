# -*- coding: utf-8 -*-
"""기록 CSV 를 읽어 분류별로 묶어 보는 프로그램.

실행
    python main.py                  ← config.py 에 정한 데이터 전체 요약
    python main.py 공부시간          ← 데이터 이름을 골라서 실행
    python main.py 공부시간 수학     ← 한 과목만 찾아서 요약 (feat ③ 찾기)

실행할 때마다 분류별 합계 · 건수 · 최댓값을 결과.csv 로 저장합니다 (feat ④ 내보내기).

주의
    이 코드는 어딘가 고장나 있습니다. 어디가 왜 고장났는지 찾는 것이
    13주차의 첫 번째 일입니다. 고치기 전에 「명세」부터 복원하세요.
"""
import csv
import sys

import config

# 같은 과목인데 영어로 적힌 이름을 한글 이름으로 맞춘다
분류_별칭 = {"English": "영어", "Math": "수학", "Programming": "프로그래밍"}


def 이름_맞추기(이름):
    """공백을 지우고 영어 이름은 한글로 바꿔, 같은 분류가 한 이름이 되게 한다."""
    이름 = 이름.replace(" ", "")
    return 분류_별칭.get(이름, 이름)


def 읽기(경로):
    """CSV 파일을 읽어 사전 목록으로 돌려준다."""
    행들 = []
    try:
        with open(경로, encoding="utf-8") as f:
            for 행 in csv.DictReader(f):
                행들.append(행)
    except FileNotFoundError:
        print("파일을 찾을 수 없습니다: %s" % 경로)
        raise
    return 행들


def 정제(행들, 설정):
    """쓸 수 없는 행을 걸러 내고 (날짜, 분류, 수치) 목록으로 바꾼다."""
    남김 = []
    버림 = {"수치가 비어 있음": 0, "숫자가 아님": 0, "범위 밖": 0}

    for 행 in 행들:
        분류 = 이름_맞추기(행[설정["분류열"]])
        원값 = 행[설정["수치열"]]

        if 원값 is None or 원값.strip() == "":
            버림["수치가 비어 있음"] += 1
            continue

        try:
            값 = int(원값)
        except ValueError:
            버림["숫자가 아님"] += 1
            continue

        if 값 < 0 or 값 > 설정["최댓값"]:
            버림["범위 밖"] += 1
            continue

        남김.append((행[설정["날짜열"]], 분류, 값))

    return 남김, 버림


def 분류별로_묶기(남김):
    """(날짜, 분류, 값) 목록을 {분류: [값, 값, ...]} 사전으로 묶는다."""
    묶음 = {}
    for 날짜, 분류, 값 in 남김:
        if 분류 not in 묶음:
            묶음[분류] = []
        묶음[분류].append(값)
    return 묶음


def 표_출력하기(제목, 결과, 단위):
    """{분류: 숫자} 사전을 큰 값부터 한 줄씩 찍는다."""
    print()
    print(제목)
    for 분류 in sorted(결과, key=lambda k: -결과[k]):
        print("  %-12s %10s %s" % (분류, format(결과[분류], ","), 단위))


def 분석하고_출력하기(남김, 설정):
    """분류별 합계 · 건수 · 최댓값과 전체 평균을 화면에 찍는다."""
    단위 = 설정["단위"]
    묶음 = 분류별로_묶기(남김)

    표_출력하기("[분류별 합계]", {분류: sum(값들) for 분류, 값들 in 묶음.items()}, 단위)
    표_출력하기("[분류별 건수]", {분류: len(값들) for 분류, 값들 in 묶음.items()}, "건")
    표_출력하기("[분류별 최댓값]", {분류: max(값들) for 분류, 값들 in 묶음.items()}, 단위)

    print()
    if len(남김) > 0:
        전체합 = sum(값 for 날짜, 분류, 값 in 남김)
        print("전체 평균: %.1f %s" % (전체합 / len(남김), 단위))
    else:
        print("전체 평균: 분석할 행이 없습니다")


def 내보내기(묶음, 경로="결과.csv"):
    """분류별 합계 · 건수 · 최댓값을 새 CSV 파일로 저장한다. (feat ④)"""
    with open(경로, "w", encoding="utf-8-sig", newline="") as f:
        쓰기 = csv.writer(f)
        쓰기.writerow(["분류", "합계", "건수", "최댓값"])
        for 분류, 값들 in sorted(묶음.items(), key=lambda x: -sum(x[1])):
            쓰기.writerow([분류, sum(값들), len(값들), max(값들)])
    print()
    print("결과를 %s 에 저장했습니다 (%d개 분류)" % (경로, len(묶음)))


def 찾기(남김, 찾을_이름, 설정):
    """분류 이름으로 검색해 그 분류만 요약한다. (feat ③)"""
    단위 = 설정["단위"]
    찾을_이름 = 이름_맞추기(찾을_이름)
    값들 = [값 for 날짜, 분류, 값 in 남김 if 분류 == 찾을_이름]

    print()
    if len(값들) == 0:
        있는_이름 = sorted(분류별로_묶기(남김))
        print("'%s' 은(는) 없습니다. 있는 분류: %s" % (찾을_이름, ", ".join(있는_이름)))
        return

    print("[%s 만 보기]" % 찾을_이름)
    print("  건수   : %d 건" % len(값들))
    print("  합계   : %s %s" % (format(sum(값들), ","), 단위))
    print("  평균   : %.1f %s" % (sum(값들) / len(값들), 단위))
    print("  최댓값 : %s %s" % (format(max(값들), ","), 단위))


def main():
    # sys.argv 는 명령에 적은 단어들의 목록입니다 ([0] 은 파일 이름 자신)
    if len(sys.argv) >= 2:
        도메인 = sys.argv[1]
    else:
        도메인 = config.사용할_도메인
    if 도메인 not in config.DOMAINS:
        print("'%s' 은(는) 없는 데이터입니다. 고를 수 있는 것: %s"
              % (도메인, ", ".join(config.DOMAINS)))
        return
    설정 = config.DOMAINS[도메인]
    print("=== %s 분석 ===" % 설정["이름"])

    행들 = 읽기(설정["파일"])
    print("읽은 행 수: %d" % len(행들))

    남김, 버림 = 정제(행들, 설정)
    print("분석할 행 수: %d" % len(남김))
    print("버린 행 수: %d  (%s)" % (
        sum(버림.values()),
        " · ".join("%s %d" % (k, v) for k, v in 버림.items())))

    if len(sys.argv) >= 3:
        찾기(남김, sys.argv[2], 설정)
        return

    분석하고_출력하기(남김, 설정)
    if len(남김) > 0:
        내보내기(분류별로_묶기(남김))


if __name__ == "__main__":
    main()
