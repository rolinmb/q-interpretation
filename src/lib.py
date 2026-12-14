
import math
import random
import time

from dataclasses import dataclass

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

# ------------------------------------------------------------
# SEMANTIC INTERPRETATION ENGINE
# ------------------------------------------------------------

class SemanticEngine:

    def __init__(self, meanings):
        self.meanings = meanings
        self.history = []

    def interpret(self, observer, context=None, temperature=1.0):

        context = context or {}

        if temperature <= 0:
            raise ValueError("Temperature must be greater than zero.")

        scores = []

        # Calculate semantic compatibility
        for meaning in self.meanings:

            score = 0.0

            # Observer perspective
            for feature, weight in observer.perspective.items():
                score += weight * meaning.features.get(feature, 0.0)

            # Contextual influence
            for feature, weight in context.items():
                score += weight * meaning.features.get(feature, 0.0)

            scores.append(score / temperature)

        # Convert scores into positive weights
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
            "interpretation": result.copy()
        })

        return result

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
    }
)


existential_observer = Observer(
    "Existential observer",
    {
        "physical": 0.1,
        "existential": 2.0,
        "humorous": 0.5
    }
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
