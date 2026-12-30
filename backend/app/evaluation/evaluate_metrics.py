from collections import Counter, defaultdict

from app.database.connection import get_db
from app.database.models import Ticket, ClassificationFeedback, Queue
from sqlalchemy import func

FIELDS = {
    "Language": ("language", "predicted_language"),
    "Script": ("script", "predicted_script"),
    "Category": ("category", "predicted_category"),
    "Urgency": ("urgency", "predicted_urgency"),
}


def calculate_metrics(tickets, actual_field, predicted_field):
    actual = [getattr(t, actual_field) for t in tickets]
    predicted = [getattr(t, predicted_field) for t in tickets]


    labels = sorted(set(actual) | set(predicted))

    matrix = defaultdict(Counter)

    for a, p in zip(actual, predicted):
        matrix[a][p] += 1

    results = {}

    for label in labels:
        tp = matrix[label][label]

        fp = sum(
            matrix[other][label]
            for other in labels if other != label
        )

        fn = sum(
            matrix[label][other]
            for other in labels if other != label
        )

        precision = tp / (tp + fp) if tp + fp else 0
        recall = tp / (tp + fn) if tp + fn else 0

        f1 = (
            2 * precision * recall / (precision + recall)
            if precision + recall else 0
        )

        results[label] = {
            "precision": precision,
            "recall": recall,
            "f1": f1,
            "support": sum(matrix[label].values()),
        }

    accuracy = sum(
        a == p for a, p in zip(actual, predicted)
    ) / len(tickets)

    macro_precision = sum(
        r["precision"] for r in results.values()
    ) / len(labels)

    macro_recall = sum(
        r["recall"] for r in results.values()
    ) / len(labels)

    macro_f1 = sum(
        r["f1"] for r in results.values()
    ) / len(labels)

    return accuracy, results, matrix, labels, (
        macro_precision,
        macro_recall,
        macro_f1,
    )


def print_metrics(name, results, macro):
    print(f"\n{name} — PER-CLASS METRICS")

    print(
        f"{'Class':15}"
        f"{'Precision':12}"
        f"{'Recall':12}"
        f"{'F1-score':12}"
        f"{'Support':10}"
    )

    for label, r in results.items():
        print(
            f"{label:15}"
            f"{r['precision'] * 100:10.2f}%  "
            f"{r['recall'] * 100:8.2f}%  "
            f"{r['f1'] * 100:8.2f}%  "
            f"{r['support']:8}"
        )

    print(
        f"\nMacro average: "
        f"Precision={macro[0] * 100:.2f}% | "
        f"Recall={macro[1] * 100:.2f}% | "
        f"F1={macro[2] * 100:.2f}%"
    )


def print_confusion_matrix(matrix, labels):
    print("\nActual \\ Predicted")

    print(f"{'':15}", end="")

    for label in labels:
        print(f"{label:15}", end="")

    print()

    for actual in labels:
        print(f"{actual:15}", end="")

        for predicted in labels:
            print(f"{matrix[actual][predicted]:<15}", end="")

        print()


def evaluate_routing_accuracy(db):
    print("\n========== ROUTING ACCURACY ==========")

    feedback_records = (
        db.query(ClassificationFeedback)
        .filter(
            ClassificationFeedback.predicted_queue_id.isnot(None),
            ClassificationFeedback.corrected_queue_id.isnot(None)
        )
        .all()
    )

    if not feedback_records:
        print("No eligible agent corrections available.")
        return

    total = len(feedback_records)

    correct = sum(
        record.predicted_queue_id == record.corrected_queue_id
        for record in feedback_records
    )

    incorrect = total - correct

    accuracy = correct / total * 100

    print(f"Evaluated corrections: {total}")
    print(f"Correct predictions: {correct}")
    print(f"Incorrect predictions: {incorrect}")
    print(f"Routing accuracy: {accuracy:.2f}%")

    print("\n--- Queue-wise comparison ---")

    for record in feedback_records:
        predicted_queue = db.query(Queue).filter(
            Queue.id == record.predicted_queue_id
        ).first()

        corrected_queue = db.query(Queue).filter(
            Queue.id == record.corrected_queue_id
        ).first()

        print(
            f"Ticket ID: {record.ticket_id} | "
            f"Predicted: {predicted_queue.name if predicted_queue else 'Unknown'} | "
            f"Corrected: {corrected_queue.name if corrected_queue else 'Unknown'} | "
            f"Match: {'Yes' if record.predicted_queue_id == record.corrected_queue_id else 'No'}"
        )

def evaluate():
    db_generator = get_db()
    db = next(db_generator)

    try:
        # Dataset processing status
        status_counts = dict(
            db.query(
                Ticket.classification_status,
                func.count(Ticket.id)
            )
            .filter(Ticket.is_synthetic.is_(True))
            .group_by(Ticket.classification_status)
            .all()
        )

        completed = status_counts.get("completed", 0)
        failed = status_counts.get("failed", 0)
        pending = status_counts.get("pending", 0)
        processing = status_counts.get("processing", 0)

        total = completed + failed + pending + processing

        print("\n========== DATASET STATUS ==========")
        print(f"Total synthetic tickets: {total}")
        print(f"Completed: {completed}")
        print(f"Failed: {failed}")
        print(f"Pending: {pending}")
        print(f"Processing: {processing}")
        completion_rate = completed / total * 100 if total else 0
        print(f"Completion rate: {completion_rate:.2f}%")
        tickets = (
            db.query(Ticket)
            .filter(
                Ticket.is_synthetic.is_(True),
                Ticket.classification_status == "completed",
            )
            .order_by(Ticket.id.asc())
            .all()
        )

        if not tickets:
            print("\nNo completed tickets available for evaluation.")
            return

        # Validate evaluation data
        for ticket in tickets:
            for actual, predicted in FIELDS.values():
                if (
                    getattr(ticket, actual) is None
                    or getattr(ticket, predicted) is None
                ):
                    raise ValueError(
                        f"Missing evaluation data: {ticket.ticket_number}"
                    )

        print("\n========== CLASSIFICATION EVALUATION ==========")
        print(f"Evaluation sample size: {len(tickets)}")
        print("Metrics below use completed tickets only.")

        exact_matches = 0

        for ticket in tickets:
            if all(
                getattr(ticket, actual) == getattr(ticket, predicted)
                for actual, predicted in FIELDS.values()
            ):
                exact_matches += 1

        print(
            f"\nExact-match accuracy: "
            f"{exact_matches}/{len(tickets)} "
            f"= {exact_matches / len(tickets) * 100:.2f}%"
        )

        for name, (actual, predicted) in FIELDS.items():
            accuracy, results, matrix, labels, macro = (
                calculate_metrics(tickets, actual, predicted)
            )

            print(f"\n========== {name.upper()} ==========")
            print(f"Accuracy: {accuracy * 100:.2f}%")

            print_metrics(name, results, macro)

            print("\nConfusion matrix:")
            print_confusion_matrix(matrix, labels)

            # Security is especially important.
            if name == "Category" and "security" in results:
                security = results["security"]

                print("\nSECURITY CLASSIFICATION")
                print(
                    f"Precision: "
                    f"{security['precision'] * 100:.2f}%"
                )
                print(
                    f"Recall: "
                    f"{security['recall'] * 100:.2f}%"
                )
                print(
                    f"F1-score: "
                    f"{security['f1'] * 100:.2f}%"
                )
                # Per-language evaluation
        print("\n========== PER-LANGUAGE ACCURACY ==========")

        languages = ["english", "hindi", "bangla"]

        for language in languages:

            language_tickets = [
                ticket for ticket in tickets
                if ticket.language == language
            ]

            if not language_tickets:
                print(f"\n{language.upper()}: No tickets found")
                continue

            print(f"\n--- {language.upper()} ---")
            print(f"Sample size: {len(language_tickets)}")

            for name in ["Language", "Category", "Urgency"]:

                actual, predicted = FIELDS[name]

                correct = sum(
                    getattr(ticket, actual) ==
                    getattr(ticket, predicted)
                    for ticket in language_tickets
                )

                accuracy = correct / len(language_tickets) * 100

                print(
                    f"{name} accuracy: "
                    f"{accuracy:.2f}% ({correct}/{len(language_tickets)})"
                )

    finally:
        db_generator.close()


if __name__ == "__main__":
    evaluate()

    db_generator = get_db()
    db = next(db_generator)

    try:
        evaluate_routing_accuracy(db)
    finally:
        db_generator.close()