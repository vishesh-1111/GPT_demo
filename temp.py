from pprint import pformat
from fake_predictor_data import fake_data
# from pprint import pformat

with open("data.py", "w") as f:
    f.write("fake_data = ")
    f.write(pformat(fake_data, width=1000))