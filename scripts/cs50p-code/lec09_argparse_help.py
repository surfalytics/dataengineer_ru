# args: --help
import argparse

parser = argparse.ArgumentParser(prog="meows.py", description="Мяукает как кот")
parser.add_argument("-n", "--number", default=1, type=int, help="сколько раз мяукнуть")
args = parser.parse_args()

for _ in range(args.number):
    print("meow")
