
import pandas as pd
from pathlib import Path

# Βρίσκουμε τον κεντρικό φάκελο του έργου
project_root = Path(__file__).resolve().parents[1]

# Ορίζουμε τη διαδρομή του αρχικού dataset
file_path = project_root / "data" / "Reviews.csv"

# Ελέγχουμε αν υπάρχει το αρχείο
if not file_path.is_file():
    raise FileNotFoundError(
        f"Δεν βρέθηκε το αρχείο:\n{file_path}"
    )

# Φορτώνουμε το αρχικό σύνολο δεδομένων
try:
    df = pd.read_csv(file_path)
except Exception as error:
    raise RuntimeError(
        f"Σφάλμα κατά τη φόρτωση του αρχείου: {error}"
    ) from error

# Ελέγχουμε αν υπάρχουν οι απαραίτητες στήλες
required_columns = [
    "Id",
    "Score",
    "Time",
    "HelpfulnessNumerator",
    "HelpfulnessDenominator"
]

missing_columns = [
    column for column in required_columns
    if column not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Λείπουν οι απαραίτητες στήλες: {missing_columns}"
    )

# Εμφανίζουμε τις ελλιπείς τιμές
print("\nΕΛΛΙΠΕΙΣ ΤΙΜΕΣ")
print(df.isnull().sum())

# Ελέγχουμε τις διπλότυπες εγγραφές
print("\nΔΙΠΛΟΤΥΠΕΣ ΕΓΓΡΑΦΕΣ")
print(df.duplicated().sum())

# Ελέγχουμε τα διπλότυπα αναγνωριστικά
print("\nΔΙΠΛΟΤΥΠΑ ΑΝΑΓΝΩΡΙΣΤΙΚΑ")
print(df["Id"].duplicated().sum())

# Εμφανίζουμε τις ελάχιστες και μέγιστες τιμές
print("\nΕΛΑΧΙΣΤΕΣ ΚΑΙ ΜΕΓΙΣΤΕΣ ΤΙΜΕΣ")

for column in [
    "Score",
    "Time",
    "HelpfulnessNumerator",
    "HelpfulnessDenominator"
]:
    print(
        f"{column}: Ελάχιστο = {df[column].min()}, "
        f"Μέγιστο = {df[column].max()}"
    )

# Εντοπίζουμε μη έγκυρες τιμές χρησιμότητας
invalid_helpfulness = (
    (df["HelpfulnessNumerator"] < 0)
    | (df["HelpfulnessDenominator"] < 0)
    | (
        df["HelpfulnessNumerator"]
        > df["HelpfulnessDenominator"]
    )
)

print("\nΜΗ ΕΓΚΥΡΕΣ ΤΙΜΕΣ ΧΡΗΣΙΜΟΤΗΤΑΣ")
print(invalid_helpfulness.sum())

# Εμφανίζουμε τις προβληματικές εγγραφές
print("\nΠΡΟΒΛΗΜΑΤΙΚΕΣ ΕΓΓΡΑΦΕΣ")
print(
    df.loc[
        invalid_helpfulness,
        [
            "Id",
            "HelpfulnessNumerator",
            "HelpfulnessDenominator"
        ]
    ].head(10)
)

# Μετατρέπουμε τις χρονικές τιμές σε αριθμούς
timestamps = pd.to_numeric(df["Time"], errors="coerce")

# Μετατρέπουμε τα Unix timestamps σε ημερομηνίες
dates = pd.to_datetime(
    timestamps,
    unit="s",
    errors="coerce",
    utc=True
)

# Εμφανίζουμε το χρονικό εύρος
print("\nΧΡΟΝΙΚΟ ΕΥΡΟΣ")
print("Παλαιότερη ημερομηνία:", dates.min())
print("Νεότερη ημερομηνία:", dates.max())
print("Μη έγκυρες χρονικές τιμές:", dates.isna().sum())

print("\nΟ ΕΛΕΓΧΟΣ ΤΟΥ DATASET ΟΛΟΚΛΗΡΩΘΗΚΕ")
