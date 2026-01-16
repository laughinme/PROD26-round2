import re

PASSWORD_REGEX = re.compile(r"^(?=.*[A-Za-z])(?=.*\d).+$")
