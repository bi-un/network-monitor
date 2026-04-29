import psutil
import time
import os
import json
import matplotlib.pyplot as plt
from datetime import datetime

LOG_FILE = "network_speed_log.json"
speed_records = []

def get_network_speed():
    # 1초 동안의 네트워크 I/O 측정
    io_1 = psutil.net_io_counters()
    time.sleep(1)
    io_2 = psutil.net_io_counters()

    # 바이트를 MB로 변환 (1 MB = 1024 * 1024 Bytes)
    download_speed = (io_2.bytes_recv - io_1.bytes_recv) / (1024 * 1024)
    upload_speed = (io_2.bytes_sent - io_1.bytes_sent) / (1024 * 1024)

    return download_speed, upload_speed

def measure_speed():
    print("\n속도 측정 중입니다. 잠시만 기다려주세요...")
    dl_speed, ul_speed = get_network_speed()
    
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    record = {
        "time": timestamp,
        "download_mbps": round(dl_speed, 2),
        "upload_mbps": round(ul_speed, 2)
    }
    
    speed_records.append(record)
    save_records()
    
    print(f"\n[{timestamp}] 측정 결과:")
    print(f"다운로드 속도: {dl_speed:.2f} MB/s")
    print(f"업로드 속도: {ul_speed:.2f} MB/s")

def save_records():
    with open(LOG_FILE, 'w', encoding='utf-8') as f:
        json.dump(speed_records, f, ensure_ascii=False, indent=4)

def load_records():
    global speed_records
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, 'r', encoding='utf-8') as f:
            try:
                speed_records = json.load(f)
            except json.JSONDecodeError:
                speed_records = []

def show_records():
    print("\n--- 시간대별 속도 기록 ---")
    if not speed_records:
        print("저장된 기록이 없습니다.")
        return
    
    for idx, record in enumerate(speed_records, 1):
        print(f"{idx}. [{record['time']}] 다운로드: {record['download_mbps']} MB/s | 업로드: {record['upload_mbps']} MB/s")

def show_network_processes():
    print("\n--- 네트워크 사용 프로세스 목록 ---")
    try:
        connections = psutil.net_connections(kind='inet')
    except psutil.AccessDenied:
        print("접근 권한이 부족하여 전체 프로세스 목록을 불러올 수 없습니다. (관리자 권한으로 실행 권장)")
        return
    
    if not connections:
        print("현재 확인 가능한 네트워크 연결이 없습니다.")
        return
        
    print(f"{'PID':<8} {'이름':<20} {'상태':<15} {'로컬 주소':<25}")
    print("-" * 70)
    
    seen_pids = set()
    for conn in connections:
        if conn.pid and conn.pid not in seen_pids:
            seen_pids.add(conn.pid)
            try:
                process = psutil.Process(conn.pid)
                p_name = process.name()
                laddr = f"{conn.laddr.ip}:{conn.laddr.port}"
                status = conn.status
                print(f"{conn.pid:<8} {p_name[:19]:<20} {status:<15} {laddr:<25}")
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
    print("-" * 70)

def plot_graph():
    if not speed_records:
        print("\n그래프를 그릴 데이터가 없습니다. 먼저 속도를 측정해주세요.")
        return
        
    times = [r['time'].split()[1] for r in speed_records] # 시간만 추출
    downloads = [r['download_mbps'] for r in speed_records]
    uploads = [r['upload_mbps'] for r in speed_records]

    plt.figure(figsize=(10, 5))
    plt.plot(times, downloads, label='Download (MB/s)', color='blue', marker='o')
    plt.plot(times, uploads, label='Upload (MB/s)', color='red', marker='x')
    
    plt.title('시간대별 네트워크 속도 (Network Speed over Time)')
    plt.xlabel('시간 (Time)')
    plt.ylabel('속도 (MB/s)')
    plt.xticks(rotation=45)
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    
    try:
        plt.show()
    except Exception as e:
        print("\n그래프 창을 띄울 수 없습니다. 'network_speed_graph.png'로 저장합니다.")
        plt.savefig('network_speed_graph.png')

def print_menu():
    print("\n" + "="*40)
    print(" 🌐 네트워크 속도 모니터 (Network Monitor) 🌐")
    print("="*40)
    print(" 1. 실시간 다운로드/업로드 속도 측정")
    print(" 2. 시간대별 속도 기록 보기")
    print(" 3. 네트워크 사용 프로세스 목록 확인")
    print(" 4. 측정 결과 그래프 시각화")
    print(" 5. 프로그램 종료")
    print("="*40)

def main():
    load_records()
    while True:
        print_menu()
        choice = input("원하시는 메뉴 번호를 입력하세요: ")
        
        if choice == '1':
            measure_speed()
        elif choice == '2':
            show_records()
        elif choice == '3':
            show_network_processes()
        elif choice == '4':
            plot_graph()
        elif choice == '5':
            print("프로그램을 종료합니다. 감사합니다.")
            break
        else:
            print("잘못된 입력입니다. 1~5 사이의 숫자를 입력해주세요.")

if __name__ == "__main__":
    # Windows 환경에서 matplotlib 한글 깨짐 방지 폰트 설정
    plt.rcParams['font.family'] = 'Malgun Gothic'
    plt.rcParams['axes.unicode_minus'] = False
    
    main()
