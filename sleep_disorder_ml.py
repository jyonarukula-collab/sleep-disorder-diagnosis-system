import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import classification_report, accuracy_score
from imblearn.over_sampling import SMOTE
import pickle

print("🚀 Sleep Disorder ML Model Training Started...")

# -------------------------------
# 1. Load Dataset
# -------------------------------
csv_path = r"C:\sleep_disorder_project\New Microsoft Excel Worksheet.csv"
df = pd.read_csv(csv_path)
print("✅ CSV Loaded Successfully!")
print("Total Rows Loaded:", len(df))

# -------------------------------
# 2. Drop Person ID if present
# -------------------------------
if 'Person ID' in df.columns:
    df = df.drop(columns=['Person ID'])

# -------------------------------
# 3. Remove rows where Sleep Disorder is missing
# -------------------------------
df = df.dropna(subset=['Sleep Disorder'])

# -------------------------------
# 4. Encode categorical columns
# -------------------------------
label_encoders = {}
for col in df.select_dtypes(include=['object']).columns:
    le = LabelEncoder()
    df[col] = le.fit_transform(df[col].astype(str))
    label_encoders[col] = le

print("🔠 Encoding Completed!")

# -------------------------------
# 5. Split features and target
# -------------------------------
X = df.drop('Sleep Disorder', axis=1)
y = df['Sleep Disorder']

# -------------------------------
# 6. Train-Test Split
# -------------------------------
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=42
)

# -------------------------------
# 7. Balance classes using SMOTE
# -------------------------------
print("⚙️ Balancing data using SMOTE...")
smote = SMOTE(random_state=42)
X_train_res, y_train_res = smote.fit_resample(X_train, y_train)

print("\nBefore SMOTE:")
print(y_train.value_counts())

print("\nAfter SMOTE:")
print(pd.Series(y_train_res).value_counts())

# -------------------------------
# 8. Train Random Forest Model
# -------------------------------
model = RandomForestClassifier(
    n_estimators=150,
    max_depth=12,
    random_state=42
)

model.fit(X_train_res, y_train_res)

# -------------------------------
# 9. Evaluate Model
# -------------------------------
y_pred = model.predict(X_test)

print("\n🎯 Model Accuracy:", round(accuracy_score(y_test, y_pred), 3))
print("\n📊 Classification Report:\n")
print(classification_report(y_test, y_pred))

# -------------------------------
# 10. Save Model + Encoders
# -------------------------------
pickle.dump(model, open("model.pkl", "wb"))
pickle.dump(label_encoders, open("encoders.pkl", "wb"))

print("\n💾 Model and Encoders Saved Successfully!")
print("🚀 Training Completed!")
