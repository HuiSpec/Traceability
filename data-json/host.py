import json

# 读取host_data.txt文件中的host_id
def read_host_ids(file_path):
    with open(file_path, 'r') as file:
        host_ids = [line.strip() for line in file]
    return host_ids

# 读取hosts.json文件中的现有数据
def read_existing_json(file_path):
    with open(file_path, 'r', encoding='utf-8') as file:
        existing_data = json.load(file)
    return existing_data

# 生成新的location信息
def generate_new_locations(existing_data, new_host_ids):
    existing_locations = {item['location'] for item in existing_data}
    new_locations = []
    counter = len(existing_locations) + 1  # 从现有location的数量加一开始编号
    
    for host_id in new_host_ids:
        while True:
            location = f"中国贵州省贵阳市花溪区{counter}号果园"
            if location not in existing_locations:
                new_locations.append(location)
                existing_locations.add(location)
                break
            counter += 1
    
    return new_locations

# 将新的host_ids和location信息添加到现有数据中
def update_json_data(existing_data, new_host_ids, new_locations):
    for host_id, location in zip(new_host_ids, new_locations):
        existing_data.append({
            "host_id": host_id,
            "location": location
        })
    return existing_data

# 将JSON数据保存到文件
def save_json_data(json_data, file_path):
    with open(file_path, 'w', encoding='utf-8') as file:
        json.dump(json_data, file, ensure_ascii=False, indent=4)

# 主函数
def main():
    host_ids = read_host_ids('data/host_data.txt')
    existing_data = read_existing_json('resource/hosts.json')
    
    # 筛选出在host_data.txt中但不在hosts.json中的新的host_id
    existing_host_ids = {item['host_id'] for item in existing_data}
    new_host_ids = [host_id for host_id in host_ids if host_id not in existing_host_ids]
    
    # 生成新的location信息
    new_locations = generate_new_locations(existing_data, new_host_ids)
    
    # 更新或添加新的host_id及其location信息
    updated_data = update_json_data(existing_data, new_host_ids, new_locations)
    
    # 保存更新后的JSON数据到resource/hosts.json文件
    save_json_data(updated_data, 'resource/hosts.json')
    print("JSON文件已更新：resource/hosts.json")

if __name__ == '__main__':
    main()
