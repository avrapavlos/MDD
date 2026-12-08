
"""
KD-TREE BENCHMARK
-----------------
Πειραματική αξιολόγηση της υλοποίησης KDTree.

Μετρήσεις που πραγματοποιούνται:
1. Build       : Κατασκευή του δέντρου.
2. Search      : Αναζήτηση εγγραφής με βάση το Id.
3. Insert      : Εισαγωγή νέων εγγραφών.
4. Update      : Ενημέρωση εγγραφών.
5. Delete      : Διαγραφή εγγραφών.
6. Range Query : Χωρική αναζήτηση σε 4 διαστάσεις.

Επιπλέον:
- Μέτρηση μνήμης.
- Σύγκριση Range Query με Brute Force.
- Έλεγχος ορθότητας των αποτελεσμάτων.
- Μέτρηση επισκέψεων κόμβων.
- Δημιουργία γραφημάτων.
- Αποθήκευση αποτελεσμάτων σε CSV.
"""

# ---------------------------------------------------------
# 1. ΕΙΣΑΓΩΓΕΣ ΒΙΒΛΙΟΘΗΚΩΝ
# ---------------------------------------------------------

import argparse
import csv
import gc
import sys
import time
import tracemalloc

from pathlib import Path

import numpy as np
import pandas as pd

import matplotlib

# Χρήση backend που επιτρέπει την αποθήκευση γραφημάτων
# χωρίς να χρειάζεται να ανοίγει παράθυρο.
matplotlib.use("Agg")

import matplotlib.pyplot as plt


# ---------------------------------------------------------
# 2. ΡΥΘΜΙΣΗ PATH ΚΑΙ ΕΙΣΑΓΩΓΗ KD-TREE
# ---------------------------------------------------------

# Εντοπίζουμε τον κεντρικό φάκελο του project MDD.
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Προσθέτουμε τον κεντρικό φάκελο στο Python path,
# ώστε να μπορούμε να εισάγουμε το KDTree.
sys.path.insert(0, str(PROJECT_ROOT))

from kd_tree import KDTree


# Οι τέσσερις διαστάσεις που χρησιμοποιούμε στο KD-Tree.
DIM_COLS = [
    "Score",
    "Time",
    "HelpfulnessNumerator",
    "HelpfulnessDenominator"
]


# ---------------------------------------------------------
# 3. CLASS COUNTING KD
# ---------------------------------------------------------

class CountingKD(KDTree):
    """
    Επεκτείνει την κλάση KDTree.

    Η συγκεκριμένη κλάση προσθέτει μια μέθοδο που μετράει
    πόσους κόμβους επισκέπτεται το δέντρο κατά τη διάρκεια
    ενός Range Query.

    Δεν αλλάζει την αρχική υλοποίηση του KDTree.
    """

    def range_query_counted(self, min_values, max_values):

        results = []
        visited = 0

        # Η στοίβα αποθηκεύει:
        # (κόμβος, βάθος)
        stack = [(self.root, 0)]

        while stack:

            node, depth = stack.pop()

            # Αν ο κόμβος είναι None, συνεχίζουμε.
            if node is None:
                continue

            # Αυξάνουμε τον αριθμό επισκέψεων.
            visited += 1

            # Βρίσκουμε τη διάσταση διαχωρισμού.
            axis = depth % self.k

            # Παίρνουμε τις συντεταγμένες του κόμβου.
            point = node.point

            # Ελέγχουμε αν το σημείο βρίσκεται
            # μέσα στα όρια του ερωτήματος.
            inside = all(
                min_values[i] <= point[i] <= max_values[i]
                for i in range(self.k)
            )

            if inside:
                results.append(node.review_id)

            # Εξετάζουμε αν χρειάζεται να επισκεφτούμε
            # το αριστερό υποδέντρο.
            if min_values[axis] <= point[axis]:
                stack.append((node.left, depth + 1))

            # Εξετάζουμε αν χρειάζεται να επισκεφτούμε
            # το δεξί υποδέντρο.
            if max_values[axis] >= point[axis]:
                stack.append((node.right, depth + 1))

        return results, visited


# ---------------------------------------------------------
# 4. ΚΑΤΑΣΚΕΥΗ KD-TREE
# ---------------------------------------------------------

def build_tree(points):

    """
    Δημιουργεί ένα KD-Tree από μια λίστα σημείων.

    Κάθε στοιχείο της λίστας έχει τη μορφή:

    (
        (Score, Time, HelpfulnessNumerator,
         HelpfulnessDenominator),
        Id
    )
    """

    tree = CountingKD()

    tree.build(points)

    return tree


# ---------------------------------------------------------
# 5. ΜΕΤΡΗΣΗ ΧΡΟΝΟΥ
# ---------------------------------------------------------

def measure_time(function, repetitions=1):

    """
    Εκτελεί μια συνάρτηση πολλές φορές και επιστρέφει
    τον μέσο χρόνο εκτέλεσης.

    Χρησιμοποιούμε perf_counter για μεγαλύτερη ακρίβεια.
    """

    total_time = 0.0
    result = None

    for _ in range(repetitions):

        start = time.perf_counter()

        result = function()

        end = time.perf_counter()

        total_time += end - start

    average_time = total_time / repetitions

    return average_time, result


# ---------------------------------------------------------
# 6. ΔΗΜΙΟΥΡΓΙΑ ΤΥΧΑΙΩΝ RANGE QUERIES
# ---------------------------------------------------------

def make_boxes(points, number_of_queries, width, rng):

    """
    Δημιουργεί τυχαία χωρικά ερωτήματα 4 διαστάσεων.

    Το width καθορίζει το ποσοστιαίο εύρος κάθε διάστασης.

    Για παράδειγμα:
    width = 0.6 σημαίνει ότι κάθε διάσταση καλύπτει
    περίπου το 60% του ποσοστιαίου εύρους των δεδομένων.
    """

    boxes = []

    for _ in range(number_of_queries):

        min_values = []
        max_values = []

        for dimension in range(points.shape[1]):

            # Επιλέγουμε τυχαία το σημείο εκκίνησης
            # του διαστήματος.
            start = rng.uniform(0, 1 - width)

            # Μετατρέπουμε τα ποσοστημόρια σε πραγματικές
            # τιμές της συγκεκριμένης διάστασης.
            lower = np.quantile(
                points[:, dimension],
                start
            )

            upper = np.quantile(
                points[:, dimension],
                start + width
            )

            min_values.append(float(lower))
            max_values.append(float(upper))

        boxes.append((min_values, max_values))

    return boxes


# ---------------------------------------------------------
# 7. ΜΕΤΡΗΣΗ ΜΝΗΜΗΣ
# ---------------------------------------------------------

def measure_memory(points):

    """
    Μετράει περίπου τη μνήμη που απαιτείται για την
    κατασκευή του KD-Tree.

    Χρησιμοποιούμε tracemalloc.

    Η μέτρηση αφορά τις Python allocations που
    καταγράφει το tracemalloc και όχι απαραίτητα
    ολόκληρη τη μνήμη διεργασίας.
    """

    gc.collect()

    tracemalloc.start()

    # Κατασκευή δέντρου.
    tree = build_tree(points)

    # Παίρνουμε την τρέχουσα μνήμη που χρησιμοποιείται.
    current_memory, peak_memory = tracemalloc.get_traced_memory()

    # Διακόπτουμε την καταγραφή.
    tracemalloc.stop()

    # Μετατροπή bytes σε MB.
    memory_mb = current_memory / (1024 * 1024)

    del tree

    return memory_mb


# ---------------------------------------------------------
# 8. RANGE QUERY ΚΑΙ BRUTE FORCE
# ---------------------------------------------------------

def range_query_experiment(tree, points, ids, args, rng):

    """
    Εκτελεί Range Queries στο KD-Tree.

    Συγκρίνει τα αποτελέσματα με Brute Force,
    δηλαδή με έλεγχο όλων των σημείων.

    Ελέγχει επίσης πόσους κόμβους επισκέφθηκε το δέντρο.
    """

    boxes = make_boxes(
        points,
        args.queries,
        args.width,
        rng
    )

    kd_time = 0.0
    brute_time = 0.0

    visited_nodes = []
    result_counts = []

    correct = True

    for min_values, max_values in boxes:

        # -----------------------------
        # KD-TREE RANGE QUERY
        # -----------------------------

        start = time.perf_counter()

        kd_results = tree.range_query(
            min_values,
            max_values
        )

        kd_time += time.perf_counter() - start

        # Μετατρέπουμε τα αποτελέσματα σε Id.
        kd_ids = {
            node.review_id
            for node in kd_results
        }

        # -----------------------------
        # BRUTE FORCE
        # -----------------------------

        start = time.perf_counter()

        mask = np.all(
            (points >= min_values) &
            (points <= max_values),
            axis=1
        )

        brute_ids = set(ids[mask].tolist())

        brute_time += time.perf_counter() - start

        # -----------------------------
        # ΕΛΕΓΧΟΣ ΟΡΘΟΤΗΤΑΣ
        # -----------------------------

        if kd_ids != brute_ids:
            correct = False

        # -----------------------------
        # ΜΕΤΡΗΣΗ ΕΠΙΣΚΕΨΕΩΝ
        # -----------------------------

        _, visited = tree.range_query_counted(
            min_values,
            max_values
        )

        visited_nodes.append(visited)

        result_counts.append(len(kd_results))

    # Μέσοι χρόνοι ανά ερώτημα.
    average_kd_time = kd_time / len(boxes)

    average_brute_time = brute_time / len(boxes)

    return {
        "range_ms": average_kd_time * 1000,
        "brute_np_ms": average_brute_time * 1000,
        "visited": float(np.mean(visited_nodes)),
        "results": float(np.mean(result_counts)),
        "overhead": float(np.mean(visited_nodes))
                     - float(np.mean(result_counts)),
        "range_ok": correct
    }


# ---------------------------------------------------------
# 9. SEARCH EXPERIMENT
# ---------------------------------------------------------

def search_experiment(tree, ids, number_of_queries, rng):

    """
    Μετράει τον χρόνο αναζήτησης εγγραφών με βάση το Id.

    Συγκρίνει:
    - Search του KD-Tree.
    - Γραμμική αναζήτηση (Brute Force).

    Σημείωση:
    Το δικό μας KDTree αναζητά με βάση το review_id
    και όχι με βάση τις χωρικές συντεταγμένες.
    """

    query_count = min(number_of_queries, len(ids))

    positions = rng.choice(
        len(ids),
        query_count,
        replace=False
    )

    target_ids = ids[positions]

    # Μετατροπή σε λίστα για τη γραμμική αναζήτηση.
    id_list = ids.tolist()

    kd_time = 0.0
    brute_time = 0.0

    correct = True

    for target_id in target_ids:

        target_id = int(target_id)

        # KD-Tree Search.
        start = time.perf_counter()

        result = tree.search(target_id)

        kd_time += time.perf_counter() - start

        # Brute Force Search.
        start = time.perf_counter()

        found = target_id in id_list

        brute_time += time.perf_counter() - start

        if result is None or not found:
            correct = False

    return {
        "search_ms": kd_time / query_count * 1000,
        "search_brute_ms": brute_time / query_count * 1000,
        "search_ok": correct
    }


# ---------------------------------------------------------
# 10. INSERT / UPDATE / DELETE EXPERIMENT
# ---------------------------------------------------------

def update_experiment(tree, points, ids, args, rng):

    """
    Μετράει τον χρόνο εκτέλεσης:

    1. Insert: εισαγωγή νέων σημείων.
    2. Update: αλλαγή των συντεταγμένων τους.
    3. Delete: διαγραφή των νέων σημείων.
    4. Delete existing: διαγραφή υπαρχουσών εγγραφών.

    Χρησιμοποιούμε τις πραγματικές μεθόδους της
    δικής μας κλάσης KDTree.
    """

    number_of_operations = min(args.ops, len(points))

    # Επιλέγουμε τυχαία σημεία από τα υπάρχοντα δεδομένα.
    positions = rng.choice(
        len(points),
        number_of_operations,
        replace=False
    )

    new_points = points[positions].copy()

    # Δημιουργούμε καινούρια μοναδικά Id.
    new_ids = np.arange(
        int(ids.max()) + 1,
        int(ids.max()) + 1 + number_of_operations
    )

    # -----------------------------
    # INSERT
    # -----------------------------

    start = time.perf_counter()

    for point, review_id in zip(new_points, new_ids):

        tree.insert(
            tuple(point),
            int(review_id)
        )

    insert_time = time.perf_counter() - start

    # -----------------------------
    # UPDATE
    # -----------------------------

    moved_points = new_points.copy()

    # Αλλάζουμε τη διάσταση Score.
    # Η νέα τιμή παραμένει στο διάστημα 1-5.
    moved_points[:, 0] = 1 + (moved_points[:, 0] % 5)

    start = time.perf_counter()

    for new_point, review_id in zip(moved_points, new_ids):

        tree.update(
            int(review_id),
            tuple(new_point)
        )

    update_time = time.perf_counter() - start

    # Ελέγχουμε ότι οι ενημερώσεις πραγματοποιήθηκαν.
    update_correct = True

    for point, review_id in zip(moved_points, new_ids):

        result = tree.search(int(review_id))

        if result is None or tuple(result.point) != tuple(point):
            update_correct = False
            break

    # -----------------------------
    # DELETE ΝΕΩΝ ΕΓΓΡΑΦΩΝ
    # -----------------------------

    start = time.perf_counter()

    for review_id in new_ids:

        deleted = tree.delete(int(review_id))

        if not deleted:
            raise RuntimeError(
                f"Αποτυχία διαγραφής του Id {review_id}"
            )

    delete_new_time = time.perf_counter() - start

    # -----------------------------
    # DELETE ΥΠΑΡΧΟΥΣΩΝ ΕΓΓΡΑΦΩΝ
    # -----------------------------

    # Επιλέγουμε έως 300 υπάρχουσες εγγραφές.
    number_of_deletions = min(300, len(points))

    delete_positions = rng.choice(
        len(points),
        number_of_deletions,
        replace=False
    )

    deleted_ids = ids[delete_positions]

    start = time.perf_counter()

    for review_id in deleted_ids:

        deleted = tree.delete(int(review_id))

        if not deleted:
            raise RuntimeError(
                f"Αποτυχία διαγραφής του Id {review_id}"
            )

    delete_old_time = time.perf_counter() - start

    # -----------------------------
    # ΑΠΟΤΕΛΕΣΜΑΤΑ
    # -----------------------------

    return {
        "insert_us": insert_time / number_of_operations * 1e6,

        "update_us": update_time / number_of_operations * 1e6,

        "delete_new_us": delete_new_time / number_of_operations * 1e6,

        "delete_old_us": delete_old_time / number_of_deletions * 1e6,

        "update_ok": update_correct
    }


# ---------------------------------------------------------
# 11. SELECTIVITY EXPERIMENT
# ---------------------------------------------------------

def selectivity_experiment(tree, points, ids, rng):

    """
    Εξετάζει πώς επηρεάζεται ο χρόνος Range Query
    όταν αυξάνεται το εύρος του ερωτήματος.

    Όσο μεγαλύτερο είναι το width, τόσο περισσότερα
    αποτελέσματα αναμένουμε κατά μέσο όρο.
    """

    widths = [0.2, 0.4, 0.6, 0.8, 0.95]

    results = []

    for width in widths:

        boxes = make_boxes(
            points,
            10,
            width,
            rng
        )

        kd_time = 0.0
        brute_time = 0.0
        result_count = 0

        for min_values, max_values in boxes:

            # KD-Tree.
            start = time.perf_counter()

            kd_results = tree.range_query(
                min_values,
                max_values
            )

            kd_time += time.perf_counter() - start

            result_count += len(kd_results)

            # Brute Force.
            start = time.perf_counter()

            np.all(
                (points >= min_values) &
                (points <= max_values),
                axis=1
            )

            brute_time += time.perf_counter() - start

        results.append({
            "width": width,
            "results": result_count / len(boxes),
            "kd_ms": kd_time / len(boxes) * 1000,
            "brute_ms": brute_time / len(boxes) * 1000
        })

    return results


# ---------------------------------------------------------
# 12. ΕΚΤΕΛΕΣΗ BENCHMARK ΓΙΑ ΔΙΑΦΟΡΕΤΙΚΑ ΜΕΓΕΘΗ
# ---------------------------------------------------------

def run_benchmark(points, ids, sizes, args, rng):

    rows = []
    selectivity_results = []

    for n in sizes:

        print("\n" + "=" * 55)
        print(f"BENCHMARK ΓΙΑ {n:,} ΕΓΓΡΑΦΕΣ")
        print("=" * 55)

        # Επιλέγουμε τυχαίο δείγμα n εγγραφών.
        positions = rng.choice(
            len(points),
            n,
            replace=False
        )

        sample_points = points[positions]
        sample_ids = ids[positions]

        # Δημιουργία λίστας σημείων για το KD-Tree.
        tree_points = [
            (tuple(point), int(review_id))
            for point, review_id in zip(sample_points, sample_ids)
        ]

        # -----------------------------
        # BUILD TIME
        # -----------------------------

        repetitions = 3 if n <= 100_000 else 1

        build_time, tree = measure_time(
            lambda: build_tree(tree_points),
            repetitions
        )

        # -----------------------------
        # MEMORY
        # -----------------------------

        memory_mb = measure_memory(tree_points)

        # -----------------------------
        # SEARCH
        # -----------------------------

        search_results = search_experiment(
            tree,
            sample_ids,
            30,
            rng
        )

        # -----------------------------
        # RANGE QUERY
        # -----------------------------

        range_results = range_query_experiment(
            tree,
            sample_points,
            sample_ids,
            args,
            rng
        )

        # -----------------------------
        # SELECTIVITY
        # -----------------------------

        # Το πείραμα selectivity εκτελείται μόνο
        # στο μεγαλύτερο μέγεθος δεδομένων.
        if n == max(sizes):

            selectivity_results = selectivity_experiment(
                tree,
                sample_points,
                sample_ids,
                rng
            )

        # -----------------------------
        # INSERT / UPDATE / DELETE
        # -----------------------------

        operation_results = update_experiment(
            tree,
            sample_points,
            sample_ids,
            args,
            rng
        )

        # -----------------------------
        # ΑΠΟΘΗΚΕΥΣΗ ΑΠΟΤΕΛΕΣΜΑΤΩΝ
        # -----------------------------

        row = {
            "n": n,
            "build_s": build_time,
            "memory_mb": memory_mb,
            **search_results,
            **range_results,
            **operation_results
        }

        rows.append(row)

        # -----------------------------
        # ΕΜΦΑΝΙΣΗ ΑΠΟΤΕΛΕΣΜΑΤΩΝ
        # -----------------------------

        print(f"Build time:       {build_time:.4f} seconds")
        print(f"Memory:           {memory_mb:.2f} MB")

        print(f"Search time:      {row['search_ms']:.6f} ms")
        print(f"Search correct:   {row['search_ok']}")

        print(f"Range Query:      {row['range_ms']:.6f} ms")
        print(f"Brute Force:      {row['brute_np_ms']:.6f} ms")

        print(f"Visited nodes:    {row['visited']:.0f}")
        print(f"Results:          {row['results']:.0f}")

        print(f"Range correct:    {row['range_ok']}")

        print(f"Insert:           {row['insert_us']:.2f} μs")
        print(f"Update:           {row['update_us']:.2f} μs")
        print(f"Delete new:       {row['delete_new_us']:.2f} μs")
        print(f"Delete existing:  {row['delete_old_us']:.2f} μs")

        print(f"Update correct:   {row['update_ok']}")

        del tree
        gc.collect()

    return rows, selectivity_results


# ---------------------------------------------------------
# 13. ΔΗΜΙΟΥΡΓΙΑ ΓΡΑΦΗΜΑΤΩΝ
# ---------------------------------------------------------

def make_plots(rows, selectivity_results, output_folder):

    """
    Δημιουργεί γραφήματα για την πειραματική αξιολόγηση.

    Κάθε γράφημα αποθηκεύεται ως PNG.
    """

    output_folder.mkdir(parents=True, exist_ok=True)

    n = [row["n"] for row in rows]

    def values(key):
        return [row[key] for row in rows]

    def save_plot(filename):

        plt.tight_layout()

        plt.savefig(
            output_folder / filename,
            dpi=150
        )

        plt.close()

    # -----------------------------
    # BUILD TIME
    # -----------------------------

    plt.figure(figsize=(7, 5))

    plt.plot(
        n,
        values("build_s"),
        "o-",
        label="KD-Tree"
    )

    plt.xlabel("Number of records")
    plt.ylabel("Build time (seconds)")
    plt.title("KD-Tree Build Time")

    plt.grid(True)
    plt.legend()

    save_plot("build_time.png")

    # -----------------------------
    # SEARCH TIME
    # -----------------------------

    plt.figure(figsize=(7, 5))

    plt.plot(
        n,
        values("search_ms"),
        "o-",
        label="KD-Tree Search"
    )

    plt.plot(
        n,
        values("search_brute_ms"),
        "s-",
        label="Brute Force Search"
    )

    plt.xlabel("Number of records")
    plt.ylabel("Average time (ms)")
    plt.title("KD-Tree Search Time")

    plt.grid(True)
    plt.legend()

    save_plot("search_time.png")

    # -----------------------------
    # MEMORY
    # -----------------------------

    plt.figure(figsize=(7, 5))

    plt.plot(
        n,
        values("memory_mb"),
        "o-",
        label="Memory usage"
    )

    plt.xlabel("Number of records")
    plt.ylabel("Memory (MB)")
    plt.title("KD-Tree Memory Usage")

    plt.grid(True)
    plt.legend()

    save_plot("memory.png")

    # -----------------------------
    # INSERT / UPDATE / DELETE
    # -----------------------------

    plt.figure(figsize=(7, 5))

    for key, label in [
        ("insert_us", "Insert"),
        ("update_us", "Update"),
        ("delete_new_us", "Delete new"),
        ("delete_old_us", "Delete existing")
    ]:

        plt.plot(
            n,
            values(key),
            "o-",
            label=label
        )

    plt.xlabel("Number of records")
    plt.ylabel("Average time per operation (μs)")
    plt.title("Insert / Update / Delete Performance")

    plt.grid(True)
    plt.legend()

    save_plot("updates.png")

    # -----------------------------
    # RANGE QUERY TIME
    # -----------------------------

    plt.figure(figsize=(7, 5))

    plt.plot(
        n,
        values("range_ms"),
        "o-",
        label="KD-Tree"
    )

    plt.plot(
        n,
        values("brute_np_ms"),
        "s-",
        label="Brute Force (NumPy)"
    )

    plt.xlabel("Number of records")
    plt.ylabel("Average time (ms)")
    plt.title("Range Query Performance")

    plt.grid(True)
    plt.legend()

    save_plot("range_time.png")

    # -----------------------------
    # VISITED NODES
    # -----------------------------

    plt.figure(figsize=(7, 5))

    plt.plot(
        n,
        values("visited"),
        "o-",
        label="Visited nodes"
    )

    plt.plot(
        n,
        values("results"),
        "s-",
        label="Returned results"
    )

    plt.xlabel("Number of records")
    plt.ylabel("Number of nodes")
    plt.title("Range Query - Visited Nodes")

    plt.grid(True)
    plt.legend()

    save_plot("range_visited.png")

    # -----------------------------
    # SELECTIVITY
    # -----------------------------

    if selectivity_results:

        result_counts = [
            item["results"]
            for item in selectivity_results
        ]

        kd_times = [
            item["kd_ms"]
            for item in selectivity_results
        ]

        brute_times = [
            item["brute_ms"]
            for item in selectivity_results
        ]

        plt.figure(figsize=(7, 5))

        plt.plot(
            result_counts,
            kd_times,
            "o-",
            label="KD-Tree"
        )

        plt.plot(
            result_counts,
            brute_times,
            "s-",
            label="Brute Force"
        )

        plt.xlabel("Average number of results")
        plt.ylabel("Average time (ms)")
        plt.title("Range Query Selectivity")

        plt.grid(True)
        plt.legend()

        save_plot("range_selectivity.png")


# ---------------------------------------------------------
# 14. ΑΠΟΘΗΚΕΥΣΗ CSV
# ---------------------------------------------------------

def save_results(rows, results_path):

    """
    Αποθηκεύει όλες τις μετρήσεις σε CSV.

    Κάθε γραμμή αντιστοιχεί σε ένα διαφορετικό
    μέγεθος dataset.
    """

    results_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        results_path,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(rows[0].keys())
        )

        writer.writeheader()

        writer.writerows(rows)


# ---------------------------------------------------------
# 15. MAIN
# ---------------------------------------------------------

def main():

    parser = argparse.ArgumentParser(
        description="KD-Tree Benchmark"
    )

    parser.add_argument(
        "--csv",
        default="data/prepared_reviews.csv",
        help="Διαδρομή του προετοιμασμένου dataset"
    )

    parser.add_argument(
        "--max-n",
        type=int,
        default=None,
        help="Μέγιστος αριθμός εγγραφών"
    )

    parser.add_argument(
        "--queries",
        type=int,
        default=30,
        help="Αριθμός Range Queries ανά μέγεθος"
    )

    parser.add_argument(
        "--width",
        type=float,
        default=0.6,
        help="Ποσοστιαίο εύρος των Range Queries (0-1)"
    )

    parser.add_argument(
        "--ops",
        type=int,
        default=200,
        help="Αριθμός Insert και Update πράξεων"
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=0,
        help="Seed για αναπαραγωγιμότητα πειραμάτων"
    )

    args = parser.parse_args()

    # Έλεγχος παραμέτρων.
    if args.queries <= 0 or args.ops <= 0:
        parser.error("--queries και --ops πρέπει να είναι θετικά.")

    if not 0 < args.width <= 1:
        parser.error("--width πρέπει να είναι μεγαλύτερο από 0 και έως 1.")

    if args.max_n is not None and args.max_n <= 0:
        parser.error("--max-n πρέπει να είναι θετικό.")

    rng = np.random.default_rng(args.seed)

    # -----------------------------
    # ΦΟΡΤΩΣΗ DATASET
    # -----------------------------

    csv_path = Path(args.csv)

    if not csv_path.is_absolute():
        csv_path = PROJECT_ROOT / csv_path

    if not csv_path.exists():
        parser.error(f"Δεν βρέθηκε το dataset: {csv_path}")

    print("\nΦΟΡΤΩΣΗ DATASET")

    df = pd.read_csv(
        csv_path,
        usecols=["Id"] + DIM_COLS
    )

    # Μετατροπή των τεσσάρων διαστάσεων σε αριθμητικές τιμές.
    points = df[DIM_COLS].to_numpy(dtype=float)

    # Αποθήκευση των Id.
    ids = df["Id"].to_numpy(dtype=np.int64)

    # -----------------------------
    # ΕΠΙΛΟΓΗ ΜΕΓΕΘΩΝ DATASET
    # -----------------------------

    N = len(points)

    if args.max_n is not None:
        N = min(args.max_n, N)

    points = points[:N]
    ids = ids[:N]

    print(f"Συνολικές εγγραφές: {len(points):,}")

    # Τα μεγέθη που θα χρησιμοποιηθούν στα πειράματα.
    possible_sizes = [
        1_000,
        5_000,
        10_000,
        50_000,
        100_000,
        250_000,
        500_000
    ]

    # Κρατάμε μόνο τα μεγέθη που χωρούν στο dataset.
    sizes = [
        size
        for size in possible_sizes
        if size < N
    ]

    # Προσθέτουμε και το πραγματικό μέγεθος του dataset.
    sizes.append(N)

    # Αφαιρούμε τυχόν διπλότυπα και ταξινομούμε.
    sizes = sorted(set(sizes))

    print(f"Μεγέθη πειραμάτων: {sizes}")

    # -----------------------------
    # ΕΚΤΕΛΕΣΗ BENCHMARK
    # -----------------------------

    rows, selectivity_results = run_benchmark(
        points,
        ids,
        sizes,
        args,
        rng
    )

    # -----------------------------
    # ΑΠΟΘΗΚΕΥΣΗ ΑΠΟΤΕΛΕΣΜΑΤΩΝ
    # -----------------------------

    results_path = PROJECT_ROOT / "results" / "kd_tree_results.csv"

    save_results(
        rows,
        results_path
    )

    # -----------------------------
    # ΔΗΜΙΟΥΡΓΙΑ ΓΡΑΦΗΜΑΤΩΝ
    # -----------------------------

    plots_folder = PROJECT_ROOT / "plots"

    make_plots(
        rows,
        selectivity_results,
        plots_folder
    )

    # -----------------------------
    # ΤΕΛΙΚΗ ΑΝΑΦΟΡΑ
    # -----------------------------

    print("\n" + "=" * 55)
    print("ΟΛΟΚΛΗΡΩΣΗ BENCHMARK")
    print("=" * 55)

    all_correct = all(
        row["search_ok"]
        and row["range_ok"]
        and row["update_ok"]
        for row in rows
    )

    print("Όλοι οι έλεγχοι ορθότητας:", all_correct)

    print(f"CSV: {results_path}")
    print(f"Plots: {plots_folder}")

    print("\nΔιαθέσιμα γραφήματα:")
    print("- build_time.png")
    print("- search_time.png")
    print("- memory.png")
    print("- updates.png")
    print("- range_time.png")
    print("- range_visited.png")
    print("- range_selectivity.png")


# ---------------------------------------------------------
# 16. ΕΚΚΙΝΗΣΗ ΠΡΟΓΡΑΜΜΑΤΟΣ
# ---------------------------------------------------------

if __name__ == "__main__":
    main()
