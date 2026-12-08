# ΤΑ 4 ΑΡΧΕΙΑ ΠΡΟΕΤΟΙΜΑΣΙΑΣ ΤΟΥ DATASET (οποιος θέλει να τρεξει κωδικα οφειλει να εχει το dataset στο pc του)
# τα αρχεία τρέχουν με την εξής σειρα και η λειτουργικοτητα τους είναι η εξής:
# 1. inspect_dataset.py: εξετάζει το αρχικό dataset και μας δινει πληροφοριες για τη δομη του + το περιεχομενο
# 2. check_data.py: ελέγχει το dataset για πιθανά προβλήματα (π.χ. κενες τιμές, διπλότυπα, μη έγκυρες τιμές)
# 3. clear_dataset.py: καθαρίζει το dataset από μη έγκυρες εγγραφες και καθαρίζει το dataset -> παράγει ενα αρχείο csv με ονομα clean_reviews.csv
# 4. prepare_dataset.py: προετοιμάζει το dataset για ανάλυση και μετατρέπει τις ημερομηνίες σε datetime με unix timestamp -> παράγει ενα αρχείο csv με ονομα prepared_reviews.csv

import pandas as pd

# Ορισμός της διαδρομής του αρχείου CSV
file_path = "data/Reviews.csv"

# Φόρτωση του dataset
df = pd.read_csv(file_path)

# Εμφάνιση του αριθμού γραμμών και στηλών
print("ΔΙΑΣΤΑΣΕΙΣ DATASET")
print(df.shape)

# Εμφάνιση ονομάτων στηλών
print("\nΣΤΗΛΕΣ DATASET")
print(df.columns.tolist())

# Εμφάνιση των πρώτων 5 εγγραφών
print("\nΠΡΩΤΕΣ 5 ΑΞΙΟΛΟΓΗΣΕΙΣ")
print(df.head())

# Εμφάνιση τύπων δεδομένων
print("\nΤΥΠΟΙ ΔΕΔΟΜΕΝΩΝ")
print(df.dtypes)
