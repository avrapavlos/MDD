import heapq
import math


class KDNode:

    def __init__(self, point, review_id):
        # Οι 4 συντεταγμένες της αξιολόγησης
        self.point = point

        # Το μοναδικό Id της αξιολόγησης
        self.review_id = review_id

        # Αρχικά ο κόμβος δεν έχει αριστερό παιδί
        self.left = None

        # Αρχικά ο κόμβος δεν έχει δεξί παιδί
        self.right = None



class KDTree:

    def __init__(self, k=4):
        # Αριθμός διαστάσεων
        self.k = k

        # Αρχικά το δέντρο είναι άδειο
        self.root = None

        # Αντιστοίχιση κάθε ID με τον αντίστοιχο κόμβο
        self.id_map = {}


    def build(self, points):

        # Αρχικοποίηση του λεξικού
        self.id_map = {}

        if not points:
            self.root = None
            return

        # Δημιουργία του δέντρου
        self.root = self._build_recursive(
            points,
            0,
            len(points) - 1,
            0
        )

        # Καταχώριση όλων των κόμβων στο λεξικό
        def register_nodes(node):

            if node is None:
                return

            self.id_map[node.review_id] = node

            register_nodes(node.left)
            register_nodes(node.right)

        register_nodes(self.root)



    
    def _quickselect(self, points, left, right, median, axis):

        while left < right:

            # Επιλέγουμε τρία υποψήφια στοιχεία
            middle = (left + right) // 2

            candidates = [
                ((points[left][0][axis], points[left][1]), left),
                ((points[middle][0][axis], points[middle][1]), middle),
                ((points[right][0][axis], points[right][1]), right)
            ]

            # Ταξινομούμε τα τρία στοιχεία και κρατάμε
            # απευθείας τη θέση του μεσαίου
            candidates.sort(key=lambda item: item[0])

            pivot_index = candidates[1][1]
            pivot_key = candidates[1][0]

            # Μεταφέρουμε το pivot στο τέλος
            points[pivot_index], points[right] = (
                points[right],
                points[pivot_index]
            )

            # Θέση τοποθέτησης του pivot
            store_index = left

            for i in range(left, right):

                current_key = (points[i][0][axis], points[i][1])

                if current_key < pivot_key:

                    points[i], points[store_index] = (
                        points[store_index],
                        points[i]
                    )

                    store_index += 1

            # Τοποθετούμε το pivot στη σωστή θέση
            points[store_index], points[right] = (
                points[right],
                points[store_index]
            )

            # Ελέγχουμε αν βρήκαμε τη διάμεσο
            if store_index == median:
                return

            elif store_index < median:
                left = store_index + 1

            else:
                right = store_index - 1


    def _build_recursive(self, points, left, right, depth):

        # Αν δεν υπάρχουν άλλα σημεία, επιστρέφουμε None
        if left > right:
            return None

        # Επιλέγουμε τη διάσταση διαχωρισμού
        axis = depth % self.k

        # Υπολογίζουμε τη μεσαία θέση
        median = (left + right) // 2

        # Βρίσκουμε τη διάμεσο χωρίς πλήρη ταξινόμηση
        self._quickselect(
            points,
            left,
            right,
            median,
            axis
        )

        # Δημιουργούμε τον κόμβο από το μεσαίο σημείο
        node = KDNode(
            points[median][0],
            points[median][1]
        )

        # Κατασκευάζουμε το αριστερό υποδέντρο
        node.left = self._build_recursive(
            points,
            left,
            median - 1,
            depth + 1
        )

        # Κατασκευάζουμε το δεξί υποδέντρο
        node.right = self._build_recursive(
            points,
            median + 1,
            right,
            depth + 1
        )

        return node


    def insert(self, point, review_id):
        # Ελέγχουμε αν το σημείο έχει ακριβώς k διαστάσεις
        if len(point) != self.k:
            raise ValueError("Point must have exactly k dimensions")

        # Δεν επιτρέπουμε διπλά Id
        if review_id in self.id_map:
            raise ValueError("Review ID already exists")
    
        # Δημιουργούμε τον νέο κόμβο
        new_node = KDNode(point, review_id)
        self.id_map[review_id] = new_node

        # Αν το δέντρο είναι άδειο, ο νέος κόμβος γίνεται ρίζα
        if self.root is None:
            self.root = new_node
            return

        # Ξεκινάμε από τη ρίζα
        current = self.root
        depth = 0

        while True:
            # Επιλέγουμε τη διάσταση διαχωρισμού
            axis = depth % self.k

            # Συγκρίνουμε το νέο σημείο με τον τρέχοντα κόμβο
            if (point[axis], review_id) < (current.point[axis], current.review_id):

                # Αν δεν υπάρχει αριστερό παιδί, εισάγουμε εκεί
                if current.left is None:
                    current.left = new_node
                    return

                current = current.left

            else:

                # Αν δεν υπάρχει δεξί παιδί, εισάγουμε εκεί
                if current.right is None:
                    current.right = new_node
                    return

                current = current.right

            # Αυξάνουμε το βάθος ανεξάρτητα από την κατεύθυνση
            depth += 1



    def search(self, review_id):
        return self.id_map.get(review_id)


    def range_query(self, min_values, max_values):
        # Ελέγχουμε ότι τα όρια έχουν k διαστάσεις
        if len(min_values) != self.k or len(max_values) != self.k:
            raise ValueError("Range must have exactly k dimensions")

        # Ελέγχουμε ότι κάθε ελάχιστο όριο είναι μικρότερο ή ίσο του μέγιστου
        for i in range(self.k):
            if min_values[i] > max_values[i]:
                raise ValueError("Minimum value cannot exceed maximum value")

        # Λίστα που θα αποθηκεύσει τα αποτελέσματα
        results = []

        # Ξεκινάμε τη διάσχιση από τη ρίζα
        stack = []

        if self.root is not None:
            stack.append((self.root, 0))

        # Εξετάζουμε τους κόμβους του δέντρου
        while stack:

            # Παίρνουμε κόμβο και βάθος
            current, depth = stack.pop()

            # Ελέγχουμε αν το σημείο βρίσκεται μέσα στα όρια
            inside_range = True

            for i in range(self.k):
                if not (min_values[i] <= current.point[i] <= max_values[i]):
                    inside_range = False
                    break

            # Αν βρίσκεται μέσα στα όρια, το προσθέτουμε
            if inside_range:
                results.append(current)

            # Βρίσκουμε τη διάσταση που χρησιμοποιήθηκε σε αυτό το επίπεδο
            axis = depth % self.k

            # Ελέγχουμε αν πρέπει να εξετάσουμε το αριστερό υποδέντρο
            if current.left is not None:
                if min_values[axis] <= current.point[axis]:
                    stack.append((current.left, depth + 1))

            # Ελέγχουμε αν πρέπει να εξετάσουμε το δεξί υποδέντρο
            if current.right is not None:
                if max_values[axis] >= current.point[axis]:
                    stack.append((current.right, depth + 1))

        return results



    def knn(self, query, k_neighbors, scale=None):
        """
        Επιστρέφει τους k κοντινότερους γείτονες ενός σημείου.

        Κάθε αποτέλεσμα είναι ζεύγος:
        (distance, KDNode)
        """

        # Έλεγχος διαστάσεων
        if len(query) != self.k:
            raise ValueError("Query must have exactly k dimensions")

        # Έλεγχος του αριθμού γειτόνων
        if k_neighbors <= 0:
            raise ValueError("k_neighbors must be positive")

        # Αν δεν δοθεί scale, όλες οι διαστάσεις έχουν ίσο βάρος
        if scale is None:
            scale = [1.0] * self.k

        if len(scale) != self.k:
            raise ValueError("Scale must have exactly k dimensions")

        if any(s <= 0 for s in scale):
            raise ValueError("Scale values must be positive")

        if self.root is None:
            return []

        # Max heap: κρατάμε τους k καλύτερους γείτονες.
        # Αποθηκεύουμε αρνητική απόσταση, ώστε η μεγαλύτερη
        # απόσταση να βρίσκεται στην κορυφή.
        heap = []
        counter = 0

        def distance(point):
            return math.sqrt(
                sum(
                    ((point[i] - query[i]) / scale[i]) ** 2
                    for i in range(self.k)
                )
            )

        def search_recursive(node, depth):

            nonlocal counter

            if node is None:
                return

            # Υπολογισμός απόστασης από το τρέχον σημείο
            dist = distance(node.point)

            # Προσθέτουμε τον κόμβο αν δεν έχουμε k γείτονες
            if len(heap) < k_neighbors:
                heapq.heappush(
                    heap,
                    (-dist, counter, node)
                )
                counter += 1

            # Διαφορετικά αντικαθιστούμε τον πιο μακρινό,
            # εφόσον βρήκαμε κοντινότερο σημείο
            elif dist < -heap[0][0]:
                heapq.heapreplace(
                    heap,
                    (-dist, counter, node)
                )
                counter += 1

            # Διάσταση διαχωρισμού
            axis = depth % self.k

            # Διαφορά στην τρέχουσα διάσταση
            diff = query[axis] - node.point[axis]

            # Εξετάζουμε πρώτα την πλευρά όπου βρίσκεται το query
            if diff < 0:
                near_node = node.left
                far_node = node.right
            else:
                near_node = node.right
                far_node = node.left

            search_recursive(near_node, depth + 1)

            # Ελέγχουμε αν χρειάζεται να εξετάσουμε
            # και την απέναντι πλευρά
            plane_distance = abs(diff) / scale[axis]

            if (
                len(heap) < k_neighbors
                or plane_distance <= -heap[0][0]
            ):
                search_recursive(far_node, depth + 1)

        # Ξεκινάμε από τη ρίζα
        search_recursive(self.root, 0)

        # Μετατρέπουμε τις αποστάσεις σε θετικές
        results = [
            (-negative_dist, node)
            for negative_dist, _, node in heap
        ]

        # Ταξινόμηση από τον κοντινότερο στον μακρινότερο
        results.sort(key=lambda item: item[0])

        return results


    def _find_min(self, node, dimension, depth=0):

        # Αν δεν υπάρχει κόμβος, επιστρέφουμε None
        if node is None:
            return None

        # Βρίσκουμε τη διάσταση διαχωρισμού
        axis = depth % self.k

        # Αν βρισκόμαστε στη διάσταση που αναζητούμε
        if axis == dimension:

            # Το ελάχιστο βρίσκεται στο αριστερό υποδέντρο,
            # εφόσον αυτό υπάρχει
            if node.left is not None:
                return self._find_min(
                    node.left,
                    dimension,
                    depth + 1
                )

            return node

        # Εξετάζουμε το αριστερό υποδέντρο
        left_min = self._find_min(
            node.left,
            dimension,
            depth + 1
        )

        # Εξετάζουμε το δεξί υποδέντρο
        right_min = self._find_min(
            node.right,
            dimension,
            depth + 1
        )

        # Αρχικά θεωρούμε ελάχιστο τον τρέχοντα κόμβο
        min_node = node

        # Συγκρίνουμε με το αριστερό υποδέντρο
        if left_min is not None:
            if (left_min.point[dimension], left_min.review_id) < (
                min_node.point[dimension], min_node.review_id
            ):
                min_node = left_min

        # Συγκρίνουμε με το δεξί υποδέντρο
        if right_min is not None:
            if (right_min.point[dimension], right_min.review_id) < (
                min_node.point[dimension], min_node.review_id
            ):
                min_node = right_min

        # Επιστρέφουμε πάντα τον ελάχιστο κόμβο
        return min_node



    def _delete_node(self, node, review_id, depth=0):

        # Αν δεν υπάρχει κόμβος, δεν έχουμε κάτι να διαγράψουμε
        if node is None:
            return None

        # Αν βρήκαμε τον κόμβο που θέλουμε να διαγράψουμε
        if node.review_id == review_id:

            # Βρίσκουμε τη διάσταση διαχωρισμού
            axis = depth % self.k

            # Περίπτωση 1: Υπάρχει δεξί υποδέντρο
            if node.right is not None:

                # Βρίσκουμε το ελάχιστο στη διάσταση axis
                min_node = self._find_min(
                    node.right,
                    axis,
                    depth + 1
                )

                # Ενημερώνουμε το λεξικό με τη νέα θέση του Id
                self.id_map[min_node.review_id] = node

                # Αντικαθιστούμε τα δεδομένα του κόμβου
                node.point = min_node.point
                node.review_id = min_node.review_id


                # Διαγράφουμε τον κόμβο που μεταφέραμε
                node.right = self._delete_node(
                    node.right,
                    min_node.review_id,
                    depth + 1
                )

                return node

            # Περίπτωση 2: Υπάρχει μόνο αριστερό υποδέντρο
            if node.left is not None:

                # Βρίσκουμε το ελάχιστο στη διάσταση axis
                min_node = self._find_min(
                    node.left,
                    axis,
                    depth + 1
                )

                # Ενημερώνουμε το λεξικό με τη νέα θέση του Id
                self.id_map[min_node.review_id] = node

                # Αντικαθιστούμε τα δεδομένα του κόμβου
                node.point = min_node.point
                node.review_id = min_node.review_id

                # Μεταφέρουμε το αριστερό υποδέντρο δεξιά
                node.right = node.left
                node.left = None

                # Διαγράφουμε τον κόμβο που μεταφέραμε
                node.right = self._delete_node(
                    node.right,
                    min_node.review_id,
                    depth + 1
                )

                return node

            # Περίπτωση 3: Δεν υπάρχουν παιδιά
            return None

        # Αν δεν βρήκαμε τον κόμβο, συνεχίζουμε αριστερά
        node.left = self._delete_node(
            node.left,
            review_id,
            depth + 1
        )

        # Αν δεν βρέθηκε αριστερά, συνεχίζουμε δεξιά
        node.right = self._delete_node(
            node.right,
            review_id,
            depth + 1
        )

        return node


    def delete(self, review_id):

        # Ελέγχουμε αν υπάρχει το Id στο δέντρο
        if self.search(review_id) is None:
            return False

        self.id_map.pop(review_id, None)

        # Εκτελούμε τη διαγραφή ξεκινώντας από τη ρίζα
        self.root = self._delete_node(
            self.root,
            review_id
        )

        return True

    
    def update(self, review_id, new_point):

        # Ελέγχουμε ότι το νέο σημείο έχει k διαστάσεις
        if len(new_point) != self.k:
            raise ValueError("Point must have exactly k dimensions")

        # Αναζητούμε την υπάρχουσα αξιολόγηση
        old_node = self.search(review_id)

        # Αν δεν υπάρχει, δεν μπορούμε να την ενημερώσουμε
        if old_node is None:
            return False

        # Διαγράφουμε την παλιά εγγραφή
        self.delete(review_id)

        # Εισάγουμε τη νέα εγγραφή με το ίδιο Id
        self.insert(new_point, review_id)

        return True


print("\nKNN CORRECTNESS TEST")

import math

knn_tree = KDTree()

knn_points = [
    ((5, 1300000000, 2, 4), 101),
    ((3, 1200000000, 1, 2), 102),
    ((7, 1400000000, 3, 5), 103),
    ((2, 1100000000, 1, 2), 104),
    ((4, 1250000000, 2, 3), 105),
    ((6, 1350000000, 2, 4), 106),
    ((8, 1450000000, 3, 5), 107),
]

knn_tree.build(knn_points)

query = (5, 1300000000, 2, 4)
k_neighbors = 3
scale = (1, 100000000, 1, 1)

# Αποτελέσματα KD-Tree
kd_results = knn_tree.knn(query, k_neighbors, scale)

kd_ids = sorted(node.review_id for _, node in kd_results)

# Αποτελέσματα Brute Force
brute_results = []

for point, review_id in knn_points:

    distance = math.sqrt(
        sum(
            ((point[i] - query[i]) / scale[i]) ** 2
            for i in range(4)
        )
    )

    brute_results.append((distance, review_id))

brute_results.sort(key=lambda item: item[0])

brute_ids = sorted(
    review_id
    for _, review_id in brute_results[:k_neighbors]
)

print("KD-Tree IDs:", kd_ids)
print("Brute Force IDs:", brute_ids)

print("Missing IDs:", set(brute_ids) - set(kd_ids))
print("Extra IDs:", set(kd_ids) - set(brute_ids))

print(
    "SUCCESS:",
    kd_ids == brute_ids
)