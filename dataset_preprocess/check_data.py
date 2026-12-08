
import pandas as pd
from pathlib import Path

# Βρίσκουμε τον κεντρικό φάκελο του project
project_root = Path(__file__).resolve().parents[2]

# Ορίζουμε τη διαδρομή του dataset
file_path = project_root / "data" / "Reviews.csv"

# Διαβάζουμε το αρχείο CSV
df = pd.read_csv(file_path)

# 1. Έλεγχος κενών τιμών
print("\n--- MISSING VALUES ---")
print(df.isna().sum())

# 2. Έλεγχος διπλότυπων εγγραφών
print("\n--- DUPLICATE ROWS ---")
print(df.duplicated().sum())

# 3. Έλεγχος διπλότυπων Id
print("\n--- DUPLICATE IDS ---")
print(df["Id"].duplicated().sum())

# 4. Ελάχιστες και μέγιστες τιμές των διαστάσεων
print("\n--- DIMENSION RANGES ---")

dimensions = [
    "Score",
    "Time",
    "HelpfulnessNumerator",
    "HelpfulnessDenominator"
]

for column in dimensions:
    print(
        column,
        "Min:", df[column].min(),
        "Max:", df[column].max()
    )

# 5. Έλεγχος μη έγκυρων τιμών Helpful​​ness
invalid_helpfulness = (
    (df["HelpfulnessNumerator"] < 0)
    | (df["HelpfulnessDenominator"] < 0)
    | (df["HelpfulnessNumerator"] > df["HelpfulnessDenominator"])
)

print("\n--- INVALID HELPFULNESS ROWS ---")
print(invalid_helpfulness.sum())

# 6. Έλεγχος ημερομηνιών
dates = pd.to_datetime(
    df["Time"],
    unit="s",
    errors="coerce",
    utc=True
)

print("\n--- TIME RANGE ---")
print("Earliest date:", dates.min())
print("Latest date:", dates.max())
print("Invalid timestamps:", dates.isna().sum())


# 7. Εμφάνιση των προβληματικών εγγραφών Helpfulness
print("\n--- DETAILS OF INVALID HELPFULNESS ROWS ---")

print(
    df.loc[
        invalid_helpfulness,
        [
            "Id",
            "HelpfulnessNumerator",
            "HelpfulnessDenominator",
            "Score",
            "Time"
        ]
    ]
)
