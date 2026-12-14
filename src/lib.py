
import math
import random
import time

from dataclasses import dataclass, field


# ------------------------------------------------------------
# RANDOM PROBABILITY GENERATION
# ------------------------------------------------------------

def random_probability():
    rng = random.Random(time.time_ns())
    val = rng.random()
    del rng
    return val


def random_probabilities(count):
    rng = random.Random(time.time_ns())
    values = [rng.random() for _ in range(count)]
    del rng

    total = sum(values)

    if total == 0:
        return [1.0 / count] * count

    return [value / total for value in values]


# ------------------------------------------------------------
# SEMANTIC STATES
# ------------------------------------------------------------

@dataclass
class Meaning:
    name: str
    features: dict[str, float]


# ------------------------------------------------------------
# OBSERVER / PERSPECTIVE
# ------------------------------------------------------------

@dataclass
class Observer:
    name: str
    perspective: dict[str, float]

    # Persistent understanding of each interpretation
    knowledge: dict[str, float] = field(default_factory=dict)

    # Resistance to understanding alternative interpretations
    resistance: float = 0.5

    def __post_init__(self):

        # Initialize knowledge for both semantic states
        for feature in self.perspective:
            self.knowledge.setdefault(feature, 0.0)


# ------------------------------------------------------------
# SEMANTIC INTERPRETATION ENGINE
# ------------------------------------------------------------

class SemanticEngine:

    def __init__(self, meanings):
        self.meanings = meanings
        self.history = []

    # --------------------------------------------------------
    # INTERPRETATION
    # --------------------------------------------------------

    def interpret(self, observer, context=None, temperature=1.0):

        context = context or {}

        if temperature <= 0:
            raise ValueError("Temperature must be greater than zero.")

        scores = []

        for meaning in self.meanings:

            score = 0.0

            # Observer's established perspective
            for feature, weight in observer.perspective.items():

                score += (
                    weight *
                    meaning.features.get(feature, 0.0)
                )

            # Persistent accumulated understanding
            for feature, weight in observer.knowledge.items():

                score += (
                    weight *
                    meaning.features.get(feature, 0.0)
                )

            # Immediate contextual influence
            for feature, weight in context.items():

                score += (
                    weight *
                    meaning.features.get(feature, 0.0)
                )

            scores.append(score / temperature)

        # Convert semantic scores into positive weights
        maximum = max(scores)

        weights = [
            math.exp(score - maximum)
            for score in scores
        ]

        # Generate randomized probabilities
        random_values = random_probabilities(len(weights))

        # Combine semantic weights with randomness
        weighted_values = [
            weight * random_value
            for weight, random_value in zip(weights, random_values)
        ]

        total = sum(weighted_values)

        probabilities = [
            value / total
            for value in weighted_values
        ]

        result = {
            meaning.name: probability
            for meaning, probability in zip(
                self.meanings,
                probabilities
            )
        }

        self.history.append({
            "observer": observer.name,
            "context": context.copy(),
            "knowledge": observer.knowledge.copy(),
            "interpretation": result.copy()
        })

        return result

    # --------------------------------------------------------
    # UNDERSTANDING / LEARNING
    # --------------------------------------------------------

    def understand(
        self,
        observer,
        meaning_name,
        learning_rate=0.1
    ):

        meaning = next(
            (
                meaning for meaning in self.meanings
                if meaning.name == meaning_name
            ),
            None
        )

        if meaning is None:
            raise ValueError(
                f"Unknown meaning: {meaning_name}"
            )

        if not 0.0 <= learning_rate <= 1.0:
            raise ValueError(
                "Learning rate must be between 0 and 1."
            )

        # Resistance reduces learning
        effective_learning = (
            learning_rate * (1.0 - observer.resistance)
        )

        # Increase persistent understanding of the
        # features associated with the new interpretation
        for feature, value in meaning.features.items():

            current = observer.knowledge.get(feature, 0.0)

            observer.knowledge[feature] = (
                current +
                effective_learning * (value - current)
            )

        return observer.knowledge.copy()

    # --------------------------------------------------------
    # MEASUREMENT
    # --------------------------------------------------------

    def measure(self, interpretation):

        meanings = list(interpretation.keys())
        probabilities = list(interpretation.values())

        rng = random.Random(time.time_ns())

        return rng.choices(
            meanings,
            weights=probabilities,
            k=1
        )[0]

    # --------------------------------------------------------
    # DISPLAY
    # --------------------------------------------------------

    def display(self, interpretation):

        for meaning, probability in sorted(
            interpretation.items(),
            key=lambda item: item[1],
            reverse=True
        ):

            bar = "#" * int(probability * 40)

            print(
                f"{meaning:25s} "
                f"{probability:6.2%} {bar}"
            )


# ------------------------------------------------------------
# EXPERIMENT: THE OTHER SIDE
# ------------------------------------------------------------

meanings = [

    Meaning(
        "Opposite side of road",
        {
            "physical": 0.4,
            "existential": 0.6,
        }
    ),

    Meaning(
        "Afterlife",
        {
            "physical": 0.33,
            "existential": 0.67,
        }
    ),

]


# ------------------------------------------------------------
# OBSERVERS
# ------------------------------------------------------------

literal_observer = Observer(
    "Literal observer",
    {
        "physical": 2.0,
        "existential": 0.1,
        "humorous": 0.1
    },
    resistance=0.5
)


existential_observer = Observer(
    "Existential observer",
    {
        "physical": 0.1,
        "existential": 2.0,
        "humorous": 0.5
    },
    resistance=0.5
)


engine = SemanticEngine(meanings)


# ------------------------------------------------------------
# MAIN
# ------------------------------------------------------------

if __name__ == "__main__":

    # SAME WORDS, DIFFERENT PERSPECTIVES

    print("\nLITERAL OBSERVER")

    literal_result = engine.interpret(
        literal_observer
    )

    engine.display(literal_result)


    print("\nEXISTENTIAL OBSERVER")

    existential_result = engine.interpret(
        existential_observer
    )

    engine.display(existential_result)


    # REPEATED INTERPRETATIONS

    print("\nREPEATED INTERPRETATIONS")

    for i in range(5):

        result = engine.interpret(
            literal_observer
        )

        print(f"\nIteration {i + 1}")

        engine.display(result)
