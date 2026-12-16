
import pandas as pd
from pathlib import Path

# Βρίσκουμε τον κεντρικό φάκελο του έργου
project_root = Path(__file__).resolve().parents[1]

# Ορίζουμε τις διαδρομές των αρχείων
folder_data = project_root / "data"

input_path = folder_data / "Reviews.csv"
output_path = folder_data / "clean_reviews.csv"

# Ελέγχουμε αν υπάρχει το αρχικό dataset
if not input_path.is_file():
    raise FileNotFoundError(
        f"Δεν βρέθηκε το αρχείο:\n{input_path}"
    )

# Φορτώνουμε το αρχικό σύνολο δεδομένων
try:
    df = pd.read_csv(input_path)
except Exception as error:
    raise RuntimeError(
        f"Σφάλμα κατά τη φόρτωση του αρχείου: {error}"
    ) from error

# Ελέγχουμε αν υπάρχουν οι απαραίτητες στήλες
required_columns = [
    "Id",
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

# Αποθηκεύουμε τον αρχικό αριθμό εγγραφών
initial_rows = len(df)

# Εντοπίζουμε τις μη έγκυρες τιμές χρησιμότητας
invalid_rows = (
    (df["HelpfulnessNumerator"] < 0)
    | (df["HelpfulnessDenominator"] < 0)
    | (
        df["HelpfulnessNumerator"]
        > df["HelpfulnessDenominator"]
    )
)

# Αφαιρούμε τις μη έγκυρες εγγραφές
df = df.loc[~invalid_rows].copy()

# Υπολογίζουμε τον τελικό αριθμό εγγραφών
final_rows = len(df)

# Αποθηκεύουμε το καθαρισμένο σύνολο δεδομένων
df.to_csv(output_path, index=False)

# Εμφανίζουμε τα αποτελέσματα
print("\nΟ ΚΑΘΑΡΙΣΜΟΣ ΤΟΥ DATASET ΟΛΟΚΛΗΡΩΘΗΚΕ")

print("\nΑΡΧΙΚΟΣ ΑΡΙΘΜΟΣ ΕΓΓΡΑΦΩΝ:")
print(initial_rows)

print("\nΑΦΑΙΡΕΘΕΙΣΕΣ ΕΓΓΡΑΦΕΣ:")
print(initial_rows - final_rows)

print("\nΤΕΛΙΚΟΣ ΑΡΙΘΜΟΣ ΕΓΓΡΑΦΩΝ:")
print(final_rows)

print("\nΤΟ ΚΑΘΑΡΙΣΜΕΝΟ DATASET ΑΠΟΘΗΚΕΥΤΗΚΕ ΣΤΟ:")
print(output_path)
