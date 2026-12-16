
import pandas as pd
from pathlib import Path

# Βρίσκουμε τον κεντρικό φάκελο του έργου
project_root = Path(__file__).resolve().parents[1]

# Ορίζουμε τις διαδρομές των αρχείων
folder_data = project_root / "data"

input_path = folder_data / "clean_reviews.csv"
output_path = folder_data / "prepared_reviews.csv"

# Ελέγχουμε αν υπάρχει το καθαρισμένο dataset
if not input_path.is_file():
    raise FileNotFoundError(
        f"Δεν βρέθηκε το αρχείο:\n{input_path}\n"
        "Εκτέλεσε πρώτα το clear_dataset.py."
    )

# Φορτώνουμε το καθαρισμένο σύνολο δεδομένων
try:
    df = pd.read_csv(input_path)
except Exception as error:
    raise RuntimeError(
        f"Σφάλμα κατά τη φόρτωση του αρχείου: {error}"
    ) from error

# Ελέγχουμε αν υπάρχει η στήλη Time
if "Time" not in df.columns:
    raise ValueError(
        "Δεν βρέθηκε η στήλη Time στο dataset."
    )

# Μετατρέπουμε τις χρονικές τιμές σε αριθμούς
timestamps = pd.to_numeric(df["Time"], errors="coerce")

# Ελέγχουμε αν υπάρχουν μη έγκυρες χρονικές τιμές
if timestamps.isna().any():
    raise ValueError(
        f"Βρέθηκαν {timestamps.isna().sum()} "
        "μη έγκυρες χρονικές τιμές."
    )

# Διατηρούμε τις αρχικές χρονικές τιμές Unix
df["Time"] = timestamps

# Μετατρέπουμε τα Unix timestamps σε ημερομηνίες
df["Date"] = pd.to_datetime(
    df["Time"],
    unit="s",
    errors="coerce",
    utc=True
)

# Ελέγχουμε αν η μετατροπή ολοκληρώθηκε σωστά
if df["Date"].isna().any():
    raise ValueError(
        f"Η μετατροπή απέτυχε για "
        f"{df['Date'].isna().sum()} εγγραφές."
    )

# Αποθηκεύουμε το προετοιμασμένο σύνολο δεδομένων
df.to_csv(output_path, index=False)

# Εμφανίζουμε τα αποτελέσματα
print("\nΗ ΠΡΟΕΤΟΙΜΑΣΙΑ ΤΟΥ DATASET ΟΛΟΚΛΗΡΩΘΗΚΕ")

print("\nΣΥΝΟΛΙΚΟΣ ΑΡΙΘΜΟΣ ΕΓΓΡΑΦΩΝ:")
print(len(df))

print("\nΠΡΩΤΕΣ 5 ΗΜΕΡΟΜΗΝΙΕΣ:")
print(df[["Time", "Date"]].head())

print("\nΧΡΟΝΙΚΟ ΕΥΡΟΣ:")
print("Παλαιότερη ημερομηνία:", df["Date"].min())
print("Νεότερη ημερομηνία:", df["Date"].max())

print("\nΤΟ ΑΡΧΕΙΟ ΑΠΟΘΗΚΕΥΤΗΚΕ ΣΤΟ:")
print(output_path)
