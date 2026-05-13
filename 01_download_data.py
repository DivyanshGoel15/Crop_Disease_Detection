import kagglehub
import os
import shutil

# 1. Authenticate with your new token
os.environ["KAGGLE_USERNAME"] = "divyanshgoel15"
os.environ["KAGGLE_KEY"] = "KGAT_96ab95cbdb4ba8ed3f6c8af1641121d0"

# 2. Download the full dataset
path = kagglehub.dataset_download("abdallahalidev/plantvillage-dataset")

# 3. Cherry-pick only Potato folders
source_path = os.path.join(path, "plantvillage dataset", "color")
target_path = "./data/potato"

potato_folders = ["Potato___Early_blight", "Potato___Late_blight", "Potato___healthy"]

for folder in potato_folders:
    s = os.path.join(source_path, folder)
    d = os.path.join(target_path, folder)
    if os.path.exists(s):
        shutil.copytree(s, d, dirs_exist_ok=True)

print("✅ Potato data isolated in ./data/potato")