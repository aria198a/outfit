import os

# 修正後的路徑
main_dir = "for_CLIP_clothing/for_CLIP_clothing/IMAGES/"

images_files = []

# 檢查路徑是否存在，避免再次落空
if os.path.exists(main_dir):
    for dir_path, dir_names, file_names in os.walk(main_dir):
        for file in file_names:
            # 建議加上副檔名判斷，排除掉一些系統暫存檔（如 .DS_Store）
            if file.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')):
                images_files.append(os.path.join(dir_path, file))
    print(f"成功！找到照片數量: {len(images_files)}")
else:
    print(f"路徑依然不正確，請檢查：{os.path.abspath(main_dir)}")