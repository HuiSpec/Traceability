import qrcode
from PIL import Image, ImageDraw, ImageFont
import os
from tqdm import tqdm
from concurrent.futures import ThreadPoolExecutor
import io

# 控制是否显示数据信息的开关
show_data = True  # 设置为True显示数据信息，设置为False不显示

# 控制是否加入logo的开关
include_logo = True  # 设置为True加入logo，设置为False不加入logo

# 读取数据的文件路径
data_file = r'111.txt'

# 保存二维码的文件夹路径
output_folder = r'111'

# 检查并创建输出文件夹（如果不存在）
if not os.path.exists(output_folder):
    os.makedirs(output_folder)

# 加载logo图像（如果include_logo为True）
if include_logo:
    logo_file = r'logo-纯黑色-小.png'  # 替换为你的logo文件路径
    logo = Image.open(logo_file).convert('RGBA')  # 提前转换为RGBA模式
else:
    logo = None

# 设置字体
try:
    font = ImageFont.truetype("arial.ttf", 30)
except IOError:
    font = ImageFont.load_default()

# 文本颜色
text_color = (0, 0, 0)

def generate_qr_code(index, data, logo, font, text_color, show_data, include_logo):
    # 实例化QRCode生成qr对象
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=10,
        border=4
    )

    # 传入数据
    qr.add_data(data)
    qr.make(fit=True)

    # 生成二维码
    img = qr.make_image().convert('RGB')

    # 获取图片的宽度和高度
    width, height = img.size

    # 如果include_logo为True，则将logo粘贴到二维码中心
    if include_logo:
        # 调整logo大小
        logo_size = int(width * 0.3)  # logo大小设置为二维码宽度的30%
        logo_resized = logo.resize((logo_size, logo_size), Image.LANCZOS)

        # 计算logo粘贴的位置（二维码中心）
        logo_x = int((width - logo_size) / 2)
        logo_y = int((height - logo_size) / 2)

        # 将logo粘贴到二维码中心
        img.paste(logo_resized, (logo_x, logo_y), mask=logo_resized.split()[3])

    # 创建一个ImageDraw对象，用于在图片上绘制文本
    draw = ImageDraw.Draw(img)

    # 在左上角绘制文本（根据开关决定是否执行）
    if show_data:
        draw.text((0, 0), data, font=font, fill=text_color)

    # 将图像保存到内存中
    img_byte_arr = io.BytesIO()
    img.save(img_byte_arr, format='PNG')
    img_byte_arr = img_byte_arr.getvalue()

    return index, img_byte_arr


# 读取数据文件
# 读取数据文件
with open(data_file, 'r') as file:
    lines = file.readlines()

# 去除每行末尾的换行符
lines = [line.strip() for line in lines]

# 使用ThreadPoolExecutor来并行生成二维码
with ThreadPoolExecutor(max_workers=os.cpu_count()) as executor:
    # 使用tqdm显示进度条
    results = list(tqdm(executor.map(lambda i, d: generate_qr_code(i, d, logo, font, text_color, show_data, include_logo), 
               range(len(lines)), lines), desc='Generating QR Codes', total=len(lines)))


# 保存所有二维码图像到磁盘
for index, img_byte_arr in results:
    img_file = os.path.join(output_folder, f'qr_code_{index + 1}.png')
    with open(img_file, 'wb') as img_file:
        img_file.write(img_byte_arr)
