import pandas as pd
from pathlib import Path

# Βρίσκουμε τον κεντρικό φάκελο του project
project_root = Path(__file__).resolve().parents[2]

# Διαδρομή αρχικού dataset
input_path = project_root / "data" / "Reviews.csv"

# Διαδρομή καθαρισμένου dataset
output_path = project_root / "data" / "Reviews_clean.csv"

# Φόρτωση αρχικού dataset
df = pd.read_csv(input_path)

# Αρχικός αριθμός εγγραφών
initial_rows = len(df)

# Αφαίρεση εγγραφών με μη έγκυρες τιμές Helpfulness
df = df[
    (df["HelpfulnessNumerator"] <= df["HelpfulnessDenominator"])
]

# Αριθμός εγγραφών μετά τον καθαρισμό
final_rows = len(df)

# Αποθήκευση καθαρισμένου dataset
df.to_csv(output_path, index=False)

# Εμφάνιση αποτελεσμάτων
print("DATA CLEANING COMPLETED")
print("Initial rows:", initial_rows)
print("Removed rows:", initial_rows - final_rows)
print("Final rows:", final_rows)
print("Saved file:", output_path)
