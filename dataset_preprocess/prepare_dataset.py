
import pandas as pd
from pathlib import Path

# Βρίσκουμε τον κεντρικό φάκελο του project
project_root = Path(__file__).resolve().parents[2]

# Διαδρομές αρχείων
input_path = project_root / "data" / "Reviews_clean.csv"
output_path = project_root / "data" / "Reviews_prepared.csv"

# Φόρτωση καθαρισμένου dataset
df = pd.read_csv(input_path)

# Μετατροπή Unix timestamp σε ημερομηνία
df["Date"] = pd.to_datetime(
    df["Time"],
    unit="s",
    utc=True
)

# Αποθήκευση προετοιμασμένου dataset
df.to_csv(output_path, index=False)

# Εμφάνιση αποτελεσμάτων
print("DATASET PREPARATION COMPLETED")
print("Total rows:", len(df))

print("\nFIRST 5 DATES")
print(df[["Time", "Date"]].head())

print("\nDATE RANGE")
print("Earliest:", df["Date"].min())
print("Latest:", df["Date"].max())

print("\nSaved file:", output_path)
