# ΤΑ 4 ΑΡΧΕΙΑ ΠΡΟΕΤΟΙΜΑΣΙΑΣ ΤΟΥ DATASET (οποιος θέλει να τρεξει κωδικα οφειλει να εχει το dataset στο pc του)
# τα αρχεία τρέχουν με την εξής σειρα και η λειτουργικοτητα τους είναι η εξής:
# 1. inspect_dataset.py: εξετάζει το αρχικό dataset και μας δινει πληροφοριες για τη δομη του + το περιεχομενο
# 2. check_data.py: ελέγχει το dataset για πιθανά προβλήματα (π.χ. κενες τιμές, διπλότυπα, μη έγκυρες τιμές)
# 3. clear_dataset.py: καθαρίζει το dataset από μη έγκυρες εγγραφες και καθαρίζει το dataset -> παράγει ενα αρχείο csv με ονομα clean_reviews.csv
# 4. prepare_dataset.py: προετοιμάζει το dataset για ανάλυση και μετατρέπει τις ημερομηνίες σε datetime με unix timestamp -> παράγει ενα αρχείο csv με ονομα prepared_reviews.csv


from pathlib import Path
import pandas as pd

# Βρίσκουμε τον κεντρικό φάκελο του έργου
project_root = Path(__file__).resolve().parents[1]

# Ορίζουμε τη διαδρομή του αρχικού dataset
file_path = project_root / "data" / "Reviews.csv"

# Ελέγχουμε αν υπάρχει το αρχείο
if not file_path.is_file():
    raise FileNotFoundError(
        f"Δεν βρέθηκε το αρχείο:\n{file_path}"
    )

# Έλεγχος ονόματος αρχείου
if file_path.name.lower() != "reviews.csv":
    raise ValueError(
        "Πρέπει να επιλέξεις το αρχικό αρχείο Reviews.csv."
    )

# Φόρτωση dataset
try:
    df = pd.read_csv(file_path)
except Exception as error:
    raise RuntimeError(
        f"Αποτυχία ανάγνωσης του dataset: {error}"
    ) from error

# Εμφάνιση αριθμού γραμμών και στηλών
print("\nΔΙΑΣΤΑΣΕΙΣ DATASET")
print(df.shape)

# Εμφάνιση ονομάτων στηλών
print("\nΣΤΗΛΕΣ DATASET")
print(df.columns.tolist())

# Εμφάνιση πρώτων 5 εγγραφών
print("\nΠΡΩΤΕΣ 5 ΑΞΙΟΛΟΓΗΣΕΙΣ")
print(df.head())

# Εμφάνιση τύπων δεδομένων
print("\nΤΥΠΟΙ ΔΕΔΟΜΕΝΩΝ")
print(df.dtypes)

print("\nΗ ΕΠΙΘΕΩΡΗΣΗ ΤΟΥ DATASET ΟΛΟΚΛΗΡΩΘΗΚΕ!")
