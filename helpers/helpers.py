import random
import string


def generate_random_string(length) -> str:
    letters = string.ascii_lowercase
    random_string = "".join(random.choice(letters) for i in range(length))
    return random_string
