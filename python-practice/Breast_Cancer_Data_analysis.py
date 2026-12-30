import pandas as pd
from sklearn.datasets import load_breast_cancer

cancer = load_breast_cancer()

# Read the built-in dataset notes
print(cancer.DESCR[:800])

# Convert to a pandas DataFrame for exploration
df = pd.DataFrame(cancer.data, columns=cancer.feature_names)
df["target"] = cancer.target

print("Shape:", df.shape)  # (569, 31)
print("Missing values:", df.isna().sum().sum())
print(df["target"].value_counts())  # 1: 357, 0: 212
print(df.describe().T[["mean", "std", "min", "50%", "max"]].head(10))
