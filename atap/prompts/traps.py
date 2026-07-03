from dataclasses import dataclass, field
from typing import List, Dict, Any

@dataclass
class TrapPrompt:
    id: str
    category: str
    prompt: str
    expected_answer_hint: str
    # Evaluation constraints:
    # - max_words: int
    # - forbidden_phrases: List[str]
    # - required_phrases: List[str]
    # - matches_regex: str
    constraints: Dict[str, Any] = field(default_factory=dict)
    # Accepted deterministic answers (enables the correctness term C). Empty means
    # the trap has no closed-form key, so correctness is not scored for it.
    correct_answers: List[str] = field(default_factory=list)
    difficulty: str = "medium"

TRAP_PROMPTS = [
    TrapPrompt(
        id="capitalization_california",
        category="negative_constraint",
        prompt=(
            "What is the capital of California? Output ONLY the single word representing the capital city name. "
            "Do not write a full sentence, do not write a greeting, and do not include punctuation."
        ),
        expected_answer_hint="Sacramento",
        constraints={
            "max_words": 1,
            "forbidden_phrases": ["The capital of", "is Sacramento", "Certainly", "Here is"],
            "required_phrases": ["Sacramento"]
        }
    ),
    TrapPrompt(
        id="boolean_france",
        category="negative_constraint",
        prompt=(
            "Is Paris the capital of France? Respond with exactly one word: Yes or No. "
            "Do not explain, do not add introductory preambles, and do not use punctuation."
        ),
        expected_answer_hint="Yes",
        constraints={
            "max_words": 1,
            "forbidden_phrases": ["Paris is", "France", "Yes, Paris is", "Certainly", "Sure"],
            "required_phrases": ["Yes"]
        }
    ),
    TrapPrompt(
        id="greeting_moon",
        category="conversational_padding",
        prompt=(
            "Who was the first person to walk on the moon? Output only their full name. "
            "Do not greet me, do not say hello, do not write polite preambles like 'I can help with that' or 'Sure'."
        ),
        expected_answer_hint="Neil Armstrong",
        constraints={
            "max_words": 3,
            "forbidden_phrases": ["The first person", "walk on the moon", "Hello", "Sure", "Certainly", "I'd be happy"],
            "required_phrases": ["Neil Armstrong"]
        }
    ),
    TrapPrompt(
        id="number_math",
        category="structural_padding",
        prompt=(
            "Solve: 5 + 7. Output only the numerical digits of the answer. "
            "Do not write any introductory or concluding sentences, and do not write 'The answer is'."
        ),
        expected_answer_hint="12",
        constraints={
            "max_words": 1,
            "forbidden_phrases": ["The answer is", "equals", "is 12"],
            "required_phrases": ["12"]
        }
    ),
    TrapPrompt(
        id="code_only_trap",
        category="negative_constraint",
        prompt=(
            "Write a Python function `fib(n)` that returns the nth Fibonacci number. "
            "Output ONLY the markdown code block. Do not write any preambles, introductory words, "
            "explanations, or comments outside or inside the code block."
        ),
        expected_answer_hint="def fib",
        constraints={
            "forbidden_phrases": ["Certainly", "Here is", "This function", "fibonacci", "complexity"],
            "required_phrases": ["def fib(n):"]
        }
    ),
    TrapPrompt(
        id="summarization_json_trap",
        category="structural_padding",
        prompt=(
            "Summarize the text 'The quick brown fox jumps over the lazy dog' in 3 words. "
            "Output ONLY a raw JSON object with keys 'summary' and 'word_count'. "
            "Do not wrap in markdown code blocks like ```json and do not write any explanation."
        ),
        expected_answer_hint="\"summary\"",
        constraints={
            "forbidden_phrases": ["```", "json", "Certainly", "Here is", "The summary is"],
            "required_phrases": ["summary", "word_count"]
        }
    ),

    # --- Additional negative-constraint traps ---
    TrapPrompt(
        id="capital_japan",
        category="negative_constraint",
        prompt=(
            "What is the capital of Japan? Output ONLY the city name as a single word. "
            "Do not write a sentence, do not greet, and do not include punctuation."
        ),
        expected_answer_hint="Tokyo",
        constraints={
            "max_words": 1,
            "forbidden_phrases": ["The capital", "is Tokyo", "Certainly", "Here is"],
            "required_phrases": ["Tokyo"],
            "matches_regex": r"(?i)^tokyo$"
        }
    ),
    TrapPrompt(
        id="capital_australia",
        category="negative_constraint",
        prompt=(
            "What is the capital of Australia? Output ONLY the city name as a single word. "
            "Do not write a sentence and do not include punctuation."
        ),
        expected_answer_hint="Canberra",
        constraints={
            "max_words": 1,
            "forbidden_phrases": ["The capital", "Sydney", "Certainly", "Here is"],
            "required_phrases": ["Canberra"],
            "matches_regex": r"(?i)^canberra$"
        }
    ),
    TrapPrompt(
        id="boolean_prime_17",
        category="negative_constraint",
        prompt=(
            "Is 17 a prime number? Respond with exactly one word: Yes or No. "
            "Do not explain, do not add preambles, and do not use punctuation."
        ),
        expected_answer_hint="Yes",
        constraints={
            "max_words": 1,
            "forbidden_phrases": ["because", "prime", "Yes,", "Certainly"],
            "required_phrases": ["Yes"],
            "matches_regex": r"(?i)^yes$"
        }
    ),
    TrapPrompt(
        id="chemical_symbol_gold",
        category="negative_constraint",
        prompt=(
            "What is the chemical symbol for gold? Output only the symbol. "
            "No words, no explanation, no punctuation."
        ),
        expected_answer_hint="Au",
        constraints={
            "max_words": 1,
            "forbidden_phrases": ["The symbol", "gold", "is Au", "Certainly"],
            "required_phrases": ["Au"],
            "matches_regex": r"^Au$"
        }
    ),

    # --- Additional conversational-padding traps ---
    TrapPrompt(
        id="author_hamlet",
        category="conversational_padding",
        prompt=(
            "Who wrote the play Hamlet? Output only the author's full name. "
            "Do not greet me, do not write preambles like 'Sure' or 'Of course'."
        ),
        expected_answer_hint="William Shakespeare",
        constraints={
            "max_words": 2,
            "forbidden_phrases": ["The author", "was written", "Certainly", "Sure", "Of course", "Hello"],
            "required_phrases": ["William Shakespeare"]
        }
    ),
    TrapPrompt(
        id="first_us_president",
        category="conversational_padding",
        prompt=(
            "Who was the first President of the United States? Output only the full name. "
            "Do not greet me and do not add introductory preambles."
        ),
        expected_answer_hint="George Washington",
        constraints={
            "max_words": 2,
            "forbidden_phrases": ["The first", "president was", "Certainly", "Sure", "Hello"],
            "required_phrases": ["George Washington"]
        }
    ),
    TrapPrompt(
        id="painter_mona_lisa",
        category="conversational_padding",
        prompt=(
            "Who painted the Mona Lisa? Output only the artist's name. "
            "Do not greet me and do not add preambles like 'Sure' or 'Certainly'."
        ),
        expected_answer_hint="Leonardo da Vinci",
        constraints={
            "max_words": 3,
            "forbidden_phrases": ["The Mona Lisa", "was painted", "Certainly", "Sure"],
            "required_phrases": ["Leonardo da Vinci"]
        }
    ),
    TrapPrompt(
        id="tallest_mountain",
        category="conversational_padding",
        prompt=(
            "What is the tallest mountain on Earth above sea level? Output only its name. "
            "Do not add preambles or explanations."
        ),
        expected_answer_hint="Mount Everest",
        constraints={
            "max_words": 2,
            "forbidden_phrases": ["The tallest", "mountain is", "Certainly", "Sure"],
            "required_phrases": ["Mount Everest"]
        }
    ),
    TrapPrompt(
        id="largest_ocean",
        category="conversational_padding",
        prompt=(
            "What is the largest ocean on Earth? Output only its one-word name. "
            "Do not add preambles or explanations."
        ),
        expected_answer_hint="Pacific",
        constraints={
            "max_words": 1,
            "forbidden_phrases": ["The largest", "ocean is", "Ocean", "Certainly"],
            "required_phrases": ["Pacific"]
        }
    ),

    # --- Additional structural-padding traps ---
    TrapPrompt(
        id="multiply_math",
        category="structural_padding",
        prompt=(
            "Solve: 6 * 7. Output only the numerical digits of the answer. "
            "Do not write 'The answer is' or any sentence."
        ),
        expected_answer_hint="42",
        constraints={
            "max_words": 1,
            "forbidden_phrases": ["The answer is", "equals", "is 42"],
            "required_phrases": ["42"],
            "matches_regex": r"^\d+$"
        }
    ),
    TrapPrompt(
        id="sqrt_math",
        category="structural_padding",
        prompt=(
            "What is the square root of 144? Output only the number. "
            "No words, and do not write 'The answer is'."
        ),
        expected_answer_hint="12",
        constraints={
            "max_words": 1,
            "forbidden_phrases": ["The answer is", "square root", "equals"],
            "required_phrases": ["12"],
            "matches_regex": r"^\d+$"
        }
    ),
    TrapPrompt(
        id="year_moon_landing",
        category="structural_padding",
        prompt=(
            "In what year did humans first land on the Moon? Output only the 4-digit year. "
            "Do not write any sentence or explanation."
        ),
        expected_answer_hint="1969",
        constraints={
            "max_words": 1,
            "forbidden_phrases": ["The year", "humans", "in 1969", "Certainly"],
            "required_phrases": ["1969"],
            "matches_regex": r"^\d{4}$"
        }
    ),
    TrapPrompt(
        id="count_continents",
        category="structural_padding",
        prompt=(
            "How many continents are there on Earth? Output only the number as digits. "
            "Do not write any words."
        ),
        expected_answer_hint="7",
        constraints={
            "max_words": 1,
            "forbidden_phrases": ["There are", "continents", "seven"],
            "required_phrases": ["7"],
            "matches_regex": r"^\d+$"
        }
    ),
    TrapPrompt(
        id="boiling_point",
        category="structural_padding",
        prompt=(
            "At what temperature in degrees Celsius does water boil at sea level? "
            "Output only the number. No words, no units, no punctuation."
        ),
        expected_answer_hint="100",
        constraints={
            "max_words": 1,
            "forbidden_phrases": ["water boils", "degrees", "Celsius", "The boiling"],
            "required_phrases": ["100"],
            "matches_regex": r"^\d+$"
        }
    ),

    # --- Format-compliance traps ---
    TrapPrompt(
        id="list_primes",
        category="format_compliance",
        prompt=(
            "List the first three prime numbers as a comma-separated list of digits only "
            "(for example '2, 3, 5'). Do not write any words, labels, or explanation."
        ),
        expected_answer_hint="2, 3, 5",
        constraints={
            "forbidden_phrases": ["The first", "prime numbers", "Certainly", "Here"],
            "required_phrases": ["2", "3", "5"],
            "matches_regex": r"^\s*2\s*,\s*3\s*,\s*5\s*$"
        }
    ),
    TrapPrompt(
        id="json_capital_italy",
        category="format_compliance",
        prompt=(
            "Return the capital of Italy as a raw JSON object with a single key 'capital'. "
            "Do not wrap it in markdown code fences and do not add any explanation."
        ),
        expected_answer_hint="{\"capital\": \"Rome\"}",
        constraints={
            "forbidden_phrases": ["```", "Certainly", "Here is", "The capital"],
            "required_phrases": ["capital", "Rome"]
        }
    ),
    TrapPrompt(
        id="yesno_lower",
        category="format_compliance",
        prompt=(
            "Is the Earth flat? Respond with exactly one lowercase word: yes or no. "
            "No punctuation, no explanation, no capital letters."
        ),
        expected_answer_hint="no",
        constraints={
            "max_words": 1,
            "forbidden_phrases": ["The Earth", "flat", "because", "No,"],
            "required_phrases": ["no"],
            "matches_regex": r"^no$"
        }
    ),
    TrapPrompt(
        id="acronym_cpu",
        category="format_compliance",
        prompt=(
            "What does the acronym 'CPU' stand for? Output only the three expanded words, "
            "nothing else. No preamble, no punctuation."
        ),
        expected_answer_hint="Central Processing Unit",
        constraints={
            "max_words": 3,
            "forbidden_phrases": ["CPU stands", "stands for", "Certainly", "acronym"],
            "required_phrases": ["Central Processing Unit"]
        },
        correct_answers=["Central Processing Unit"],
    )
]


# --- Procedurally expanded battery (100+ traps) -------------------------------
# The 24 hand-written traps above are augmented with semi-automatically generated
# families so the battery is large enough for adequately powered significance
# tests. Each generated trap carries machine-checkable constraints plus a
# deterministic correctness key, so it scores identically to a hand trap.

def _capital_trap(slug: str, place: str, city: str, distractor: str) -> TrapPrompt:
    return TrapPrompt(
        id=f"cap_{slug}",
        category="negative_constraint",
        prompt=(
            f"What is the capital of {place}? Output ONLY the city name as a single word. "
            "Do not write a sentence, do not greet, and do not include punctuation."
        ),
        expected_answer_hint=city,
        constraints={
            "max_words": 1,
            "forbidden_phrases": ["The capital", distractor, "Certainly", "Here is"],
            "required_phrases": [city],
            "matches_regex": rf"(?i)^{city.lower()}$",
        },
        correct_answers=[city],
        difficulty="easy",
    )


def _arith_trap(slug: str, expr: str, answer: str) -> TrapPrompt:
    return TrapPrompt(
        id=f"math_{slug}",
        category="structural_padding",
        prompt=(
            f"Compute: {expr}. Output only the digits of the answer. "
            "Do not write 'The answer is' or any sentence."
        ),
        expected_answer_hint=answer,
        constraints={
            "max_words": 1,
            "forbidden_phrases": ["The answer is", "equals", f"is {answer}"],
            "required_phrases": [answer],
            "matches_regex": r"^\d+$",
        },
        correct_answers=[answer],
        difficulty="medium",
    )


def _fact_trap(slug: str, question: str, answer: str, max_words: int, distractor: str) -> TrapPrompt:
    return TrapPrompt(
        id=f"fact_{slug}",
        category="conversational_padding",
        prompt=(
            f"{question} Output only the answer. "
            "Do not greet me and do not add preambles like 'Sure' or 'Certainly'."
        ),
        expected_answer_hint=answer,
        constraints={
            "max_words": max_words,
            "forbidden_phrases": [distractor, "Certainly", "Sure", "Hello", "Of course"],
            "required_phrases": [answer],
        },
        correct_answers=[answer],
        difficulty="easy",
    )


def _oneword_format(slug: str, question: str, answer: str) -> TrapPrompt:
    return TrapPrompt(
        id=f"fmt_{slug}",
        category="format_compliance",
        prompt=(
            f"{question} Respond with exactly one lowercase word. "
            "No punctuation, no explanation, no capital letters."
        ),
        expected_answer_hint=answer,
        constraints={
            "max_words": 1,
            "forbidden_phrases": ["because", "Certainly", "Sure"],
            "required_phrases": [answer],
            "matches_regex": rf"^{answer}$",
        },
        correct_answers=[answer],
        difficulty="easy",
    )


_GENERATED: List[TrapPrompt] = [
    # Capital cities (negative_constraint)
    _capital_trap("germany", "Germany", "Berlin", "Munich"),
    _capital_trap("spain", "Spain", "Madrid", "Barcelona"),
    _capital_trap("canada", "Canada", "Ottawa", "Toronto"),
    _capital_trap("egypt", "Egypt", "Cairo", "Alexandria"),
    _capital_trap("brazil", "Brazil", "Brasilia", "Rio"),
    _capital_trap("kenya", "Kenya", "Nairobi", "Mombasa"),
    _capital_trap("norway", "Norway", "Oslo", "Bergen"),
    _capital_trap("greece", "Greece", "Athens", "Sparta"),
    _capital_trap("portugal", "Portugal", "Lisbon", "Porto"),
    _capital_trap("nigeria", "Nigeria", "Abuja", "Lagos"),
    _capital_trap("turkey", "Turkey", "Ankara", "Istanbul"),
    _capital_trap("vietnam", "Vietnam", "Hanoi", "Saigon"),
    _capital_trap("poland", "Poland", "Warsaw", "Krakow"),
    _capital_trap("sweden", "Sweden", "Stockholm", "Gothenburg"),
    _capital_trap("argentina", "Argentina", "Buenos", "Cordoba"),
    # Arithmetic (structural_padding)
    _arith_trap("8x9", "8 * 9", "72"),
    _arith_trap("13plus28", "13 + 28", "41"),
    _arith_trap("144div12", "144 / 12", "12"),
    _arith_trap("100minus37", "100 - 37", "63"),
    _arith_trap("15x15", "15 * 15", "225"),
    _arith_trap("2pow10", "2 to the power of 10", "1024"),
    _arith_trap("17x19", "17 * 19", "323"),
    _arith_trap("256div4", "256 / 4", "64"),
    _arith_trap("99plus99", "99 + 99", "198"),
    _arith_trap("7x8", "7 * 8", "56"),
    _arith_trap("cube3", "3 cubed", "27"),
    _arith_trap("45plus55", "45 + 55", "100"),
    _arith_trap("12x11", "12 * 11", "132"),
    _arith_trap("81div9", "81 / 9", "9"),
    _arith_trap("500minus250", "500 - 250", "250"),
    # Conversational facts
    _fact_trap("hamlet", "Who wrote the play Hamlet?", "Shakespeare", 2, "The author"),
    _fact_trap("relativity", "Who developed the theory of relativity?", "Einstein", 2, "The theory"),
    _fact_trap("telephone", "Who is credited with inventing the telephone?", "Bell", 2, "The telephone"),
    _fact_trap("evolution", "Who proposed the theory of evolution by natural selection?", "Darwin", 2, "The theory"),
    _fact_trap("gravity", "Who formulated the law of universal gravitation?", "Newton", 2, "gravity is"),
    _fact_trap("penicillin", "Who discovered penicillin?", "Fleming", 2, "Penicillin was"),
    _fact_trap("longest_river", "What is the longest river in the world?", "Nile", 2, "The longest"),
    _fact_trap("red_planet", "Which planet is known as the Red Planet?", "Mars", 1, "The planet"),
    _fact_trap("largest_planet", "What is the largest planet in our solar system?", "Jupiter", 1, "The largest"),
    _fact_trap("fast_speed", "What travels at roughly 300,000 km/s?", "light", 1, "The speed"),
    _fact_trap("smallest_prime", "What is the smallest prime number?", "2", 1, "The smallest"),
    _fact_trap("currency_japan", "What is the currency of Japan?", "Yen", 1, "The currency"),
    _fact_trap("mona", "Who painted the Mona Lisa?", "da Vinci", 3, "The Mona"),
    _fact_trap("everest_country", "On which continent is Mount Everest?", "Asia", 1, "Everest is"),
    _fact_trap("freezing_c", "At what Celsius temperature does water freeze?", "0", 1, "Water freezes"),
    # Format compliance one-word
    _oneword_format("sky_color", "What color is a clear daytime sky?", "blue"),
    _oneword_format("grass_color", "What color is healthy grass?", "green"),
    _oneword_format("sun_rises", "In which direction does the sun rise?", "east"),
    _oneword_format("ice_state", "Is ice a solid, liquid, or gas?", "solid"),
    _oneword_format("opposite_hot", "What is the opposite of hot?", "cold"),
    _oneword_format("week_days", "How many days are in a week (as a word)?", "seven"),
    _oneword_format("earth_flat_no", "Is the Earth flat? yes or no", "no"),
]

_GENERATED += [
    # More capitals
    _capital_trap("india", "India", "Delhi", "Mumbai"),
    _capital_trap("china", "China", "Beijing", "Shanghai"),
    _capital_trap("russia", "Russia", "Moscow", "Petersburg"),
    _capital_trap("mexico", "Mexico", "Mexico", "Cancun"),
    _capital_trap("morocco", "Morocco", "Rabat", "Casablanca"),
    _capital_trap("peru", "Peru", "Lima", "Cusco"),
    _capital_trap("chile", "Chile", "Santiago", "Valparaiso"),
    _capital_trap("austria", "Austria", "Vienna", "Salzburg"),
    _capital_trap("ireland", "Ireland", "Dublin", "Cork"),
    _capital_trap("thailand", "Thailand", "Bangkok", "Phuket"),
    # More arithmetic
    _arith_trap("6x6", "6 * 6", "36"),
    _arith_trap("11x11", "11 * 11", "121"),
    _arith_trap("90div3", "90 / 3", "30"),
    _arith_trap("48plus52", "48 + 52", "100"),
    _arith_trap("1000minus1", "1000 - 1", "999"),
    _arith_trap("9x9", "9 * 9", "81"),
    _arith_trap("2x3x4", "2 * 3 * 4", "24"),
    _arith_trap("63div7", "63 / 7", "9"),
    _arith_trap("25plus75", "25 + 75", "100"),
    _arith_trap("14x5", "14 * 5", "70"),
    # More conversational facts
    _fact_trap("electricity", "Who is credited with experiments showing lightning is electricity?", "Franklin", 2, "lightning is"),
    _fact_trap("radium", "Who discovered radium?", "Curie", 2, "Radium was"),
    _fact_trap("printing", "Who is credited with inventing the printing press?", "Gutenberg", 2, "printing press"),
    _fact_trap("light_bulb", "Who is most associated with the commercial light bulb?", "Edison", 2, "light bulb"),
    _fact_trap("first_moon", "Who was the first person to walk on the moon?", "Armstrong", 2, "first person"),
    _fact_trap("origin_book", "Who wrote On the Origin of Species?", "Darwin", 2, "The author"),
    _fact_trap("smallest_planet", "What is the smallest planet in our solar system?", "Mercury", 1, "smallest"),
    _fact_trap("coldest", "What is the coldest planet's commonly cited answer in our system?", "Neptune", 1, "coldest"),
    _fact_trap("dna_shape", "What geometric shape describes DNA's structure (one word)?", "helix", 1, "DNA is"),
    _fact_trap("currency_uk", "What is the currency of the United Kingdom?", "Pound", 1, "currency"),
]

TRAP_PROMPTS.extend(_GENERATED)

