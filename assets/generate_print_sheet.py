"""
ArUco 마커 프린트 시트 생성 스크립트

4개의 마커를 A4 한 장에 배치하여 프린트용 PDF/PNG로 저장합니다.
각 마커에 ID 번호와 부착 위치 안내가 포함됩니다.
"""
import cv2
import numpy as np

# A4 해상도 (300 DPI 기준) — 가로(landscape)
A4_W, A4_H = 3508, 2480
aruco_dict = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)

# 흰 배경 A4 캔버스
canvas = np.ones((A4_H, A4_W), dtype=np.uint8) * 255

# 마커 크기 설정
MARKER_SIZE = 354  # 마커 크기(px) — 3cm x 3cm @ 300 DPI
MARGIN = 60  # 마커 중심 기준으로 용지 모서리까지의 거리

# 목표 배치 (프로젝트 규약):
# ID 0 = Left-Bottom, ID 1 = Right-Bottom, ID 2 = Right-Top, ID 3 = Left-Top

# 픽셀-cm 변환 계수 (300 DPI 기준)
PX_PER_CM = 3508 / 29.7

for marker_id in (0, 1, 2, 3):
    # 행/열 결정: col 0=left, 1=right / row 0=top, 1=bottom
    if marker_id == 0:  # Left-Bottom
        col, row = 0, 1
        label = "ID 0  Left-Bottom  (Corner 0)"
    elif marker_id == 1:  # Right-Bottom
        col, row = 1, 1
        label = "ID 1  Right-Bottom (Corner 1)"
    elif marker_id == 2:  # Right-Top
        col, row = 1, 0
        label = "ID 2  Right-Top    (Corner 2)"
    else:  # marker_id == 3: Left-Top
        col, row = 0, 0
        label = "ID 3  Left-Top     (Corner 3)"

    # 마커 중심 기준 좌표 계산 (main.py와 동기화)
    x_center = MARGIN + MARKER_SIZE // 2 if col == 0 else A4_W - MARGIN - MARKER_SIZE // 2
    y_center = MARGIN + MARKER_SIZE // 2 if row == 0 else A4_H - MARGIN - MARKER_SIZE // 2
    x = x_center - MARKER_SIZE // 2
    y = y_center - MARKER_SIZE // 2

    # 마커 생성
    base_size = max(MARKER_SIZE - 100, 100)
    raw_marker = cv2.aruco.generateImageMarker(aruco_dict, marker_id, base_size)
    pad = (MARKER_SIZE - raw_marker.shape[0]) // 2
    marker_img = np.ones((MARKER_SIZE, MARKER_SIZE), dtype=np.uint8) * 255
    marker_img[pad:pad+raw_marker.shape[0], pad:pad+raw_marker.shape[1]] = raw_marker

    # 캔버스에 삽입
    end_y = min(y + MARKER_SIZE, A4_H)
    end_x = min(x + MARKER_SIZE, A4_W)
    canvas[y:end_y, x:end_x] = marker_img[:end_y-y, :end_x-x]

    # 라벨: 상단 마커는 아래에, 하단 마커는 위에 표시
    font_scale = 0.7  # 라벨 글자 크기 축소
    if row == 0:
        label_y = y + MARKER_SIZE + 24
    else:
        # 하단 마커는 마커 바로 위에 표시
        label_y = y - 8
        if label_y < 12:
            label_y = y + MARKER_SIZE + 24

    cv2.putText(canvas, label, (x, label_y), cv2.FONT_HERSHEY_SIMPLEX, font_scale, 0, 2)

# 보정값 출력 (main.py와 동기화 확인용)
marker_center_cm = [
    (round((MARGIN + MARKER_SIZE // 2) / PX_PER_CM, 2), round((MARGIN + MARKER_SIZE // 2) / PX_PER_CM, 2)),  # ID 0
    (round((A4_W - MARGIN - MARKER_SIZE // 2) / PX_PER_CM, 2), round((MARGIN + MARKER_SIZE // 2) / PX_PER_CM, 2)),  # ID 1
    (round((A4_W - MARGIN - MARKER_SIZE // 2) / PX_PER_CM, 2), round((A4_H - MARGIN - MARKER_SIZE // 2) / PX_PER_CM, 2)),  # ID 2
    (round((MARGIN + MARKER_SIZE // 2) / PX_PER_CM, 2), round((A4_H - MARGIN - MARKER_SIZE // 2) / PX_PER_CM, 2)),  # ID 3
]

cv2.imwrite("data/aruco_print_sheet.png", canvas)
print("프린트 시트 저장 완료: data/aruco_print_sheet.png")

print("\n마커 중심 좌표 (cm) — main.py 설정값과 비교:")
for i, (x_cm, y_cm) in enumerate(marker_center_cm):
    print(f"  ID {i}: ({x_cm}, {y_cm}) cm")

print("\nA4를 가로(landscape)로, 100% 크기(확대/축소 없이)로 프린트하세요.")
