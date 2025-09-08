import socket
import json
import os
import re
import fcntl
from datetime import datetime  # 导入 datetime 模块
import mysql.connector  # 导入 MySQL 连接器

SYNC_THRESHOLD = 2
box_count = 0
file_paths = ['./resource/boxes1.json', './resource/boxes2.json']
lock_paths = [path + '.lock' for path in file_paths]
current_file_index = 0

# 数据库连接配置
db_config = {
    'user': 'text',
    'password': 'liwenhui211314',
    'host': '192.168.1.104',
    'database': 'text',
    'port':'3306'
}

def start_server(port):
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind(('', port))
    server_socket.listen(5)
    print(f"服务器开始监听端口 {port}")
    
    while True:
        client_socket, addr = server_socket.accept()
        print(f"收到连接请求，地址：{addr}")
        
        data = client_socket.recv(1024)
        if data:
            print(f"收到数据: {data.decode('utf-8')}")
            save_to_json(data.decode('utf-8'))
        else:
            print("未收到数据。")
        
        client_socket.close()

def save_to_json(data):
    global box_count, current_file_index
    
    file_path = file_paths[current_file_index]
    lock_path = lock_paths[current_file_index]
    
    # 创建锁文件（如果不存在）
    if not os.path.exists(lock_path):
        with open(lock_path, 'w') as lock_file:
            pass  # 创建空文件
    
    with open(lock_path, 'w') as lock_file:
        fcntl.flock(lock_file, fcntl.LOCK_EX)  # 获取独占锁
        try:
            if not os.path.exists(file_path) or os.path.getsize(file_path) == 0:
                with open(file_path, 'w', encoding='utf-8') as file:
                    json.dump([], file, ensure_ascii=False, indent=4)
                print(f"创建或清空了 JSON 文件 {file_path}。")

            with open(file_path, 'r', encoding='utf-8') as file:
                try:
                    boxes = json.load(file)
                    print(f"当前 {file_path} 文件中的数据: {boxes}")
                except json.JSONDecodeError:
                    print(f"JSON文件格式错误，重置为空数组: {file_path}")
                    boxes = []
                    print(f"重置后的数据: {boxes}")

            pattern = r"H(\w+)L(\w+)B(.+)"
            match = re.match(pattern, data.strip())
            if match:
                host_id = match.group(1)
                production_line_id = match.group(2)
                box_id = match.group(3)  # 直接使用 match.group(3) 获取 box_id

                # 获取当前时间并格式化
                Factory_time = datetime.now().isoformat()  # 使用 ISO 8601 格式化时间

                new_box = {
                    "box_id": box_id,
                    "production_line_id": production_line_id,
                    "host_id": host_id,
                    "Factory_time": Factory_time,  # 添加时间字段
                }
                boxes.append(new_box)

                with open(file_path, 'w', encoding='utf-8') as file:
                    json.dump(boxes, file, ensure_ascii=False, indent=4)
                print(f"新的 JSON 数据已添加到 {file_path} 文件。")
                
                # 检查数据条数是否达到阈值
                if len(boxes) >= SYNC_THRESHOLD:
                    sync_signal(file_path)
                    current_file_index = (current_file_index + 1) % 2  # 切换到另一个文件
                    box_count = 0  # 重置计数器
                    print(f"数据条数达到阈值，通知同步文件 {file_path} 并切换到 {file_paths[current_file_index]}。")
            else:
                print("数据格式不正确，无法提取有效信息。")
        finally:
            fcntl.flock(lock_file, fcntl.LOCK_UN)  # 释放锁

            print(f"释放了锁文件 {lock_path} 的锁。")



def sync_signal(file_path):
    signal_path = './resource/sync_signal.txt'  # 修改路径以保持一致
    
    with open(signal_path, 'w') as signal_file:
        fcntl.flock(signal_file, fcntl.LOCK_EX)  # 获取独占锁
        try:
            signal_file.write(file_path)
            print(f"写入了信号文件 {signal_path}，内容: {file_path}")
        finally:
            fcntl.flock(signal_file, fcntl.LOCK_UN)  # 释放锁
            print(f"释放了信号文件 {signal_path} 的锁。")


def ensure_signal_file_exists():
    signal_path = './resource/sync_signal.txt'  # 修改路径以保持一致
    if not os.path.exists(signal_path):
        with open(signal_path, 'w') as signal_file:
            pass  # 创建空文件
        print(f"创建了信号文件 {signal_path}。")

def ensure_resource_directory_exists():
    resource_dir = './resource'
    if not os.path.exists(resource_dir):
        os.makedirs(resource_dir)
        print(f"创建了资源文件夹 {resource_dir}。")

if __name__ == '__main__':
    ensure_resource_directory_exists()
    ensure_signal_file_exists()
    start_server(7777)
